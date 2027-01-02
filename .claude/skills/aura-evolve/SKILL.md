---
name: aura-evolve
description: Select the next reversible improvement from measured gaps. Use for /aura-evolve.
---
# Select the next reversible improvement from measured gaps

**Start here:** run `python3.12 Production/connect.py brief aura-evolve` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py evolve FINDINGS` with actual inputs. One or more JSON evidence reports.

Return the result and evidence tier. Ranked issue candidates and first controlled experiment. Stop on a nonzero exit. Invalid findings or missing required evidence fields requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_evolution.Controls`. Require zero failures and report skips separately.
