# Qualification of skills, agents and commands

This implements the evidence contract for [#11](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/11) under [#1](https://github.com/Iamaura/AURA-CONTENT-EDITING-ENGINE/issues/1). Use the [acceptance matrix](acceptance-matrix.json) and [verification standard](README.md) for closure. Every row remains blocked until its own evidence is supplied. The command reads local files and returns JSON. It never grants release permission or changes a lesson.

```sh
python3.12 Production/evaluate.py qualify --summary
python3.12 Production/evaluate.py qualify --id agent:typographer
python3.12 Production/evaluate.py qualify --id skill:camera-move --evidence "$LOCAL_INDEX" --require L3
(cd Production && python3.12 -m unittest -v test_qualify)
```

A successful inventory exits 0 even if evidence is pending. Use `--require` to fail below a level. Exit 1 indicates a failed row or unmet level. Exit 2 indicates malformed input or a missing registry item. Keep real indices, receipts, output and errors in the registered private project. Only synthetic inputs belong in CI.

## SK-01. Read the current contract

The [specification](qualification.json) pins required IDs. Discovery automatically includes new skills and agents. Slash commands use their existing skill ID. Inspect the row's brief, handoff, named dependencies, pitfalls, acceptance test, mode and 14 checks. Skills with no motion exception require motion. Follow the role and approval rules in the brief. Document any unsupported behavior as blocked.

Each contract digest covers the spec, briefing files, explicitly named implementation files, and linked skills and agent briefings. It cannot enumerate arbitrary shell behavior, unnamed imports or external services. A code change outside those files requires the owner to invalidate affected receipts manually. Record the implementation commit and environment every time. Upstream status and recipe observations retain their historical source. PATH lookup and the running Python's package metadata measure discoverability only. Use `Production/studio.py` on the approved host to inspect actual apps and the media drive. Missing runtime evidence blocks qualification. No new software is authorized by this command.

## SK-02. Collect behavioral evidence

Use the [index schema](qualification.schema.json). Each record includes an ID and pointers to independent files. A pointer has `path` in portable Private notation and an exact file `sha256`. Keep dated versions. Select current evidence deliberately. Stale or failed submissions block the row. Omit unperformed checks. Do not fill in example reviews.

- **L2** needs an invocation JSON containing the row's `id`, `contract_sha256`, exact `implementation_commit`, `run_id`, `maker_id`, timezone-aware `date`, `command`, `host` including versions, `fixture_version`, `authorized` and `installed_host` true, integer `exit` zero, `handoff` naming the recipient, plus `receipt` and `output` pointers. A slash command requires the actual slash invocation at the start of `command`. A Python subprocess smoke test alone cannot qualify a slash command.
- Include `checks` keyed by [axis](qualification.json). Each value needs `expected`, `observed`, `result` and a `log` pointer. A passing negative control describes the expected rejection. L2 requires execution. L3 requires all 14 passing checks, including feedback, a held-out input and repeatability. Preserve raw versions, timecodes, measurements, failures and limitations in the logs. Do not combine unrelated partial invocations.
- **L3** adds an independent `review` JSON with `reviewer_id`, `run_id`, `date`, `findings`, `invocation_sha256` and decision `accept`. For motion include `full_playback` true in the review and expected `frames` in the invocation. Use the moving output, or include a separate `motion` pointer for a critic returning notes about a film. The validator checks the full picture, frame count and changing frames. An unresolved picture flag blocks the submission. A human must still verify legibility, musical timing, handoff quality and the truth of the test observations.

## SK-03. Demonstrate use in production

For **L4**, include a `packet` pointer to an existing accepted Director's Room motion or delivery packet. In the invocation add `production` true, `shot_id`, the original `source` pointer and `shot_frames` for a behavior-only capability. The scoped `owner` JSON requires artist IAMAURA, scope qualification, decision approved, exact words in `said`, date, project_id, source_sha256, artifact_sha256 (the moving shot), packet_sha256, review_sha256 and invocation_sha256. Record this only after an actual artist decision. G0–G6 and the normal release checks still apply separately.

**L5** requires at least two such records with explicit artist acknowledgement of signature use (`signature` true on each), different projects, build runs, sources and motion proofs. Distinct hashes alone cannot establish distinct artistic contexts. Reviewers must check this, attest to real identities and confirm decisions against the original evidence. The tool verifies consistency and artifact hashes. It cannot authenticate typed claims or determine artistic mastery. Synthetic fixtures exercise logic only.

### Reproduce seven CLI handoffs

On a committed checkout with the registered drive, run the following with your actual runner ID. The probe saves per-command JSON and raw receipts under a new private effects-lab QA directory, reads them back through the qualification gate and prints the physical index path.

```sh
INDEX=$(python3.12 Production/verification/qualification_smoke.py --maker "$RUNNER_ID") &&
python3.12 Production/evaluate.py qualify --summary --evidence "$INDEX"
```

These observations concern the Python interface only. They cover benchmark listing, the typography exercise, ranking a synthetic finding, choosing an experiment, counting a sample ledger, generating blank calibration anchors and inventorying the registry. No reviewer or creative result is implied. An invocation with `interface` set to `backend` requires matching command, zero exit and decoded stdout in the receipt. It can reach only `backend_level` L2. The slash command stays blocked until it has its own evidence. Keep the index private.

## SK-04–05: Division 06 transfer examinations

The [Division 06 curriculum](division06/README.md#craft-academy-existing-qualification-not-a-separate-registry) adds a practical exercise for each existing specialist and a protocol for selecting capability-specific exercises against all 14 current checks. Actual transfer requires a withheld authorized context and independent proof of usable handoff. Existing L1–L5 criteria and exact invocation receipts are unchanged; a diagnostic calculator is not a qualification receipt.
