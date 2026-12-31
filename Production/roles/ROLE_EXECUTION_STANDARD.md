# AURA specialist department operating standard

## Why 13 roles
The engine's role cards retain stable legacy file names to preserve existing entrypoints. The roles now have independent execution playbooks. Motion/physical animation stays in role 07; kinetic typography and graphic presets move to role 11. Musical timing/editorial stays in role 09 (legacy filename); grade and online finish move to role 12. Independent QC and rights remains role 10, while role 13 manages delivery/pipeline. No title can bypass the artist's actual decisions. These are role definitions, not a claim that thirteen agents are running.

## Astra orchestration (manual or host-provided subagents)
1. Read [Director's Room](../DIRECTOR_ROOM.md) and [role catalog](role-catalog.json); verify project packet, source inspection and workspace. Create actual run ID in canonical Private/Projects/<id>/00_Admin/DirectorRoom/<run-id>/.
2. For each job instantiate [role-work-order.template.json](role-work-order.template.json) and common [director room work-order](../director-room/work-order.template.json) if existing tooling expects it. The role-specific form extends, does not replace, the common work-order contract. Include role ID, exact document paths, assigned actual person/agent/pass identity, reviewer, shot, input versions/hashes, gallery paths, authorized tools, stage-specific acceptance checks and failure conditions. Output to isolated role/task/version folder; one integration owner.
3. Role reads full own playbook and actual gallery, plus adjacent handoff dependencies; logs reference observations before building. Use independent concept passes first, up to four concurrent lanes by default, reducing as machine constraints demand. No two tasks own same mutable .blend, timeline/database or output path. If host has no subagents, do named sequential passes truthfully; require actual external agent/human review for independence. Do not claim autonomous integration or control of Astra.
4. First return a plan and status, exact inputs and missing dependencies, visual proof target and intended method—not generic style labels. Complete actual minimum proof as prescribed; attach output paths/hashes and test/inspection record. Use public role gallery images for reference-only; all shot media, private approval and actual performance results stay ignored locally.
5. At handoff, receiver checks contract and tests. Store review notes, defect/revision map, approvals and gate results in the isolated project review workspace per canonical standard. If blocked stop/escalate; never invent source timing or substitute unverified generated footage. At motion and release, apply existing independent visual rubric and structural packet validator (which cannot judge visuals/rights/authenticate reviewers).
6. Pilot/approval before full shot chain. Final approved editable source and versioned master require G6 and actual artist release approval. Only promote tested, original reusable assets/presets after clean host reopen and documented provenance/compatibility.

## Production-quality evidence ladder
| Level | Work | What counts | What does not |
|---|---|---|---|
| E0 reference | Observe/clarify | Open actual photo/video page, record detail and source | Link-only or vague adjectives |
| E1 intent | Distinct original concepts | Meaning, visuals, shot geography + source limits and approver | Color-swapped variants |
| E2 feasibility | Technical experiment | Actual frame/scene/matte, supported tool, proof notes | Hypothetical node list as success |
| E3 lookdev | Material/camera/graphic proof | Compared hero stills, actual material/geometry/placement | Static board claimed as animation |
| E4 motion | Shot proof | Original performance in motion, entry/peak/exit, actual timing, before/after | First attractive frame only |
| E5 integration | Approved chain | Full output playback, actual sequence QA, independent review | Self-assessed rubric without evidence |
| E6 delivery | Master/archive | Artist approval, G0–G6, editable sources, checksum, reopen evidence | Link to unverified file or approval claim |

The ladder is explanatory; G0–G6 remain governing. Evidence may be pending legitimately at earlier stages.

## Cross-department boundaries
- Artist identity and approved song always lead. No unsupported body/camera angle, fabricated grip, added music or copied art.
- Use Blender for physical 3D, rigs, camera solve and renders; use native Resolve Free edit/Fusion/Color as tested. Official Blackmagic training includes Studio techniques; the free edition does not guarantee advanced Studio-only features. If camera tracker/AI rotoscope/NR/remote scripting isn't supported on actual host, propose Blender solve, manual roto, approved practical capture or native alternatives, no watermark. Record test result. No purchases, new installs/external code execution without approval.
- All role photos are canonical existing reference-only photos, with per-file rights; original technical diagrams are made for this repository and are illustrative only. Do not put video frames/likeness/private captures in public Git. Observe, interpret, implement originally.
- One source clock. Frame IDs, in/out inclusive vs exclusive and handle convention explicitly recorded. One agreed color/alpha/coordinate contract; no double transforms. Any dependency version update invalidates affected proof.
- World-class execution is a direction, not a quality guarantee or a budget claim. Iterate on a real media proof rather than accumulating effects.
- Do not assign every role to every shot mechanically. Director selects necessary specialist lanes and independent reviewer; show absent/not applicable reasoning, not fictitious completed work.

## First pilot
[Off Trends](../../StudioStudies/OffTrends/production/AGENT_PROMPT.md) is the role-system pilot. Role experts study their gallery, read the specific visual treatment, compare original and approved proposed paths and develop one hardest source-supported shot first. Record actual artist approval before expansion. This framework has not yet run on Astra's workstation.
