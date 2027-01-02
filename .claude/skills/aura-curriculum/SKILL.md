---
name: aura-curriculum
description: Select existing research and a measurable exercise. Use for /aura-curriculum.
---
# Select existing research and a measurable exercise

**Start here:** run `python3.12 Production/connect.py brief aura-curriculum` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py curriculum typography` with actual inputs. One director rubric key or technical.

Return the result and evidence tier. Resources, proposed experiment, acceptance and rejection rules. Stop on a nonzero exit. Unknown category or missing resource card requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_evolution.Controls`. Require zero failures and report skips separately.
