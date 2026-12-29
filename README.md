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

## Screen Recording
https://drive.google.com/file/d/1STCVUluE7fV7w59B1wFCYlLhflOAfXSt/view?usp=drive_link

## Limitations
1. No agent integration yet: The memory component is not yet integrated with an acting agent.
2. Context-dependent retrieval: Past-experience retrieval works best when queries include both a mission and a room type.
3. Lesson retrieval: Consolidated lessons are stored but are not currently returned by get_context.
4. Limited contradiction tracking: Contradiction detection currently covers door states but does not extend to object sightings.
