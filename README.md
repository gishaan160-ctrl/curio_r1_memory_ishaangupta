# Curio · Track 1 — Agent Memory

Working draft for review. The shared kit remains intact. See KIT_README.md for simulator commands.
Python 3.10+ and Pillow. From the repository root on macOS or Linux run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python smoke_test.py
cd round1/track1_memory
python starter/run_demos.py
python tests/evaluate.py
```

Inspect the eight JSON files in outputs/. The evaluation prints both configurations. See writeup.md at the root for expectations and limitations.

## Interface changes
No required signatures changed. The optional threshold attribute enables the ablation. last_seen_at returns a full event or None. Each run uses a fresh Memory instance.

## Before submitting
Recording link pending. Review the implementation and proposed decisions, complete AI_USE.md and agent/SETUP.md, and add redacted session exports in agent/logs/. Preserve the existing .git history. Push to a repository reviewers can access and verify the README from a fresh remote clone.

## Weight experiment
From round1/track1_memory run `python3 tests/grid_search.py`. Inspect tests/grid_results.csv for all 231 development scores. Columns use room, objects, mission order. The script uses only the Python standard library. Editing the development examples is fine. If you tune after seeing the holdout results, reserve fresh examples for your next final check.
