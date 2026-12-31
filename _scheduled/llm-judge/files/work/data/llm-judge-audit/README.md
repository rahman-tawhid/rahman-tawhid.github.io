# LLM judge audit

Data and code behind "Reliability and Validity in LLM-as-Judge Evaluation" (Tawhid Rahman).
Run on 26 December 2026. The judges were Claude Haiku 4.5, Claude Haiku 5.5 and Claude Sonnet 5.6.

| File | What it holds |
|---|---|
| `build_pairs.py` | Makes the 150 pairs from HumanEval 1.0.3: the reference solution and a copy with one token changed that fails a test. Needs `HumanEval.jsonl` from the `human-eval` package beside it. |
| `pairs.json` | The pairs. |
| `judge.py` | Asks each judge for its verdicts. One fresh Claude Code session per call, no tools, reasoning budget zero. |
| `verdicts.jsonl` | All 12,150 replies. `arm` is `single` (PASS or FAIL), `plain` (two versions side by side), or either with a reassuring comment on the faulty version (`single_note`, `note`). |
| `recheck.py`, `proven_faults.json` | The 17 reference solutions that break their own specification, with a runnable call for each. |
| `audit.py`, `results.json` | Repeatability, error rates, order sensitivity, kappa, and bootstrap intervals. |
| `deeper.py`, `deeper.json` | Polling against independent errors, the share of error fixed to the item, unanimity, the panel of three, position against noise, and break-even costs. |
| `figures.py`, `figures2.py`, `extras.py` | Draw the figures. |
| `certify.py`, `certify.json` | The unit tests run on both versions of each pair, with timings. |
| `thinking.py`, `thinking.json` | How often a judge used reasoning tokens although the budget was zero. |

HumanEval is by OpenAI (Chen et al., 2021), MIT licence, https://github.com/openai/human-eval. The specifications and reference solutions in `pairs.json` come from it.
