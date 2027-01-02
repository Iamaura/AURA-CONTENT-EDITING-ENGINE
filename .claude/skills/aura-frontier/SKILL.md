---
name: aura-frontier
description: Retrieve scoped creative memory and record a bounded experiment. Use for /aura-frontier.
---
# Retrieve scoped creative memory and record a bounded experiment

**Start here:** run `python3.12 Production/connect.py brief aura-frontier` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py frontier recall QUERY` with actual inputs. recall QUERY [--project ID] or record PROJECT_JSON.

Return the result and evidence tier. Private observations or one append-only receipt. Stop on a nonzero exit. Unknown project storage, missing proof, overwrite or invalid scope requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_evolution.Memory`. Require zero failures and report skips separately.
