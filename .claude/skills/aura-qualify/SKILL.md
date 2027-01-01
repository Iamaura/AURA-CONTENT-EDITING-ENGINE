---
name: aura-qualify
description: Audit live skill, command and agent maturity. Use for /aura-qualify.
---
# Audit live skill, command and agent maturity

Read [the evaluation guide](../../../Production/verification/EVALUATION.md). Use the existing project and verify the scope. Keep private reports local.

Run `python3.12 Production/evaluate.py qualify --summary` with actual inputs. Optional --evidence FILE --id ID --require L3.

Return the result and evidence tier. Inventory, current evidence and deficiencies. Stop on a nonzero exit. Missing proof for requested level or invalid contract requires resolution. Preserve the previous version. No release authority.

Run the relevant controls from Production with `python3.12 -m unittest test_qualify.Inventory`. Require zero failures and report skips separately.
