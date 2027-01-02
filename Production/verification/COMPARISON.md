# Private comparative screening

This extends #1, #2 and #8. Start from the [existing exam](../benchmark/exam.json) and [Director’s Room](../DIRECTOR_ROOM.md). A comparison chooses a benchmark version only. It cannot enter the exam, authorize a shoot, clear rights, qualify an agent or permit release. Keep every input, output and terminal report on the registered private workspace. Use a single custodian per run. No uploads.

## Register the change

First use `evaluate.py benchmark bind` or a custodian's frozen holdout unlock. Keep the full authorized source, both renders and the unchanged audio at matching native frame times. Use project-local versioned files. Determine the implementation change, the aspect expected to improve and the observable success criterion before creating a candidate. Use the existing ten named criteria in [the gate](../director_gate.py).

Run from the checkout. Uppercase arguments below represent private paths or IDs.

```sh
python3 Production/evaluate.py compare plan BINDING PLAN.json
# After separate proof authorization, render once at the new path.
python3 Production/evaluate.py compare blind BINDING RUN
python3 Production/evaluate.py calibrate
python3 Production/evaluate.py calibrate ANSWERS.json
python3 Production/evaluate.py compare assess BINDING RUN FIRST.json SECOND.json
# Only on an adjudicate result
python3 Production/evaluate.py compare assess BINDING RUN FIRST.json SECOND.json --judge THIRD.json
# Only after an eligible result and the actual artist decision
python3 Production/evaluate.py promote BINDING RUN DECISION.json
```

Example PLAN.json structure with placeholders. Match the benchmark binding’s run, hypothesis and maker. Only holdout requires an additional top-level `implementation_sha256` matching its frozen implementation. The custodian must verify the render used it. One holdout plan consumes its reservation, including a failed run. Locking a record on disk cannot enforce secrecy between processes with the same access.

```json
{
  "run_id":"trial-01",
  "hypothesis":"Let the gesture press a word into paper so its contour remains legible after the light passes.",
  "target":"typography",
  "champion":{"path":"Private/Projects/effects-lab/06_Review/Previews/base.mov","version":"v1","builder_id":"BUILDER1","builder_run_id":"BUILD1","sha256":"FULL_FILE_DIGEST"},
  "candidate":{"path":"Private/Projects/effects-lab/06_Review/Previews/new.mov","version":"v2","builder_id":"MAKER","builder_run_id":"BUILD2"}
}
```

The run stores a separate, exclusive-create plan digest in `receipts/RUN/plan.json`. Keep a copy of the printed plan digest with the custodian. Before voting the tool binds the role assignment, render and remux hashes, measurements, plan and private random salt into the ticket. Only the ticket digest enters the separate screening receipt and votes. Assessment and promotion recheck these links, the files and the distinct label hashes. Run folders predating these receipts need a fresh comparison. This catches file changes, while a person with write access to every record could rewrite the evidence. Keep the custodian's independent copy.

Generation zero uses an **unapproved baseline**. Later plans must use the exact last champion record for this challenge and source digest. Preserve every earlier file. The checks cover two-stream files with constant frame rate, native raster, source clock, complete picture decode and exact audio via [av.py](../av.py). Any findings block screening, including deliberate flashes needing separate review. Source attribution, color accuracy, originality and artistic merit still need review. A failed run stays on disk. On development inputs use a new run and new files to fix it.

## Blind review

The custodian keeps the key outside `screening/` under the benchmark workspace’s `comparisons/RUN/`. Give authorized independent reviewers only the screening folder plus the neutral brief, target rubric and authorized source for comparison. The same randomized order applies to both reviewers. The tool remuxes A and B, strips container metadata and chapters, checks their decoded pictures against the inputs and rejects identical decoded pictures. Inspect for visual credits, distinctive encoding clues or any identifying marks before handoff. The command cannot conceal a recognizable prior cut. Reassign a reviewer who knows the mapping. Never expose the key, builder argument, private assessment or original filenames before voting.

1. Each reviewer completes a calibration sheet separately. Running `calibrate` without input prints a blank. Review missed anchors until the three cases are interpreted consistently. These written examples check rubric comprehension only. Actual repeatability needs independent calibration screenings.
2. Each reviewer copies the blank review JSON outside the screening folder, enters distinct IDs, dated ISO timestamps with timezone, a separate calibration run, a preference of A, B or tie, reasons and trade-offs. Watch both complete files with sound, then step suspect frames. Each card cites a zero-based frame, observation, integer scores, explicit hard-stop booleans and defects. For each defect record `frame`, `seen`, `fix`, `critical`. Any non-perfect score needs defects. Include exam-specific violations such as imitation, absent word or world without approval, damaged lip sync, altered sound, pasted performance and unmotivated camera as critical defects.
3. Assessment freezes the original votes and records all category deltas and regressions. Every candidate scorecard must reach 34/40 and at least 3 for each criterion with no failed hard stop or critical defect. A veto rejects the version. Preference disagreement, a two-point category spread, different regression findings or conflicting target direction require a third independent adjudicator. They must include the disputed pair’s `resolves` digest in a new blind card and explain the resolution. No averaging, repeat adjudication or replacing a vote. A tie or failure to improve the prespecified target retains the baseline. Explicitly discuss regressions with the artist.
4. For promotion require a valid director motion packet, review evidence, a human check of gates and later IAMAURA approval. DECISION.json must contain `artist` equal to `IAMAURA`, `ledger` (absolute path to the private interval file including the candidate’s `artifact_sha256`), `ledger_sha256` (parsed JSON digest), `scope` equal to `benchmark`, `decision` equal to `approved`, actual artist words in `said`, `artist_decision_id`, timezone-aware `date`, the candidate file’s `sha256`, `assessment_sha256` from assess, absolute project-local `motion_packet`, `packet_sha256` and `gates` containing G0 through G6 set to true. Packet and assessment digests use `benchmarks.digest` on parsed JSON. The shot and builder must match. Confirm authority with the artist directly. Typed identities, claims and local files do not authenticate their authors. This check establishes structural agreement only.

Successful promotion appends an exclusive generation receipt under `champions/BENCHMARK/SOURCE_DIGEST/`. No render is overwritten. Never treat a superseded vote as current. Record corrections under a fresh run. The command does not detect external revocations or malicious local rewrites.

Exit 0 indicates the requested operation succeeded. Exit 1 flags calibration errors or an adverse or disputed outcome. Malformed or missing evidence, changed inputs, a stale champion, incomplete screening or repeated writes block with an error. Run `cd Production && python3 -m unittest -v test_comparison` for synthetic decisions, negative controls and a complete A/B comparison with generated motion and silence. FFmpeg and FFprobe are needed for the screening tests. Synthetic records confer no artist credit.

## Division 06 reliability and study controls

Use [Division 06](division06/README.md#study-protocol--no-approval-from-diagnostics) for custodian-labeled clean/defective motion calibration, source take-family separation, preregistered target/tolerance and separate counterbalanced diagnostic screenings. The original comparison receipt and sealed votes remain authoritative; do not repeat votes to chase promotion. `study critic`, `study order`, `study splits` and `study controls` compute limited diagnostics on supplied records, not actual reviewer independence or a promotion decision.
