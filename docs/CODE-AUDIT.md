# Line-by-line audit of the original scripts

Audited 2026-12-09, every line of `benchmark.py` (373), `tasks.py` (126),
`providers.py` (100), `report.py` (87), `test_scorer.py` (58),
`cache_probe.py` (118), `tokenizer_probe.py` (88). 950 lines.

Severity: **S1** invalidates a published number · **S2** wrong but does not
change a conclusion · **S3** hygiene.

## S1 — invalidates a published number

| # | Where | Defect | Fix |
|---|---|---|---|
| 1 | `tasks.py` `_LONG_FACTS` + `make_long_doc` | **5 of 10 long-context checks accept a wrong answer.** Filler lines are numbered, so expected answers that are bare numbers appear throughout the document: `37` ×16, `11` ×15, `36` ×16, `149` ×2, and `6` **×99**. `contains_all: ["6"]` passes on any text containing a 6. Long-context success rates of 100% are therefore partly unearned. | Numbering removed from filler; checks anchored on word boundaries; answers made distinctive; test asserts the answer occurs **exactly once**. |
| 2 | `benchmark.py` main loop | **Fixed arm order confounds cost.** `s105b-reasoning` and `s105b-noreason` are the same model on the same prompts, run back to back. The cache is prefix-keyed, so the second arm inherits the first arm's cache: cached share 0.994 against ~0.64 for every other arm. The published 10.6x and 13.7x cost ratios measure arm order. | Latin-square rotation of arm order per repetition, plus `--cache-bust` to prepend unique entropy at position 0 so no arm inherits another's cache. |
| 3 | `benchmark.py:185` | **`output_tps` is inflated for reasoning models.** `completion_tokens` includes reasoning tokens, but the denominator `end - first` starts at the first *visible* token, after reasoning has finished. One record reports 15,306 tok/s. | Record `total_s` based rate and visible-token rate separately; never divide all completion tokens by the visible-only window. |

## S2 — wrong, but does not change a conclusion

| # | Where | Defect | Fix |
|---|---|---|---|
| 4 | `benchmark.py:321` | The `--dry-run` self-check is `score(...) is not None`, and `score` always returns a bool, so the check is a tautology that can never fail. | Replaced by actually running the test suite. |
| 5 | `providers.py:28,36,45` | `cached_input` of `0.03` for Together, Fireworks and DeepInfra is **invented**. No source. Model IDs for those providers are also unverified. | Marked `UNVERIFIED`; the runner refuses those arms unless `--allow-unverified-prices` is passed. |
| 6 | `benchmark.py:50` | `estimate()` assumes 3.5 chars/token for every language. Measured Tamil on `glm5.3-flash` is ~0.75 chars/token — a 4.6x error. Indic estimates are badly low. | Per-language divisors from the measured tokenizer table. |
| 7 | `tasks.py:92` | `make_long_doc` inserts the fact with a line number that duplicates an existing one, desynchronising all later numbers. | Numbering removed entirely. |
| 8 | `tasks.py` code-07, code-09 | `contains_all` values appear in the **prompt**, so a model that echoes the question scores correct. | Checks require output-only structure. |
| 9 | `report.py:9` | `LABEL` has no entries for `dsv41-flash`, `gemma4`, `s105b-conversations`, so they print as raw ids. | Labels derived from the provider table. |
| 10 | `report.py:53` | FX hardcoded as `/90` instead of using `FX_INR_PER_USD`. | Single constant. |
| 11 | `test_scorer.py:55` | Asserts the fact appears **at least** once while the comment claims exactly once — which is why defect 1 went undetected. | Asserts exactly once. |

## S3 — hygiene

| # | Where | Defect |
|---|---|---|
| 12 | `benchmark.py:55` | Dead `pass` statement left in `estimate()`. |
| 13 | `benchmark.py:11`, `report.py:3` | `statistics` imported, never used. |
| 14 | `providers.py:79` | Comment says "the hosted open-weight model" above `s105b-conversations`, which is Sarvam's own model. |
| 15 | `benchmark.py:26` | `open(f)` without `encoding=` in the `.env` loader. |
| 16 | `benchmark.py` | No run provenance recorded: no git SHA, plan hash, arm order or interpreter version in the output. |
| 17 | `providers.py:14` | `PROVIDERS["sarvam"]` points at `glm5.3-flash`, which reads as if Sarvam's model were GLM. |

## Verified correct

- `extract_json_object` brace matching, including nested objects and recovery from a failed parse.
- `_eq` numeric coercion: `{"result": "4"}` passes for `4`; `isinstance(True, int)` is correctly guarded.
- `pct` linear-interpolation percentile, including the single-element case.
- `cost_inr` charges `prompt - cached` at the uncached rate and `cached` at the cached rate; matches the provider's own invoice logic.
- `inr_per_success` divides total spend **including failures** by successes — the intended definition.
- Budget guard runs before any paid call and returns exit 2.
- Errors are recorded as failures with no silent retry (`max_retries=0`).
- TTFT is taken from the first non-empty `delta.content`, never from `reasoning_content`.
- `cache_probe.py` three-arm design and its validity gate: correct, and it found defect 2's mechanism.
- `tokenizer_probe.py` subtracts per-model chat-template overhead before comparing; English control returns 27 tokens on all five models, which validates the method.
