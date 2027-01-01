#!/usr/bin/env python3
"""Structural (not creative or rights) validation of a private director-room packet."""
import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import unicodedata
import sys

from workspace import safe_local

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("pitch", "lookdev", "motion", "delivery")
CRITERIA = ("narrative", "performance", "art_direction", "composition",
            "light_material", "motion_transition", "typography", "integration",
            "musical_timing", "originality_reuse")
HARD_STOPS = ("authorized_source_rights", "identity_integrity", "technical_integrity",
              "verified_timing_and_host", "preserved_approved_work", "actual_review")


LIMIT = ("Names, run IDs and the artist's words are typed in. This proves the records agree with each other and with the exact files. "
         "It does not prove who typed them.")


def who(name):
    """The same name written differently is the same name."""
    return "".join(c for c in unicodedata.normalize("NFKC", name).casefold() if c.isalnum()) if isinstance(name, str) else ""


def when(text):
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
        return t if t.tzinfo and t <= datetime.now(timezone.utc) + timedelta(minutes=5) else None  # nobody decides in the future
    except ValueError:
        return None


def locate(root, relative):
    # The live repository keeps Private/Projects on the external media drive.
    return safe_local(relative) if root == ROOT else (root / relative).resolve()


def validate(packet, root=ROOT, dates=None):
    errors = []

    def need(condition, message):
        if not condition:
            errors.append(message)
        return condition

    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())

    def obj(value):
        return value if isinstance(value, dict) else {}

    def seq(value):
        return value if isinstance(value, list) else []

    def digest(path):
        h = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                h.update(block)
        return h.hexdigest()

    project = packet.get("project_id")
    if not need(isinstance(project, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", project),
                "valid project_id required"):
        return errors
    stage = packet.get("stage")
    if not need(stage in STAGES, "unknown stage"):
        return errors
    canonical = locate(root, f"Private/Projects/{project}")

    def artifact(value, label):
        entry = obj(value)
        relative = entry.get("path")
        expected = entry.get("sha256")
        if not need(nonempty(relative) and len(relative) < 500 and not Path(relative).is_absolute() and
                    ".." not in Path(relative).parts and "\\" not in relative,
                    f"{label}: repo-relative path required"):
            return
        try:
            path = locate(root, relative)
        except ValueError as exc:
            errors.append(f"{label}: {exc}")
            return
        # Review evidence remains in the canonical private workspace.
        if not need(path.is_relative_to(canonical) and path.is_file(),
                    f"{label}: missing or outside private project: {relative}"):
            return
        if need(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected),
                f"{label}: invalid sha256"):
            try:
                need(digest(path) == expected, f"{label}: file digest mismatch")
            except OSError as exc:
                errors.append(f"{label}: cannot read {exc}")
                return
            return path

    def record(value, label):
        """A review or decision is a readable file, not just a name for one."""
        path = artifact(value, label)
        if not path:
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            data = None
        need(isinstance(data, dict) and data, f"{label}: must be a JSON record")
        return obj(data)

    def review(entry, label, target, builders, shot_id=None):
        """An accepted review by someone else, in another run, of exactly this file. Returns its date."""
        entry = obj(entry)
        names, runs = builders
        need(who(entry.get("reviewer_id")) and who(entry.get("reviewer_id")) not in names,
             f"{label}: distinct actual reviewer ID required")
        need(who(entry.get("run_id")) and who(entry.get("run_id")) not in runs,
             f"{label}: review must come from a different run than the build")
        need(entry.get("decision") == "accept", f"{label}: review not accepted")
        scores = obj(entry.get("scores"))
        valid = all(type(scores.get(key)) is int and 3 <= scores[key] <= 4 for key in CRITERIA)
        need(valid and sum(scores[key] for key in CRITERIA) >= 34,
             f"{label}: rubric needs >=34/40, no score <3")
        stops = obj(entry.get("hard_stops_passed"))
        need(all(stops.get(key) is True for key in HARD_STOPS), f"{label}: unresolved hard stop")
        proof = record(entry.get("record"), f"{label} evidence")
        need(nonempty(target) and proof.get("artifact_sha256") == target,
             f"{label}: the review is of a different file than the one shown")
        for key in ("reviewer_id", "run_id", "decision", "scores", "hard_stops_passed"):
            need(proof.get(key) == entry.get(key), f"{label}: {key} differs from the review record")
        if shot_id is not None:
            need(proof.get("shot_id") == shot_id, f"{label}: the review record is for another shot")
        defects = proof.get("defects")
        need(isinstance(defects, list) and (bool(defects) or valid and all(scores[k] == 4 for k in CRITERIA)),
             f"{label}: name the defects seen")
        date = when(proof.get("date"))
        need(date, f"{label}: review date with time zone required, and not in the future")
        return date

    need(packet.get("schema_version") == 1, "schema_version must be 1")
    need(nonempty(packet.get("run_id")), "run_id required")
    artifact(packet.get("baseline"), "baseline")
    artifact(packet.get("source_inspection"), "source inspection")
    mode = packet.get("concept_mode")
    need(mode in ("parallel", "sequential"), "concept_mode required")
    entries = seq(packet.get("concepts"))
    need(len(entries) >= 3, "three concept proposals required")
    ids, authors = [], []
    for i, value in enumerate(entries):
        item = obj(value)
        ids.append(item.get("id"))
        authors.append(item.get("author_id"))
        for key in ("id", "author_id", "thesis", "motion_grammar"):
            need(nonempty(item.get(key)), f"concept {i}: {key} required")
        panels = seq(item.get("visuals"))
        need(len(panels) >= 2, f"concept {i}: two visual artifacts required")
        for j, visual in enumerate(panels):
            artifact(visual, f"concept {i} visual {j}")
        panel_paths = [obj(v).get("path") for v in panels]
        need(len(set(str(p) for p in panel_paths)) == len(panel_paths),
             f"concept {i}: distinct visual paths required")
    need(len(set(str(x) for x in ids)) == len(ids), "concept IDs must be unique")
    if mode == "parallel":
        need(len(set(str(x) for x in authors)) == len(authors),
             "parallel proposals require distinct author IDs")
    if stage == "pitch":
        return errors

    approval = obj(packet.get("treatment_approval"))
    need(approval.get("status") == "approved" and approval.get("selected_concept") in ids
         and nonempty(approval.get("artist_decision_id")),
         "recorded artist treatment selection required")
    decision = record(approval.get("record"), "treatment approval record")
    need(decision.get("decision") == "approved" and nonempty(decision.get("said")) and
         all(decision.get(k) == approval.get(k) for k in ("selected_concept", "artist_decision_id")),
         "treatment approval record must hold the artist's words and the same choice")

    planned = seq(packet.get("planned_shot_ids"))
    need(bool(planned) and all(nonempty(x) for x in planned)
         and len(set(str(x) for x in planned)) == len(planned), "unique planned shot IDs required")
    shots = seq(packet.get("shots"))
    need(bool(shots), "at least one shot proof required")
    shot_ids, dates = [], [] if dates is None else dates
    names = {who(obj(s).get("builder_id")) for s in shots} - {""}
    runs = {who(obj(s).get("builder_run_id")) for s in shots} - {""} | {who(packet.get("run_id"))} - {""}
    for i, value in enumerate(shots):
        shot = obj(value)
        sid = shot.get("shot_id")
        shot_ids.append(sid)
        need(sid in planned and nonempty(sid), f"shot {i}: unknown shot ID")
        for key in ("builder_id", "builder_run_id", "entry_peak_exit", "material_camera_plan"):
            need(nonempty(shot.get(key)), f"shot {i}: {key} required")
        artifact(shot.get("reference_notes"), f"shot {i}: reference notes")
        for key in ("entry_still", "peak_still", "exit_still"):
            artifact(shot.get(key), f"shot {i}: {key}")
        if stage in ("motion", "delivery"):
            artifact(shot.get("motion_proof"), f"shot {i}: motion proof")
            artifact(shot.get("cue_map"), f"shot {i}: actual timing map")
            artifact(shot.get("comparison"), f"shot {i}: comparison/matte evidence")
            own = ({who(shot.get("builder_id"))}, runs)
            dates.append(review(shot.get("independent_review"), f"shot {i}", obj(shot.get("motion_proof")).get("sha256"), own, sid))
    need(len(set(str(x) for x in shot_ids)) == len(shot_ids), "duplicate shot proof IDs")

    if stage == "delivery":
        need(set(str(x) for x in planned) == set(str(x) for x in shot_ids),
             "delivery requires evidence for every planned shot")
        for key in ("master", "editable_project_manifest"):
            artifact(packet.get(key), key)
        target = obj(packet.get("master")).get("sha256")
        song = record(packet.get("source_audio_check"), "source_audio_check")
        need(song.get("faults") == [] and nonempty(target) and song.get("master_sha256") == target,
             "source_audio_check must be a clean sound report (checks.py sound --report) for this master")
        last = review(packet.get("release_review"), "release review", target, (names, runs))
        dates.append(last)
        said = record(packet.get("artist_delivery_approval"), "artist_delivery_approval")
        need(packet.get("artist_delivery_status") == "approved" and said.get("verdict") == "approved" and nonempty(said.get("said")),
             "actual artist delivery approval required")
        need(said.get("scope") == "release", "artist approval is not for release")
        need(nonempty(target) and said.get("sha256") == target, "artist approved a different file than this master")
        day = when(said.get("date"))
        if need(day, "artist approval date with time zone required"):
            need(all(d is None or day >= d for d in dates), "a review is newer than the artist's yes; ask again")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.packet.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("packet must be a JSON object")
        errors = validate(data)
    except Exception as exc:  # anything unreadable is blocked, never passed
        errors = [f"{type(exc).__name__}: {exc}"]
    if errors:
        print("BLOCKED — structural checks failed:")
        for error in errors:
            print("-", error)
        return 1
    print(LIMIT)
    print("STRUCTURE PASS — verify actual visuals, rights, identity, timing and human approval separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
