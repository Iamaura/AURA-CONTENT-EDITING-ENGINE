# Division 07 benchmark and evidence protocol

Machine-readable [benchmark plan](benchmarks.json) is supplemental to [existing acceptance matrix](../verification/acceptance-matrix.json), [benchmark exam](../benchmark/README.md), [verification](../verification/README.md) and G0–G6. Do not change their scores or close their issues on a new research document. All 14 planned outcomes start not_run.

## Order
P0: RES-001 first; then RES-002/003, FUS-001/002/003, AV-001 and AUT-001 after dependencies. P1: FUS-004/005/007, original effect FUS-006 after foundation, FIN-001 after handoff. P2: PERF-001 after interchange and 3D. Keep the existing world-morphing backlog order where compatible. No running licensed/third-party software, production projects or motion proof without scope approval.

Each experiment states test tier, synthetic fixture, dependency IDs, acceptance criterion, negative control and links to existing verification IDs. T0/T1 public checker/tests validate schema only. T3 = actual installed authorized host; T4 = real motion and independent/artist gates; never claim success based on public CI. No test may use unlicensed footage or music. Use neutral geometry/colors and synthetic time/flash cues; use own media only from authorized local files and never upload it.

## Host census instructions
- Run actual [studio.py](../studio.py) read-only in approved workstation with storage available; observe About Resolve manually. Recheck permissions and exact version. Copy template privately after approval; preserve evidence logs locally. `python3 Production/resolve_lab.py report --evidence <private-host-record.json>` reads an existing evidence file only. Nothing created by checker.
- Each row: `target_type` = capability/node, `id`, `outcome` = pass/fail/blocked/not_applicable; `method` = native/external/manual/aura; `benchmark_id` exact linked case (for nodes use their parent capability benchmark); `observed`, `log_ref` non-empty. Node pass also requires `internal_id` actually observed. Node/Free restrictions cannot be overridden by a row. Mark Studio-only blocked; don't use that feature in Free. External alternative belongs to its own route ID, not native pass on restricted feature. Context missing = no row/not_run.
- Snapshot: actual_host, run ID, observed UTC/offset timestamp, implementation commit, exact edition Free or Studio, version/build/distribution, OS, GPU, RAM. Host version or edition change creates a new record. The checker does not authenticate evidence or assert that numeric/visual acceptance has been met; it only checks claimed record consistency and summarizes outcomes. Studio results never certify Free. No private host inventory or local media references in Git.
- Store per-experiment logs in ignored Private approved project folder: fixture/source hash, baseline, exact settings, expected vs observed, exit status, artifact refs/hash, failures, environment, duration, reviewer scope and artist decision. For repeated renders record median/p95 and cold/warm conditions; do not invent threshold after viewing.
- Use actual independent reviewer to evaluate motion first at speed with music (authorized original master only), then silently, frame-by-frame; retain G0–G6/34-of-40 thresholds and all existing hard stops. Research status doesn't replace benchmark exam, artist approval or formal promotion.

## Public static test
```sh
python3 Production/resolve_lab.py validate
python3 Production/resolve_lab.py report
python3 -m unittest discover -s Production -p test_resolve_lab.py -v
```
The static suite checks registry references, dependency cycles, initial not_run status, host evidence omissions and false native Free claims. No media or device required. Integrate in public existing test runner; do not mislabel the static test as host verification.
