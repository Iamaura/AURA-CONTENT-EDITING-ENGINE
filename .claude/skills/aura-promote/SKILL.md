---
name: aura-promote
description: Register a new benchmark champion after approval. Use for /aura-promote.
---
# Register a new benchmark champion after approval

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py promote BINDING RUN DECISION` with actual inputs. Exact binding, reviewed run and artist decision JSON.

Return the result and evidence tier. Versioned champion receipt only. Stop on a nonzero exit. Stale motion evidence, unsuitable scores or missing authority requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_comparison.Screening`. Require zero failures and report skips separately.
