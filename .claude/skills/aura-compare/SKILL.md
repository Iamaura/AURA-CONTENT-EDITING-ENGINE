---
name: aura-compare
description: Prepare anonymous motion pairs and compare reviews. Use for /aura-compare.
---
# Prepare anonymous motion pairs and compare reviews

**Start here:** run `python3.12 Production/connect.py brief aura-compare` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py compare plan BINDING PLAN` with actual inputs. blind BINDING RUN or assess BINDING RUN VOTE1 VOTE2 [--judge VOTE3].

Return the result and evidence tier. Separate key, screening copies and a review decision. Stop on a nonzero exit. Invalid controls, self-review, unresolved disagreement or regression requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_comparison.Screening`. Require zero failures and report skips separately.
