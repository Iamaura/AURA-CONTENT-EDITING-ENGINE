---
name: aura-calibrate
description: Check reviewer responses to shared examples. Use for /aura-calibrate.
---
# Check reviewer responses to shared examples

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py calibrate INPUT` with actual inputs. Reviewer identity, run and JSON answers.

Return the result and evidence tier. Missed anchors and answer digest. Stop on a nonzero exit. Missing answers or missed critical defects requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_comparison.Decisions`. Require zero failures and report skips separately.
