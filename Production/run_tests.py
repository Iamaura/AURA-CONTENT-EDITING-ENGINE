#!/usr/bin/env python3
"""Run the engine's tests side by side and say plainly what ran, what did not, and why.

  run_tests.py                      everything this machine can run
  run_tests.py --public             only what needs no media drive, Blender or OpenCV (GitHub runs this)
  run_tests.py --mutate             break the code on purpose in a throwaway copy; every break must be noticed
  run_tests.py ... --report r.json  results by test and by case, with no private paths in them

Exit 0 means nothing failed. Skipped and not-run tests are listed as such and never counted as passed.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PUBLIC = ["test_creative_evaluation", "test_evolution", "test_comparison", "test_qualify", "test_benchmarks",
          "test_director_gate", "test_review", "test_guard", "test_lyrics", "test_av", "test_system", "test_workspace", "test_source", "test_resolve_lab",
          "test_registry", "test_publish", "test_timeline", "test_connect"]
LOCAL = {"test_craft": "needs OpenCV from the media drive", "test_effects": "needs OpenCV from the media drive", "test_joins": "needs OpenCV from the media drive",
         "test_typecheck": "needs OpenCV from the media drive"}
SPLIT = {"test_av": ["Sound", "Picture"], "test_guard": ["Push"]}  # classes slow enough to run one test at a time

# (file, exact text, broken text, the test that must notice, case)
BREAKS = [
    ("connect.py", 'if f not in used and f not in plan["not_for_briefs"]]', "if False]", "test_connect.Connected.test_unused_research_is_noticed", "RC-22"),
    ("connect.py", "for i in known[k] if i not in taken[k]]", "for i in known[k] if False]", "test_connect.Connected.test_unused_cards_are_noticed", "RC-22"),
    ("connect.py", "if len(hits) != 1:", "if not hits:", "test_connect.Connected.test_wrong_pointers_are_noticed", "RC-22"),
    ("connect.py", "    if name in FRESH:", "    if False:", "test_connect.Connected.test_critics_never_see_lessons", "RC-22"),
    ("connect.py", "if name in have and f", "if False and f", "test_connect.Connected.test_a_brief_that_skips_the_tool_is_noticed", "RC-22"),
    ("resolve_lab.py", 'not (host["edition"] == "Free" and classification == "studio_only")', "True", "test_resolve_lab.Evidence.test_studio_only_free_pass_refused", "D07"),
    ("creative_evaluation.py", 'families.setdefault(family, part) == part', 'True', "test_creative_evaluation.Studies.test_cmp02_family_leakage", "CMP-02"),
    ("creative_evaluation.py", 'digest(data["frozen_plan_sha256"]) == canonical(plan)', 'True', "test_creative_evaluation.Studies.test_cmp01_changed_hypothesis", "CMP-01"),
    ("creative_evaluation.py", 'abs(a[i] - b[j]) <= tolerance', 'True', "test_creative_evaluation.Studies.test_rv04_missed_and_false_controls", "RV-04"),
    ("evolution.py", "a == end and a <= b", "True and a <= b", "test_evolution.Controls.test_ty02_cover_both_pillars", "TY-02"),
    ("evolution.py", "if key in seen or lesson", "if False or lesson", "test_evolution.Memory.test_me01_scope_and_conflicts", "ME-01"),
    ("director_gate.py", "who(entry.get(\"reviewer_id\")) not in names", "True", "test_review.Review.test_rv01_the_same_person_written_differently_is_refused", "RV-01"),
    ("director_gate.py", "who(entry.get(\"run_id\")) not in runs", "True", "test_review.Review.test_rv01_a_new_name_in_the_same_run_is_refused", "RV-01"),
    ("director_gate.py", "proof.get(\"artifact_sha256\") == target", "True", "test_review.Review.test_rv02_a_changed_render_needs_a_new_review", "RV-02"),
    ("director_gate.py", "said.get(\"sha256\") == target", "True", "test_review.Review.test_rv02_an_exact_release_passes_and_each_broken_part_blocks", "RV-02"),
    ("learn.py", "last.get(\"scope\") == \"release\"", "True", "test_review.Delivery.test_rv03_a_master_needs_the_packet_and_the_yes_for_this_file", "RV-03"),
    ("deliver.py", "elif RELEASE.search(path.stem):", "elif False:", "test_review.Delivery.test_rv03_a_preview_goes_out_only_as_a_preview", "RV-03"),
    ("av.py", "zip((\"Left\", \"Right\"), x, y)", "zip((\"Left\",), x, y)", "test_av.Sound.test_av01_one_sided_faults_are_named", "AV-01"),
    ("av.py", "x = decode(master, LOW, 0, picture_end)", "x = decode(master, LOW, 0, 20 * LOW)", "test_av.Sound.test_av01_late_changes_are_heard", "AV-01"),
    ("av.py", "if stop(i):", "if False:", "test_av.Picture.test_av02_wrong_pictures_are_found", "AV-02"),
    ("av.py", "x[\"from\"] <= f[\"a\"] and f[\"b\"] <= x[\"to\"]", "True", "test_av.Picture.test_av02_planned_moments_are_named_one_by_one", "AV-02"),
    ("av.py", "return n > 0 and md5(", "return True or md5(", "test_av.Sound.test_av01_late_changes_are_heard", "AV-03"),
    ("av.py", "for z in (a, b))\n", "for z in (a,))\n", "test_av.Sound.test_av03_a_16_bit_copy_of_a_24_bit_song_is_not_exact", "AV-03"),
    ("av.py", "if x > BLOCK]", "if x > 999]", "test_av.Picture.test_av02_damage_the_decoder_hides", "AV-02"),
    ("av.py", "if \"D\" not in x[-1]]", "]", "test_lyrics.Time.test_ly02_a_trimmed_clip_counts_only_what_is_shown", "LY-02"),
    ("shellguard.py", "elif c == \"#\" and word is None:", "elif False:", "test_guard.Commands.test_ci02_kept_files_cannot_be_lost_by_another_road", "CI-02"),
    ("gitguard.py", "if kind != \"commit\":", "if False:", "test_guard.Push.test_ci02_tags_that_hold_a_file_or_folder", "CI-02"),
    ("deliver.py", "director_gate.when(yes) < d", "False", "test_review.Delivery.test_rv02_a_score_after_the_recorded_yes_needs_a_new_yes", "RV-02"),
    ("checks.py", "raise ValueError(\"unknown event\")", "return 0", "test_guard.Hook.test_ci02_unreadable_events_stop_the_work", "CI-02"),
    ("gitguard.py", "if kind:\n", "if False:\n", "test_guard.Push.test_ci02_disguised_media_is_seen", "CI-02"),
    ("gitguard.py", "    found, said = staged(root), []\n", "    found, said = set(), []\n", "test_guard.Push.test_ci02_staged_copy_counts_even_when_the_folder_looks_clean", "CI-02"),
    ("lyrics.py", "start=h and h[\"start\"]", "start=h[\"start\"] if h else 0.0", "test_lyrics.Align.test_ly01_a_missing_word_gets_no_time", "LY-01"),
    ("lyrics.py", "elif not str(w[\"checked_by\"] or \"\").strip():", "elif False:", "test_lyrics.Align.test_ly01_only_a_person_can_clear_a_word", "LY-01"),
    ("av.py", "i = bisect_right(times,", "i = round(float(t) * 30) if True else bisect_right(times,", "test_lyrics.Time.test_ly02_uneven_clips_use_their_own_times", "LY-02"),
    ("lyrics.py", "if len(ideas) < 3:", "if False:", "test_lyrics.Brief.test_ly03_a_brief_that_does_not", "LY-03"),
    ('registry.py', 'hashes and workspace.sha256(path) != f["sha256"]', 'False', 'test_registry.Resolve.test_pe001a_changed_byte_blocks_everything_above_it', 'PE-001-A'),
    ('registry.py', 'if len(found) > 1:\n            return None', 'if False:\n            return None', 'test_registry.Resolve.test_pe001a_two_records_for_one_version_are_never_chosen_between', 'PE-001-A'),
    ('registry.py', 'if path.resolve() != root.resolve().joinpath(*relative.split("/")):', 'if False:', 'test_registry.Resolve.test_pe001a_names_that_lead_outside', 'PE-001-A'),
    ('registry.py', 'if pin and pin != node["manifest"]:', 'if False:', 'test_registry.Resolve.test_pe001a_a_pinned_input_that_changed', 'PE-001-A'),
    ('registry.py', 'problems.append(problem("cycle"', 'notes.append(problem("cycle"', 'test_registry.Resolve.test_pe001a_circles_are_found_and_end', 'PE-001-A'),
    ('registry.py', 'node["rights"] not in ("cleared", "not_applicable")', 'False', 'test_registry.Resolve.test_pe001a_unclear_rights_block', 'PE-001-A'),
    ('workspace.py', '.get("id") != config["id"]', '.get("id") is None', 'test_registry.Resolve.test_pe001a_offline_and_wrong_drive_stop', 'PE-001-A'),
    ('publish.py', 'work.mkdir()  # only', 'work.mkdir(exist_ok=True)  # only', 'test_publish.Publish.test_pe002a_only_one_writer_gets_a_version', 'PE-002-A'),
    ('publish.py', 'need(not missing,', 'need(True,', 'test_publish.Publish.test_pe002a_broken_sequences_stop', 'PE-002-A'),
    ('publish.py', 'who(r["reviewer_id"]) != who(c["producer"]["agent_id"])', 'True', 'test_publish.Publish.test_pe002a_absent_or_invalid_reviews_publish_nothing', 'PE-002-A'),
    ('publish.py', 'need(members(work, c["frames"]) == c["files"],', 'need(True,', 'test_publish.Publish.test_pe002a_absent_or_invalid_reviews_publish_nothing', 'PE-002-A'),
    ('publish.py', 'if r["manifest_sha256"] and have and have != r["manifest_sha256"]:', 'if False:', 'test_publish.Publish.test_pe002a_a_wrong_fingerprint_in_the_request', 'PE-002-A'),
    ('publish.py', 'need(not final.exists(), f"{version} is already published.', 'need(True, f"{version} is already published.', 'test_publish.Publish.test_pe002a_published_versions_are_never_written_again', 'PE-002-A'),
    ('timeline.py', 'return best, Fraction(0) if float(best) == x else', 'return Fraction(x), Fraction(0) if float(best) == x else', 'test_timeline.Exact.test_pe003a_rates_are_exact', 'PE-003-A'),
    ('timeline.py', 'if seen[0] != seen[1] or any(lost(', 'if any(lost(', 'test_timeline.Exact.test_pe003a_transitions_are_read_not_skipped', 'PE-003-A'),
    ('timeline.py', 'self.note("blocked", where, f"effect {what}")', 'pass', 'test_timeline.Exact.test_pe003a_nothing_is_flattened_quietly', 'PE-003-A'),
    ('timeline.py', 'if heard(a) != heard(b):', 'if False:', 'test_timeline.Exact.test_pe003a_song_trim_at_sound_rate', 'PE-003-A'),
    ('registry.py', 'elif len(below) == 1 and below[0]["manifest"] != was:', 'elif False:', 'test_publish.Publish.test_pe002a_a_quiet_change_far_below_is_seen_everywhere', 'PE-002-A'),
    ('registry.py', 'if d.get("receipt_sha256") != seal(d):', 'if False:', 'test_publish.Publish.test_pe002a_any_edit_to_a_receipt_or_folder_shows', 'PE-002-A'),
    ('registry.py', 'for h in strays(node["root"], [f["path"] for f in node["files"]])]', 'for h in []]', 'test_publish.Publish.test_pe002a_any_edit_to_a_receipt_or_folder_shows', 'PE-002-A'),
    ('registry.py', 'len({str(r["path"]).casefold() for r in rows}) != len(rows)', 'False', 'test_registry.Resolve.test_pe001a_a_file_listed_twice_and_a_take_kept_elsewhere', 'PE-001-A'),
    ('publish.py', 'if before.get(k) != now_held.get(k)]', 'if False]', 'test_publish.Publish.test_pe002a_a_quiet_change_far_below_is_seen_everywhere', 'PE-002-A'),
    ('publish.py', '(choice["manifest_sha256"], choice["receipt_sha256"]) != (node["manifest"], node["seal"])', 'False', 'test_publish.Publish.test_pe002a_the_choice_is_held_to_its_exact_files', 'PE-002-A'),
    ('publish.py', '            if path.exists():\n                raise', '            if False:\n                raise', 'test_publish.Publish.test_pe002a_two_writers_one_record', 'PE-002-A'),
    ('timeline.py', 'if taken > row["frames"]:', 'if False:', 'test_timeline.Exact.test_pe003a_impossible_transitions', 'PE-003-A'),
    ('timeline.py', 'if x.get("markers") != y.get("markers"):', 'if False:', 'test_timeline.Exact.test_pe003a_markers_and_notes_everywhere', 'PE-003-A'),
    ('timeline.py', 'elif silence(b) / b.rate', 'elif 0 * silence(b) / b.rate', 'test_timeline.Exact.test_pe003a_the_song_alarm_rings_only_for_the_song', 'PE-003-A'),
    ('timeline.py', 'if resting(e):\n                self.note("mapped"', 'if False:\n                self.note("mapped"', 'test_timeline.Exact.test_pe003b_an_effect_resolve_left_switched_off', 'PE-003-B'),
    ('timeline.py', 'if any(e not in y.get("resting", [])', 'if False and any(e not in y.get("resting", [])', 'test_timeline.Exact.test_pe003b_an_effect_resolve_left_switched_off', 'PE-003-B'),
    ('timeline.py', 'return unquote(u.path) if u.scheme == "file"', 'return url if u.scheme == "file"', 'test_timeline.Exact.test_pe003b_one_file_written_two_ways', 'PE-003-B'),
    ('timeline.py', 'if have and not held:', 'if have:', 'test_timeline.Exact.test_pe003b_a_still_can_be_held', 'PE-003-B'),
    ('timeline.py', 'd = [f"renamed to', 'd = [] and [f"renamed to', 'test_timeline.Exact.test_pe003b_a_renamed_clip_is_not_a_lost_clip', 'PE-003-B'),
]


def parts(module):
    """The pieces of one test file that can run on their own."""
    text = (HERE / f"{module}.py").read_text(encoding="utf-8")
    if module not in SPLIT:
        return [module]
    out = []
    for name, body in re.findall(r"^class (\w+)\([^)]*\):\n(.*?)(?=^class |^if __name__|\Z)", text, re.S | re.M):
        tests = re.findall(r"    def (test_\w+)", body)
        if tests:
            out += [f"{module}.{name}.{t}" for t in tests] if name in SPLIT[module] else [f"{module}.{name}"]
    return out


def run(part, folder=HERE, limit=400):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        r = subprocess.run([sys.executable, "-m", "unittest", "-v", part], cwd=folder, capture_output=True, text=True, env=env, timeout=limit)
    except subprocess.TimeoutExpired:
        return dict(part=part, exit=124, tests=[], log="took too long")
    tests = [dict(test=f"{part.split('.')[0]}.{where.split('.')[-1] if where.split('.')[-1] != name else where.split('.')[-2]}.{name}", result={"ok": "pass"}.get(res, "skipped" if res.startswith("skipped") else "fail"),
                  note=res[8:].strip("'\" ") if res.startswith("skipped") else "")
             for name, where, res in re.findall(r"^(test_\w+) \(([\w.]+)\)(?:\n.*?)?? \.\.\. (ok|FAIL|ERROR|skipped .*)$", r.stderr, re.M)]
    whole = re.search(r"^Ran (\d+) test", r.stderr, re.M)
    for cls, why in re.findall(r"^setUpClass \((.+?)\) \.\.\. skipped (.*)$", r.stderr, re.M):
        tests.append(dict(test=cls, result="skipped", note=why.strip("'\" "), whole=True))
    code = r.returncode
    if code == 5 and tests and all(t["result"] == "skipped" for t in tests):
        code = 0  # newer Pythons use 5 for "all skipped"; the skips are still listed
    if whole and int(whole[1]) not in (sum(not t.get("whole") for t in tests), sum(t["result"] != "skipped" for t in tests)):  # Pythons differ on counting skips
        code = code or 4  # a test ran whose result was not read
    if not whole or (not tests and code == 0):
        return dict(part=part, exit=r.returncode or 3, tests=tests, log="nothing ran: " + r.stderr[-1500:])  # an empty run is never a pass
    return dict(part=part, exit=code, tests=tests, log=f"{whole[0]}, read {len(tests)}\n" + r.stderr[-6000:] if code else "")


def side_by_side(jobs, work):
    # Two at a time on a small machine: each may start FFmpeg, which has its own threads
    with ThreadPoolExecutor(min(4, max(2, (os.cpu_count() or 2) // 2))) as pool:
        return list(pool.map(work, jobs))


def version(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True).stdout.split("\n")[0][:60] or None
    except OSError:
        return None


def mutate():
    """A broken copy must fail the named test, and the same test must pass before the break."""
    def one(b):
        file, old, new, test, case = b
        with tempfile.TemporaryDirectory() as t:
            copy = Path(t) / "repo"
            keep = shutil.ignore_patterns("references", "__pycache__", "*.jpg")
            shutil.copytree(HERE, copy / "Production", ignore=keep)
            for d in (".claude", ".githooks"):
                shutil.copytree(HERE.parent / d, copy / d)
            before = run(test, copy / "Production")
            p = copy / "Production" / file
            s = p.read_text(encoding="utf-8")
            if s.count(old) != 1:
                return dict(case=case, file=file, test=test, result="fail", note=f"the text to break is there {s.count(old)} times")
            p.write_text(s.replace(old, new), encoding="utf-8")
            after = run(test, copy / "Production")
        if any(x["result"] == "skipped" for x in before["tests"]):
            return dict(case=case, file=file, test=test, result="skipped", note=before["tests"][0]["note"])
        real = any(x["result"] == "fail" for x in after["tests"])
        ok = before["exit"] == 0 and after["exit"] != 0 and real
        return dict(case=case, file=file, test=test, result="pass" if ok else "fail", note="break noticed" if ok else "fails before the break" if before["exit"] else "break NOT noticed")
    return side_by_side(BREAKS, one)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--public", action="store_true")
    p.add_argument("--mutate", action="store_true")
    p.add_argument("--report")
    a = p.parse_args()
    start = datetime.now(timezone.utc)
    missing, runs = [], []
    if a.mutate:
        tests = mutate()
        for x in tests:
            print(f"{x['result']:8}{x['case']}  {x['file']}: {x['note']}")
    else:
        names = PUBLIC + ([] if a.public else sorted(LOCAL))
        unlisted = sorted({f.stem for f in HERE.glob("test_*.py")} - set(PUBLIC) - set(LOCAL))
        if unlisted:
            print("FAIL  these test files are in no list, so they would never run: " + ", ".join(unlisted))
        missing = [f"{k}: {v}" for k, v in sorted(LOCAL.items())] if a.public else []
        runs = side_by_side([q for n in names for q in parts(n)], run)
        tests = [t for r in runs for t in r["tests"]] + [dict(test=u, result="fail", note="in no list") for u in unlisted]
        for r in runs:
            if r["exit"]:
                print(f"FAIL  {r['part']}\n{r['log']}")
    count = {k: sum(t["result"] == k for t in tests) for k in ("pass", "fail", "skipped")}
    bad = count["fail"] or any(r["exit"] for r in runs) or not count["pass"]
    cases = {}
    for t in tests:
        m = re.search(r"test_(rv|av|ci|ly|me|ty|wm|sk|or|cmp|e2e)(\d\d)_", t["test"])
        if m:
            cases.setdefault(f"{m[1].upper()}-{m[2]}", []).append(t["result"])
        m = re.search(r"test_pe(\d{3})(a|b)_", t["test"])  # Division 05 numbers its cases PE-001-A
        if m:
            cases.setdefault(f"PE-{m[1]}-{m[2].upper()}", []).append(t["result"])
    print(f"{count['pass']} passed, {count['fail']} failed, {count['skipped']} skipped")
    for why in sorted({t["note"] for t in tests if t["result"] == "skipped"}):
        print(f"NOT TESTED HERE  {sum(t.get('note') == why for t in tests)} x {why}")
    for m in missing:
        print("NOT TESTED HERE  " + m)
    for c, r in sorted(cases.items()):
        print(f"  {c}: {r.count('pass')} passed, {r.count('fail')} failed, {r.count('skipped')} skipped")
    if a.report:
        git = ["git", "-C", str(HERE.parent)]
        clean = not subprocess.run([*git, "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
        Path(a.report).write_text(json.dumps(dict(
            run_id=start.strftime("%Y%m%dT%H%M%SZ"), commit=version(*git, "rev-parse", "HEAD"), files_match_commit=clean, kind="mutation" if a.mutate else "public" if a.public else "full",
            seconds=round((datetime.now(timezone.utc) - start).total_seconds()), exit_status=int(bool(bad)),
            environment=dict(system=platform.platform(), python=platform.python_version(), ffmpeg=version("ffmpeg", "-version"), git=version("git", "--version")),
            counts=count, not_run=missing, tests=tests), indent=1) + "\n", encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
