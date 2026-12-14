"""Arm definitions and verified prices.

Prices are INR per 1M tokens from https://docs.sarvam.ai/api/getting-started/pricing
read on 2026-12-09, GST excluded. Reasoning tokens are billed as output tokens
(stated on that page). Introductory pricing on `sarvam-105b`,
`sarvam-105b-conversations` and `deepseekv4.1-flash-1017` runs only to the end
of 2026 -- RE-VERIFY before any run after 2026-12-31.

Prices marked UNVERIFIED have no primary source. The runner refuses to use an
arm whose prices are unverified unless --allow-unverified-prices is passed.
"""

FX_INR_PER_USD = 90.0   # state this in any published conversion

PRICING_SOURCE = "https://docs.sarvam.ai/api/getting-started/pricing"
PRICING_READ_ON = "2026-12-09"

_SARVAM = {
    "base_url": "https://api.sarvam.ai/v2",
    "api_key_env": "SARVAM_API_KEY",
    # Sarvam documents an `api-subscription-key` header rather than a bearer
    # token. The client sends both so either gateway path authenticates.
    "extra_headers_from_key": "api-subscription-key",
    "currency": "INR",
    "region": "India (Mumbai)",
    "prices_verified": True,
    # Probed 2026-12-14. The API refuses max_tokens + estimated prompt beyond
    # the window, so a ceiling set blind makes every request 400 -- the first
    # full run lost all 132 of the conversations arm's replies that way.
    "context_window": 128000,
}

# Sarvam's own flagship and the hosted models it competes with, all on one
# platform. Holding the serving stack constant isolates the model.
TOKEN_FACTORY = {
    "s105b-noreason": {
        **_SARVAM, "model": "sarvam-105b",
        "price_per_1m": {"input": 10.0, "cached_input": 0.25, "output": 25.0},
        "extra_params": {"reasoning_effort": "none"},
        "label": "Sarvam 105B (reasoning off)",
        "note": "REFERENCE ARM. Same weights as s105b-reasoning.",
    },
    "s105b-reasoning": {
        **_SARVAM, "model": "sarvam-105b",
        "price_per_1m": {"input": 10.0, "cached_input": 0.25, "output": 25.0},
        "max_tokens_floor": 2000,
        "label": "Sarvam 105B (reasoning on)",
        "note": "Platform default. The floor stops reasoning starving the answer.",
    },
    "s105b-conversations": {
        **_SARVAM, "model": "sarvam-105b-conversations",
        "price_per_1m": {"input": 10.0, "cached_input": 0.25, "output": 25.0},
        "context_window": 32000,
        "label": "Sarvam 105B Chat",
        "note": "Sarvam's own weights with reasoning off by endpoint, not by flag.",
    },
    "dsv41-flash": {
        **_SARVAM, "model": "deepseekv4.1-flash-1017",
        "price_per_1m": {"input": 25.0, "cached_input": 0.50, "output": 105.0},
        "max_tokens_floor": 2000,
        "label": "DeepSeek V4.1 Flash",
        "note": "Secondary baseline. An earlier version of this file carried "
                "14/0.25/55, which was wrong; the published rate read on "
                "2026-12-11 is 25/0.50/105. It is NOT tariff-matched to "
                "sarvam-105b -- the cached rate is 2x and output 4.2x.",
    },
    "glm53-flash": {
        **_SARVAM, "model": "glm5.3-flash",
        "price_per_1m": {"input": 13.5, "cached_input": 2.5, "output": 45.0},
        "label": "GLM-5.3 Flash",
        "note": "Secondary: at 10x the cached rate it confounds model and tariff.",
    },
    "gemma4": {
        **_SARVAM, "model": "gemma4",
        "price_per_1m": {"input": 35.0, "cached_input": 10.0, "output": 90.0},
        "label": "Gemma 4",
        "note": "PRICE CONTROL: third-party model whose price moved -3.1% "
                "Aug->Dec 2026 while sarvam-105b moved -65.8%.",
    },
}

