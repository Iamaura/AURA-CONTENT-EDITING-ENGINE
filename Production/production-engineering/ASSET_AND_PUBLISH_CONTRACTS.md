# Asset intelligence, dependency resolution and publishing

## Source of truth

Extend [asset record](../workspace/asset-record.template.json), [media record](../workspace/media-record.template.json), [project record](../workspace/project-record.template.json), [role work order](../roles/role-work-order.template.json) and existing provenance registries. Use additive projected records or adapters until version migration is approved. Do not treat the draft [handoff schema](contracts/v1.schema.json) as replacing these canonical formats. Production media, manifests containing private identities or hash evidence, previews and real timing stay in ignored local workspace. Public examples are entirely synthetic.

### Entity model

- **Media**: stable media ID and original immutable file identity; verified path/authorization, byte count/hash and native stream metadata.
- **Asset**: stable asset ID, source/version, logical category and package files, licenses, non-color vs color maps, texture dimensions, topology, UV/scale, compatibility, approved usage, derivative version, dependencies.
- **Shot**: project/shot ID and exact editorial revision; frame/timebase/handles, sources, asset versions, role/tasks, scene/comp, pass/QA and publish references.
- **Artifact**: logical artifact ID, version, kind, immutable file members, input versions, application build/config, time/color/space semantics, evidence/receiving role. An artifact can be a scene, effect configuration, cached simulation, frame sequence, comp, preview, timeline or master.
- **Dependency**: edge from consumer version to exact producer version, role (geometry, camera, texture, mask, source, cue, config, etc.), required/optional, expected identity/hash. Edges are directed and version-specific; work-order references are not permission for a dependency to change.

### Resolve and preflight

Pseudocode: load canonical local registry and approved legacy map; validate stable IDs, explicit versions, unique bindings, path containment via workspace.safe_local and registered drive identity; resolve all required members; verify expected byte/hash and rights appropriate to scope; return structured status, not guessed substitutes. Missing/ambiguous/offline/wrong-drive/unsafe path/tampered/unknown-rights are blockers for the affected stage. No implicit “latest”, arbitrary file-name search, symlink, internal-disk fallback, or silent redownload. Unknown optional data is explicit and independently reviewed. Build forward and reverse edges; reject cycles, duplicate identities and missing required dependency. Verify transitive closure by hashing; a change invalidates only affected proof status, never edits the previous version or changes approvals. Keep historical graph snapshots. Fail safely under interrupted updates and competing writers.

## Semantic asset discovery

Reader builds a disposable local index from existing records; initial baseline Python stdlib SQLite or in-memory search (check runtime support before choosing FTS). Authoritative records remain local JSON. Search only authorized folders/index; no external/private asset upload, service or unapproved model download. Fields: tags and descriptors (material, object, era, texture condition, visual context), geometric bounds, UV quality, map completeness, physical scale, intended shot scale, source/rights and separate branding/likeness status, host compatibility, dependent uses, versioned lookdev evidence, availability. Mark subjective tags as authored/inferred and version the taxonomy. Use filters (license/approval, availability, format, resolution, version) before ranked text retrieval; never let high similarity imply clearance. Search reports why a result matches and why excluded, not just a thumbnail. Compare exact-name and curated query benchmarks; report recall@k/precision@k, p50/p95 latency, index rebuild/size and unknown-rights false admits (target zero). Baseline first rather than promise retrieval speed.

## Publish protocol

States: work_in_progress -> validated -> delivered_for_review -> accepted -> published. Reject/revise/blocked are explicit; new revision restarts affected checks. Acceptance of a handoff is not artist release approval. Source/working scenes remain distinct; no mutable published outputs, no overwrite of known-good versions.

1. Reserve unique output version for a single writer under the canonical existing project/shot or Published library; isolated temporary output.
2. Validate scope and inputs, exact observation of current version and expected fingerprints, required files, native clock/space/pass metadata, rights and path containment. Generate preview and actual required proof only within approval.
3. Receiving role independently verifies the handoff contract and actual output where required; store exact record/artifact IDs and run identity. Reviewer identity string alone is not proof.
4. Recheck version and hash before commit. Publish with verify-before-expose and platform-safe exclusive reservation; prevent overwrite even under a race, keep partial outputs unpublishable; durable receipt includes immutable manifest identity, member hashes, producer, receiving reviewer, host/version, expected tests, status, creation timestamp and scoped decision.
5. Point at a new approved selected version only after review. A changed dependency marks consumers stale for revalidation, without rewriting any old artifacts.
6. Restore previous selection by choosing the previously approved version; restore original verified copies if necessary. Never retire/delete prior versions without separate approval and restore proof.

Schema is a shape contract only. A semantic validator must enforce graph uniqueness/cycles/closure, exact files/rights/known hosts, immutable receipts, ranges/handles, review identity and version binding, and path safety. No schema pass implies these runtime or creative conditions. Use existing workspace/M0–M6 gates, [quality gates](../QUALITY_GATES.md), role handoffs and [delivery](../deliver.py). Keep real proof under existing shot QA, not public GitHub.
