---
name: aura-calibrate
description: Check reviewer responses to shared examples. Use for /aura-calibrate.
---
# Check reviewer responses to shared examples

**Start here:** run `python3.12 Production/connect.py brief aura-calibrate` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py calibrate INPUT` with actual inputs. Reviewer identity, run and JSON answers.

Return the result and evidence tier. Missed anchors and answer digest. Stop on a nonzero exit. Missing answers or missed critical defects requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_comparison.Decisions`. Require zero failures and report skips separately.
