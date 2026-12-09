"""Request execution and measurement.

Measurement rules:
  * TTFT is the first non-empty `delta.content`. Reasoning deltas are counted
    separately and are never treated as a first token.
  * Errors are failures. No silent retries (max_retries=0).
  * Arm order is rotated per repetition (Latin square). With a fixed order, two
    arms on the same model ran back to back and the second inherited the
    first's prefix cache, which confounded cost (docs/CODE-AUDIT.md defect 2).
  * --cache-bust prepends unique entropy at position 0 so no arm can inherit
    another's cache at all. The cache is prefix-keyed; probes/cache_probe.py
    proves it.
"""
import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

from . import providers as P

IST = timezone(timedelta(hours=5, minutes=30))


def load_env(path=".env"):
    """Minimal .env reader. Never overwrites an already-exported variable."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key, value = key.strip(), value.strip().strip("\"'")
            if key and key not in os.environ:
                os.environ[key] = value


def make_client(arm_cfg):
    from openai import OpenAI
    key = os.environ[arm_cfg["api_key_env"]]
    headers = {}
    if arm_cfg.get("extra_headers_from_key"):
        headers[arm_cfg["extra_headers_from_key"]] = key
    return OpenAI(base_url=arm_cfg["base_url"], api_key=key,
                  default_headers=headers or None,
                  timeout=300.0, max_retries=0)


def arm_order(arms, repetition):
    """Latin-square rotation so no arm is always preceded by the same arm."""
    arms = list(arms)
    if not arms:
        return arms
    k = repetition % len(arms)
    return arms[k:] + arms[:k]


def _cache_bust_prefix():
    """128 chars of entropy, placed at position 0 to defeat prefix caching."""
    return secrets.token_hex(64)


def run_one(arm, arm_cfg, task, client, cache_bust=False):
    """One request. Returns a record; never raises."""
    record = {
        "arm": arm, "model": arm_cfg["model"], "task_id": task["id"],
        "category": task["category"], "ts": datetime.now(IST).isoformat(),
        "cache_bust": bool(cache_bust),
    }
    user = task["user"]
    if cache_bust:
        user = f"{_cache_bust_prefix()}\n{user}"

    max_tokens = max(task.get("max_tokens", 300),
                     arm_cfg.get("max_tokens_floor", 0))
    kwargs = dict(
        model=arm_cfg["model"],
        messages=[{"role": "system", "content": task["system"]},
                  {"role": "user", "content": user}],
        temperature=0, max_tokens=max_tokens,
        stream=True, stream_options={"include_usage": True})
    kwargs.update(arm_cfg.get("extra_params", {}))

    start = time.perf_counter()
    first_visible = None
    pieces, usage, error, reasoning_chars = [], None, None, 0
    try:
        for chunk in client.chat.completions.create(**kwargs):
            if getattr(chunk, "usage", None) is not None:
                usage = chunk.usage
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            reasoning = getattr(delta, "reasoning_content", None)
            if reasoning:
                reasoning_chars += len(reasoning)
            piece = delta.content or ""
            if piece:
                if first_visible is None:
                    first_visible = time.perf_counter()
                pieces.append(piece)
    except Exception as exc:                        # an error is a failure
        error = f"{type(exc).__name__}: {exc}"[:300]
    end = time.perf_counter()

    text = "".join(pieces)
    prompt_tokens = getattr(usage, "prompt_tokens", 0) or 0 if usage else 0
    completion_tokens = getattr(usage, "completion_tokens", 0) or 0 if usage else 0
    details = getattr(usage, "prompt_tokens_details", None) if usage else None
    cached_tokens = (getattr(details, "cached_tokens", 0) or 0) if details else 0

    from .scoring import score
    record.update({
        "ttft_visible_s": None if first_visible is None else round(first_visible - start, 4),
        "total_s": round(end - start, 4),
        # Rate over the WHOLE request. The original divided all completion
        # tokens (reasoning included) by the visible-only window, which
        # inflated the figure (docs/CODE-AUDIT.md defect 3).
        "tokens_per_s_total": (round(completion_tokens / (end - start), 2)
                               if completion_tokens and end > start else None),
        "success": bool(error is None and score(task, text)),
        "error": error,
        "max_tokens_sent": max_tokens,
        "prompt_tokens": prompt_tokens,
        "cached_tokens": cached_tokens,
        "cached_share": round(cached_tokens / prompt_tokens, 4) if prompt_tokens else None,
        "completion_tokens": completion_tokens,
        "reasoning_chars": reasoning_chars,
        "cost_inr": P.cost_inr(arm_cfg, prompt_tokens, cached_tokens, completion_tokens),
        "cost_inr_nocache": P.cost_inr(arm_cfg, prompt_tokens, cached_tokens,
                                       completion_tokens, "nocache"),
        "cost_inr_fullcache": P.cost_inr(arm_cfg, prompt_tokens, cached_tokens,
                                         completion_tokens, "fullcache"),
        "text": text[:400],
    })
    return record


def estimate(arms, task_list, repetitions):
    """Projected worst-case spend, using measured per-language token density."""
    rows = []
    for arm, cfg in arms.items():
        prompt = out = 0
        for task in task_list:
            cpt = P.chars_per_token(cfg["model"], task.get("script", "latin"))
            prompt += int((len(task["system"]) + len(task["user"])) / cpt)
            out += max(task.get("max_tokens", 300), cfg.get("max_tokens_floor", 0))
        prompt *= repetitions
        out *= repetitions
        inr = P.cost_inr(cfg, prompt, 0, out, "nocache")
        rows.append({"arm": arm, "prompt_tokens": prompt, "output_tokens": out,
                     "inr": round(inr, 2),
                     "usd": round(inr / P.FX_INR_PER_USD, 4)})
    return rows


def provenance(plan_path="ANALYSIS-PLAN.md"):
    """Recorded with every run so a result can be tied to the exact code."""
    def git(*args):
        try:
            return subprocess.run(["git", *args], capture_output=True,
                                  text=True, timeout=10).stdout.strip() or None
        except Exception:
            return None
    plan_sha = None
    if os.path.exists(plan_path):
        with open(plan_path, "rb") as fh:
            plan_sha = hashlib.sha256(fh.read()).hexdigest()
    return {
        "started_at": datetime.now(IST).isoformat(),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty": bool(git("status", "--porcelain")),
        "analysis_plan_sha256": plan_sha,
        "python": sys.version.split()[0],
        "fx_inr_per_usd": P.FX_INR_PER_USD,
        "pricing_source": P.PRICING_SOURCE,
        "pricing_read_on": P.PRICING_READ_ON,
    }


def write_jsonl(path, records, meta=None):
    with open(path, "w", encoding="utf-8") as fh:
        if meta is not None:
            fh.write(json.dumps({"_meta": meta}, ensure_ascii=False) + "\n")
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


ARM_ALIASES = {"s105b-noreason": "s105b-noreason", "glm53-flash": "glm53-flash"}


def _normalise(record):
    """Bring a record from an older schema up to the current one.

    Runs before 2026-12-09 wrote `provider` rather than `arm` and did not
    record cached_share or the cache counterfactual costs. Backfilling here
    keeps the archived data readable by the current report code instead of
    rewriting history.
    """
    if "arm" not in record and "provider" in record:
        record["arm"] = record["provider"]
    arm_cfg = P.ALL_ARMS.get(record.get("arm"))
    prompt = record.get("prompt_tokens") or 0
    cached = record.get("cached_tokens") or 0
    completion = record.get("completion_tokens") or 0
    if record.get("cached_share") is None and prompt:
        record["cached_share"] = round(cached / prompt, 4)
    if arm_cfg is not None:
        for field, mode in (("cost_inr_nocache", "nocache"),
                            ("cost_inr_fullcache", "fullcache")):
            if record.get(field) is None:
                record[field] = P.cost_inr(arm_cfg, prompt, cached,
                                           completion, mode)
    record.setdefault("reasoning_chars", 0)
    record.setdefault("cache_bust", False)
    return record


def read_jsonl(path):
    """Returns (records, meta). Older schemas are normalised on read."""
    records, meta = [], None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if "_meta" in obj:
                meta = obj["_meta"]
            else:
                records.append(_normalise(obj))
    return records, meta
