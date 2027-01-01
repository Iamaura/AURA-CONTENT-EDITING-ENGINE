---
name: aura-gap-scan
description: Find recurring weaknesses across local evidence. Use for /aura-gap-scan.
---
# Find recurring weaknesses across local evidence

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py gap-scan FINDINGS` with actual inputs. One or more JSON review, assessment, finding or runner reports.

Return the result and evidence tier. Evidence grouped by affected craft, impact and probable cause. Stop on a nonzero exit. Unrecognized evidence or invalid rating requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_evolution.Controls`. Require zero failures and report skips separately.
