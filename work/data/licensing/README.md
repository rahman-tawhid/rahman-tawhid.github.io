# Licence gate

Code and data behind "Licensing Constraints on Open-Weight Models" (Tawhid Rahman).

| File | What it holds |
|---|---|
| `gate.py` | The gate printed in the article: fingerprint, ancestry walk, verdict and duties. Standard library only. |
| `test_gate.py` | The 12 gate cases, the comparison of licence files, and the derivative counts. Run `python3 test_gate.py`. |
| `licences/` | 11 plain MIT files as published by DeepSeek, Microsoft and rednote, one Apache-2.0 file, and the Kimi K2 and K2.5 licences. Read from Hugging Face on 26 December 2026. |
| `m27-derivatives.csv` | The 141 public repositories that named MiniMax M2.7 as base model on 26 December 2026: creation date, relation, declared licence and downloads. Repository names are left out. |

To use the gate, supply a `hub` object with two methods. `card(name)` returns the commit, the licence tag and the parents. `licence_text(name, commit)` returns the licence file, or `None`.
In the tests, short strings stand in for the bespoke licences.

To repeat the count, list the models on Hugging Face with the filter `base_model:MiniMaxAI/MiniMax-M2.7`. The number changes as copies are added and removed.