# Gated behind Provisioned Throughput and not callable on a standard key as of
# 2026-12-09: kimi-k3, kimi-k3.1-pro, mimo-v2.6-flash, mimo-v2.6-pro,
# deepseekv4-pro. `clef` is served only on /v2/systemone.
GATED_MODELS = ["kimi-k3", "kimi-k3.1-pro", "mimo-v2.6-flash",
                "mimo-v2.6-pro", "deepseekv4-pro"]

# Cross-provider arms for the same open weights. NOT USED in any published
# result: the cached-input prices below have no primary source, and the model
# ids are unverified. Both must be confirmed before these are run.
CROSS_PROVIDER = {
    "together": {
        "base_url": "https://api.together.xyz/v1",
        "model": "zai-org/GLM-5.3-Flash",            # UNVERIFIED
        "api_key_env": "TOGETHER_API_KEY",
        "currency": "USD", "region": "US",
        "price_per_1m": {"input": 0.15, "cached_input": None, "output": 0.50},
        "prices_verified": False,
        "label": "Together",
    },
    "fireworks": {
        "base_url": "https://api.fireworks.ai/inference/v1",
        "model": "accounts/fireworks/models/glm-5p3-flash",   # UNVERIFIED
        "api_key_env": "FIREWORKS_API_KEY",
        "currency": "USD", "region": "US",
        "price_per_1m": {"input": 0.15, "cached_input": None, "output": 0.50},
        "prices_verified": False,
        "label": "Fireworks",
    },
    "deepinfra": {
        "base_url": "https://api.deepinfra.com/v1/openai",
        "model": "zai-org/GLM-5.3-Flash",            # UNVERIFIED
        "api_key_env": "DEEPINFRA_API_KEY",
        "currency": "USD", "region": "US",
        "price_per_1m": {"input": 0.15, "cached_input": None, "output": 0.50},
        "prices_verified": False,
        "label": "DeepInfra",
    },
}

ALL_ARMS = {**TOKEN_FACTORY, **CROSS_PROVIDER}


def label(arm):
    return ALL_ARMS.get(arm, {}).get("label", arm)


def cost_inr(arm_cfg, prompt_tokens, cached_tokens, completion_tokens,
             cache_mode="as_billed"):
    """Cost in INR.

    cache_mode:
      as_billed  -- charge `cached` at the cached rate, the rest at input rate
      nocache    -- charge every prompt token at the uncached rate
      fullcache  -- charge every prompt token at the cached rate

    The two counterfactuals exist because cache hit rate depends on arm
    ordering and on workload, not only on the model. Applying one assumption
    to every arm makes arms comparable. See ANALYSIS-PLAN.md D1/D2.
    """
    p = arm_cfg["price_per_1m"]
    cached_rate = p.get("cached_input")
    if cache_mode == "nocache" or cached_rate is None:
        native = (prompt_tokens * p["input"] + completion_tokens * p["output"])
    elif cache_mode == "fullcache":
        native = (prompt_tokens * cached_rate + completion_tokens * p["output"])
    else:
        uncached = max(prompt_tokens - cached_tokens, 0)
        native = (uncached * p["input"] + cached_tokens * cached_rate
                  + completion_tokens * p["output"])
    native /= 1_000_000
    return native if arm_cfg["currency"] == "INR" else native * FX_INR_PER_USD


# Measured chars-per-token, from probes/tokenizer_probe.py on 2026-12-09.
# Used only for pre-run cost estimation. A single 3.5 constant understates
# Indic prompts by up to 4.6x on glm5.3-flash.
CHARS_PER_TOKEN = {
    ("sarvam-105b", "latin"): 5.4, ("sarvam-105b", "indic"): 3.9,
    ("gemma4", "latin"): 5.4, ("gemma4", "indic"): 3.9,
    ("qwen38-27b", "latin"): 4.6, ("qwen38-27b", "indic"): 2.5,
    ("deepseekv4.1-flash-1017", "latin"): 4.3, ("deepseekv4.1-flash-1017", "indic"): 1.7,
    ("glm5.3-flash", "latin"): 4.3, ("glm5.3-flash", "indic"): 1.1,
}
DEFAULT_CHARS_PER_TOKEN = 3.5


def chars_per_token(model, script):
    return CHARS_PER_TOKEN.get((model, script), DEFAULT_CHARS_PER_TOKEN)
