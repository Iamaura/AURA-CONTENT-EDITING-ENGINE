---
name: aura-regression
description: Run regression tests and compare versioned evidence. Use for /aura-regression.
---
# Run regression tests and compare versioned evidence

**Start here:** run `python3.12 Production/connect.py brief aura-regression` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py regression run --public` with actual inputs. diff OLD_REPORT NEW_REPORT, ledger PLAN or run --mutate.

Return the result and evidence tier. Test report, detected losses or continuous frame counts. Stop on a nonzero exit. Lost coverage, failed controls or an incomplete interval requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_evolution.Controls`. Require zero failures and report skips separately.
