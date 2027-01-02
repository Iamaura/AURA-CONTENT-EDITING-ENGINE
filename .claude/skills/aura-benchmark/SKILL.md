---
name: aura-benchmark
description: Inspect original challenge IDs and bind controlled media. Use for /aura-benchmark.
---
# Inspect original challenge IDs and bind controlled media

**Start here:** run `python3.12 Production/connect.py brief aura-benchmark` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py benchmark list` with actual inputs. show ID, bind PLAN, reserve PLAN or unlock PLAN SNAPSHOT.

Return the result and evidence tier. Private versioned binding or a public list. Stop on a nonzero exit. Unknown ID, missing authority, changed hash or reused split requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_benchmarks.Benchmarks`. Require zero failures and report skips separately.
