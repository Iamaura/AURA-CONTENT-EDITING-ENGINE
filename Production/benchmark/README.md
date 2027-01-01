# Versioned motion benchmarks · #8 / WM-01–03

[Exam](exam.json) remains the source for the twelve permanent IDs, technique references, criteria, tool starting points and exam credit. [Library v1](library.v1.json) adds an original experiment for each, plus three development challenges. Aura Press asks what remains after the ink lifts. Swell tests displaced water against a flat optical control. Threshold uses perspective to make a path appear in the gaps between letters. A tool named in a brief is a starting point. The free-surface simulation and embossing are research tasks. Nothing here asserts a built render or approved treatment.

`show` joins both manifests. The ten exam names correspond by position to the ten Director’s Room criteria. References are for craft study only. Review the actual performance and design the word, space and performer action together. A missing angle or gesture calls for a different treatment or artist-approved capture. Record a readable interval, entry, peak, settle and any exceptions for every shot in the [private ledger](../templates/PROJECT_PACKET.md#sequence-state-ledger).

## Development lane

Run from the engine root. Public catalog commands require no drive.

```sh
python3 Production/evaluate.py benchmark list
python3 Production/evaluate.py benchmark show aura-press
python3 -m unittest discover -s Production -p test_benchmarks.py
```

Before private work, check `python3 Production/workspace.py storage`. Use a new [private plan](plan.schema.json) per experiment. Use absolute physical paths on the registered drive under Library or Projects. The example strings stand for local inputs and will fail as written.

```json
{
  "run_id": "trial-01",
  "benchmark_id": "aura-press",
  "version": 1,
  "source": "<authorized complete shot with original audio>",
  "source_version": "<stable plate ID and revision>",
  "authorization": "<record of rights, treatment selection and motion scope for this exact input>",
  "maker": "<candidate builder ID>",
  "hypothesis": "A shoulder crease lifting the ink will make the emphasis read through contact.",
  "baseline": "<specific control recipe, versions, seed, asset IDs and settings>",
  "novelty": "Ink departs but the pressure remains visible in the portrait."
}
```

```sh
python3 Production/evaluate.py benchmark bind "$PLAN"
python3 Production/evaluate.py benchmark verify "$BINDING"
python3 Production/evaluate.py compare plan "$BINDING" "$COMPARISON_PLAN"
# Only after approval, produce one separate candidate and follow the comparison protocol.
python3 Production/evaluate.py benchmark history "$BINDING"
```

Bind prints the path to use as BINDING. Keep the plan, decision and complete source in place. The binding pins their bytes, the challenge, maker, hypothesis and proposed novelty before rendering. It measures the native raster, packet clock, frame total, color space where available and sound format. Variable-rate material outside one time-base tick of the declared clock needs a separately approved, conformed control. No conversion runs here. Human custody must verify the rights and exact approval scope before use. A document hash alone cannot grant consent.

Use the same run ID, hypothesis and maker when [planning the comparison](../verification/COMPARISON.md). Keep history private to the producer until all votes are sealed. It reads the current binding, previous renders, champion receipt chain, candidate paths, disputed or rejected scores, regressions and approval remarks. Empty fields mean no linked evidence. Record any other artist feedback in a [private learning record](../director-personality/learning-record.template.json) for that run. An eligible comparison still needs actual artist approval to advance. A benchmark receipt grants neither release nor exam credit. Run `python3 Production/exam.py status` separately. Never award artistic points to synthetic fixtures.

## Unseen lane

An independent custodian must keep the actual case, source and variants separate from development. Use a fresh authorized take and original case. Add `custodian` and `unseen_case` to the private plan. The maker and custodian must be distinct. Reserve **before** any source goes into a development batch. Freeze the implementation and parameters before revealing inputs. Only the custodian runs the frozen candidate and an unchanged control.

```sh
python3 Production/evaluate.py benchmark reserve "$HELD_PLAN"
# Once the build is frozen, the custodian unlocks it once.
python3 Production/evaluate.py benchmark unlock "$HELD_PLAN" "$FROZEN_BUILD"
```

The reservation includes a content commitment with no case text. Unlock verifies the commitment, binds the frozen implementation bytes and consumes the run ID. Use the returned binding path for comparison, including the frozen file's SHA-256 as `implementation_sha256` in the comparison plan. Only one comparison may be planned for that holdout. Retire the case after exposure even if it failed. Retest improvements on a fresh holdout.

This is a procedural separation with exact-byte guards. It cannot authenticate who operated the machine, protect secrets on a shared drive, prove what executable ran, or detect related takes and transcodes. The custodian must exclude the whole take family, control access and log execution. An unseen challenge requires genuinely unseen material. No unseen test is claimed on the public examples.

Preserve v1 and the original exam. Add a new version and loader when objectives change, retain old loaders and compare versions only after reestablishing matched controls. Keep private files at the registered effects-lab review root under Benchmarks. The catalog stores no private results or source material.
