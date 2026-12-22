# Development log
## 2026-12-21
Compared the tracks and inspected the supplied kit. Spatial was the initial preference. Its unfinished demos returned not_implemented. Next step was to reconsider the time budget.
## 2026-12-22
Selected Memory. The coding agent ran the baseline and implemented retrieval, run history and consolidation. Tests exposed a missing generic return lesson, irrelevant hallway matches and a vocabulary mismatch. Revised the rules and reran tests with and without a threshold. Next, review examples personally, record the walkthrough and complete submission evidence.
The 231-combination search retained the default weights. Changed the room-only penalty to check absent overlap directly so it works across weights. One new holdout miss remains documented.
