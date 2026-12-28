# What should the robot trust?

An earlier success in another house can be useful even when the same action fails here. In the example run, exp_001 recommends heading north. At step 4 the north door at L1 is locked. Demo 4 returns the prior ID and the complete failed event together. A caller can see why the recommendation is unreliable here.

## Two memory layers

The prior layer loads 22 records from JSON. Each retains its original action, outcome and source ID. The current layer copies events in arrival order, so modifying an input later cannot change history. Sightings carry their step and confidence. A successful move appends its destination to the route. The failed north move never adds a duplicate stop.

Door records are indexed by departure room and direction. Each new observation appends evidence. A change marks the previous uninterrupted state as contradicted. In the separate changing-door run, L1 north was locked at step 2, open at step 6 and locked again at step 9. Step 9 supersedes step 6. A failed action with an unrelated cause cannot establish a lock. A listed, untested exit remains unknown. Confidence 1 for a recorded outcome means the log explicitly reported it. Future availability remains uncertain.

## Retrieval and consolidation

For each prior example the score adds 0.35 for matching room type, 0.45 times object overlap and 0.20 times mission word overlap. Overlap is intersection size divided by union size, with empty unions scoring zero. Objects include doorway glimpses. A small alias table normalizes three common labels. A complete disagreement on both objects and mission reduces a room-only match to 0.15 when both query fields are present. A matching mission for a room-independent example earns at least 0.60. Keep the top three at or above 0.35 and break ties by ID. For the dining query exp_003 scores 0.85, from 0.35 + 0.45 × 2/3 + 0.20.

Consolidation groups prior records by action and mission before the first comma. Three failed photos (exp_006, exp_013, exp_014) suggest checking the target and restrictions before photographing. The success exp_003 reduces support from 3/3 to 3/4. This fraction describes distinct records. It is sensitive to how the examples were selected and ignores times_observed. The lesson is a warning, not a prediction of the next photo's success.
No lesson is created unless failures outnumber successes, so a tie or a successful majority produces none.

## Evaluation

Run tests/evaluate.py inside round1/track1_memory. Every named Boolean check counts once. Six supplied queries have manually chosen top results (003, 022, 001, 008, empty, 001 in query order). Six other checks cover route, failure step, conflict, last sighting, consolidation and door history. Fourteen custom checks cover edge cases including repeated door changes, mutation of inputs and absent or unfamiliar cues.

| Evaluation | Full | No cutoff |
|---|---:|---:|
| Supplied data | 12/12 | 11/12 |
| Custom cases | 14/14 | 11/14 |

The ablation changes only the cutoff to zero. It admits weak or zero-score records for the garage, empty input, a garden and an unrelated hallway. The remaining checks are unchanged. All eight demo files also report ok. These are local regression checks with author-defined expectations, including cases used to tune the rules. They do not estimate performance on unseen houses.

## Three failures observed during development

| Input | Initial result | Expected result | Cause and change |
|---|---|---|---|
| Mission “return to start” alone | Empty | exp_016 first | Mission weight capped at 0.20. Added the exact word-set match for generic records. |
| Hallway, violin, tune violin | Unrelated hallway records | Empty | Room weight alone met the cutoff. Reduced it when both other signals disagree. |
| Only “hoover” visible | Empty | exp_018 first | Literal label equality missed vacuum. Added alias normalization and tested the specific ID. |

All three now pass. The first synonym test only checked for a nonempty list, so the ablation could pass it with a random result. The revised test checks the top ID.

## Limitations and next experiment

Pooling glimpses loses direction. A fridge west of the robot could match a prior record describing a fridge to the east. The three aliases also risk merging distinct items. Next, test mirrored hallway observations and previously unseen synonyms on a separate evaluation set before tuning weights again.

## Weight sensitivity

The agent wrote 16 development queries and 10 separate holdout queries with manually chosen acceptable top IDs or an empty result. Each correct first result or correct abstention earns one point. At a fixed 0.35 cutoff, 77 of 231 five-percentage-point weight combinations scored 16/16 on development. The preset tie-break favoured the smallest squared change from the baseline, retaining 35% room, 45% objects and 20% mission. The selected and baseline models are identical. They scored 9/10 on the holdout. With no room, lamp, desk and notebook, and the goal “inspect desk”, exp_008 scored 0.45 × 2/3 = 0.30. Retrieval abstained despite the expected desk and lamp match. The small, agent-labelled sample cannot establish unique optimal weights. This experiment measures the first result only.
