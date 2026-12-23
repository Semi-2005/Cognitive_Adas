# Cognitive_Adas

How does a deliberate decision become automatic with practice? Two cognitive models, one
in Soar and one in ACT-R, repeatedly decide whether to go, stop or yield at a signalised
intersection. Both get the same knowledge, the same trials and the same seeds.

Course project, Cognitive Architectures (CSE3271). Design, decisions and criteria: `CLAUDE.md`.
Tasks and schedule: `PROGRESS.md`.

| Part | Status |
| --- | --- |
| Shared core (`env/`), analysis and tests | done |
| ACT-R model and symbolic experiment | done, results in `report/actr_results.md` |
| Soar model | to be added on the `SOAR` branch |
| highway-env layer | not started |

## Setup

Tested on macOS (Apple Silicon) with Python 3.12. Run everything from the repository root.

```bash
brew install sbcl
python -m venv .venv && source .venv/bin/activate
pip install pandas matplotlib pytest ruff
python -m tools.setup_actr      # downloads ACT-R 7.27.7 and builds it into third_party/
pytest -q
```

## Reproduce the ACT-R results

```bash
python -m env.runner --arch actr --condition both --seeds 0-9
python -m analysis.criteria       # criteria K1-K6
python -m analysis.sensitivity    # exploratory runs
python -m analysis.traces         # worked examples
python -m analysis.plots          # figures
python -m analysis.diagram        # information flow of the ACT-R model
```

Raw trials go to `results/` and stay out of git. The tables in `results/summary/` and the
figures in `results/figures/` are committed. The same seeds give the same numbers.

## Layout

| Path | Content |
| --- | --- |
| `env/knowledge.py` | The only source of domain knowledge: cues, stopping and clearing facts, reference policy |
| `env/scenarios.py`, `env/runner.py` | Trial sequences and the experiment loop |
| `env/agent_api.py` | The interface that both models implement |
| `tools/gen_knowledge.py` | Writes the facts for each architecture; run it after changing `knowledge.py` |
| `agents/actr/` | `driver-model.lisp` (the model), `bridge.lisp` and `actr_agent.py` (connection to Python) |
| `analysis/` | Criteria, figures, traces, exploratory runs |

## Adding the Soar model

1. Write `agents/soar/soar_agent.py` with a class `SoarAgent(condition, seed)` that follows
   `Agent` in `env/agent_api.py`. `Result.impasse` must be `True` or `False`.
2. Add a Soar renderer to `TARGETS` in `tools/gen_knowledge.py`, so that both models use the
   same facts. Do not write the facts by hand.
3. Run `python -m env.runner --arch soar --condition both --seeds 0-4`, then
   `python -m analysis.criteria` and `python -m analysis.plots`. The comparison (K3) and the
   Soar curves appear without further changes.
