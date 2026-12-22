# Implementation choices for candidate review
- Rank by weighted overlap. A full scan is easy to inspect with 22 records. BM25 would require extra preprocessing and would still need structured room comparisons.
- Keep directional histories. Overwriting a door loses the evidence required by demo 7. Inferring reverse crossings could introduce unsupported evidence.
- Count distinct source IDs for warnings. Weighting by repetitions could let a single record dominate. Avoid treating these fractions as calibrated probabilities.
- Use a short alias table. A larger embedding model would add dependencies for a small dataset. Test unseen words before extending the table.
- Keep the baseline when tied on development accuracy. Picking by holdout scores would make the final assessment less independent.
