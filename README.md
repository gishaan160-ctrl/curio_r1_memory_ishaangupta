# Curio · Track 1 — Agent Memory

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

## Weight experiment
From round1/track1_memory run `python3 tests/grid_search.py`. Inspect tests/grid_results.csv for all 231 development scores. Columns use room, objects, mission order. The script uses only the Python standard library. Editing the development examples is fine. If you tune after seeing the holdout results, reserve fresh examples for your next final check.

## Limitations
- The memory component is not yet connected to an acting agent.
- Past-experience retrieval works best when the query includes a mission and room type.
- Consolidated lessons are not returned by `get_context`.
- Contradiction tracking covers door states, not object sightings.
