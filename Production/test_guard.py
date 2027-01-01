"""CI: a check that cannot run stops the work, and private files are stopped in every disguise listed here. Uses throwaway Git repos only."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import gitguard  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 40
CLEAN = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


class Hook(unittest.TestCase):
    def send(self, event, env=None):
        text = event if isinstance(event, str) else json.dumps(event)
        return subprocess.run([sys.executable, str(HERE / "checks.py"), "hook"], input=text, capture_output=True, text=True, env=env).returncode

    def test_ci02_unreadable_events_stop_the_work(self):
        for e in ("", "{", "[]", "null", "{}", {"hook_event_name": "Other"}, {"hook_event_name": "PreToolUse", "tool_input": "x"},
                  {"hook_event_name": "PreToolUse", "tool_input": {"command": ["rm"]}}, {"hook_event_name": "PreToolUse"},
                  {"hook_event_name": "PreToolUse", "tool_input": {"cmd": "rm x"}}):
            self.assertEqual(self.send(e), 2, e)

    def test_ci02_a_missing_program_stops_a_push(self):
        e = {"hook_event_name": "PreToolUse", "cwd": str(HERE), "tool_input": {"command": "git push"}}
        self.assertEqual(self.send(e, {"PATH": "/nowhere"}), 2)

    def test_ci02_missing_python_stops_the_command(self):
        line = json.loads((HERE.parent / ".claude/settings.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        r = subprocess.run(["/bin/sh", "-c", line], input="{}", capture_output=True, text=True, env={"PATH": "/nowhere", "CLAUDE_PROJECT_DIR": "/nowhere"})
        self.assertEqual(r.returncode, 2)

    def test_ci02_the_editor_guard_is_switched_on(self):
        rules = json.loads((HERE.parent / ".claude/settings.json").read_text())["hooks"]["PreToolUse"]
        for tool in ("Bash", "Edit", "Write"):
            self.assertTrue(any(tool in x["matcher"].split("|") and x["hooks"][0]["command"].endswith("|| exit 2") for x in rules), tool)

    def test_ci02_ordinary_work_still_passes(self):
        for c in ("ls -la", "echo hi > /tmp/aura-note.txt", "git status"):
            self.assertEqual(self.send({"hook_event_name": "PreToolUse", "cwd": "/tmp", "tool_input": {"command": c}}), 0, c)


class Commands(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p = Path(t.name).resolve() / "show"
        for d in ("07_Delivery", "06_Review", "05_Edit"):
            (self.p / d).mkdir(parents=True)
        (self.p / "07_Delivery/a.mov").write_text("kept")
        (self.p / "05_Edit/b.mov").write_text("work")
        (self.p / "05_Edit/a.mov").write_text("new")
        (self.p / "07_Delivery/1.png").write_text("kept")
        (self.p / "07_Delivery/.DS_Store").write_text("x")
        (self.p / "link").symlink_to(self.p / "07_Delivery")

    def test_ci02_kept_files_cannot_be_lost_by_another_road(self):
        p = self.p
        for c in (f"rm {p}/07_Delivery/a.mov", f"cd {p}/07_Delivery && rm a.mov", f"rm {p}/05_Edit/../07_Delivery/a.mov", f"rm -rf {p}/07_Delivery", f"rm -rf {p}",
                  f"rm -rf {p.parent}", f"D={p}\nrm -r ${{D}}/07_Delivery", f"sudo rm {p}/07_Delivery/a.mov", f"mv {p}/07_Delivery/a.mov /tmp/x.mov",
                  f"find {p}/07_Delivery -name '*.mov' -delete", f"cp {p}/05_Edit/b.mov {p}/07_Delivery/a.mov", f"echo x > {p}/07_Delivery/a.mov",
                  f"ffmpeg -y -i in.mov {p}/07_Delivery/a.mov", f"cat <<'E' | sh\nrm {p}/07_Delivery/a.mov\nE", f"bash <<E\nrm {p}/07_Delivery/a.mov\nE",
                  f"rm \\\n {p}/07_Delivery/a.mov", f"ffmpeg -y -i x.mov \\\n {p}/07_Delivery/a.mov", f"ffmpeg -y -i x.mov {p}/07_Delivery/a.mov 2>&1 | tail -3",
                  f"cp {p}/05_Edit/b.mov {p}/07_Delivery/a.mov 2>/dev/null", f"rm -rf {p}/*", f"rm {p}/07_*/a.mov", f"rm -rf {p.parent.parent}/{p.parent.name}",
                  f"cp {p}/05_Edit/b.mov {p}/05_Edit/a.mov {p}/07_Delivery/", f"cp -R {p}/05_Edit/ {p}/07_Delivery/", f"rm {p}/07_delivery/a.mov", f"rm {p}/link/a.mov",
                  f'for f in {p}/07_Delivery/*; do rm "$f"; done', f"if true; then rm {p}/07_Delivery/a.mov; fi", f"(rm {p}/07_Delivery/a.mov)", f"bash -c 'rm {p}/07_Delivery/a.mov'",
                  f"echo x>{p}/07_Delivery/a.mov", f"echo x >| {p}/07_Delivery/a.mov", f"echo x >> {p}/07_Delivery/a.mov", f"env A=1 rm {p}/07_Delivery/a.mov", f"sudo -n rm {p}/07_Delivery/a.mov",
                  f"timeout 5 rm {p}/07_Delivery/a.mov", f"eval 'rm {p}/07_Delivery/a.mov'", f"ls {p}/07_Delivery/a.mov | xargs rm", f"rsync -a {p}/05_Edit/ {p}/07_Delivery/",
                  f"rsync -a --delete {p}/05_Edit/ {p}/07_Delivery", f"echo x | tee {p}/07_Delivery/a.mov", f"dd if=x of={p}/07_Delivery/a.mov", f"ln -sf /tmp/x {p}/07_Delivery/a.mov",
                  f"sed -i '' s/a/b/ {p}/07_Delivery/a.mov", f"ditto {p}/05_Edit {p}/07_Delivery", f"export D={p}/07_Delivery; rm $D/a.mov", f"pushd {p}/07_Delivery; rm a.mov",
                  f"find {p}/05_Edit {p}/07_Delivery -delete", f"find {p} -name '*.mov' -exec unlink {{}} +", f"echo $(rm {p}/07_Delivery/a.mov)", f'echo "$(rm {p}/07_Delivery/a.mov)"',
                  f"# don't keep it\nrm {p}/07_Delivery/a.mov\n# it's gone", f"echo $((1<<3))\nrm {p}/07_Delivery/a.mov", f"cat <<< hi\nrm {p}/07_Delivery/a.mov",
                  f"rm $(echo {p}/07_Delivery/a.mov)", f"rm -f `ls {p}/07_Delivery/*`", f"cd {p}; rm -rf $(pwd)", f'cd {p}; rm -rf "$PWD"', f'cd {p} && rm -rf "$PWD"/07*',
                  f'ls {p}/07_Delivery/* | while read f; do rm "$f"; done', f"ls {p}/07_Delivery/* | sort | xargs rm", f"cd {p}/07_Delivery; ls | xargs rm",
                  f"find {p}/07_Delivery -type f ! -name .DS_Store -delete", f"find {p} -not -name '.DS_Store' -delete", f"find {p} -type f -exec sh -c 'rm \"$1\"' _ {{}} \\;",
                  f"bash -o pipefail -c 'rm {p}/07_Delivery/a.mov'", f"bash -euo pipefail -c 'rm {p}/07_Delivery/a.mov'", f"ln -sfn /dev/null {p}/07_Delivery/a.mov", f"rm -rf {p}/link/",
                  f'set -- {p}/07_Delivery/*; rm "$@"', f'A=({p}/07_Delivery/*); rm "${{A[@]}}"', f"curl -s -o {p}/07_Delivery/a.mov file:///x", f"sort -o {p}/07_Delivery/a.mov /x",
                  f"ffmpeg -y -i x {p}/07_Delivery/%d.png", f"cat > /tmp/n <<'END-X'\nhi\nEND-X\nrm {p}/07_Delivery/a.mov", f"f(){{ rm {p}/07_Delivery/a.mov; }}; f",
                  f'cd "$(dirname {p}/07_Delivery/a.mov)" && rm a.mov', f"D=$(dirname {p}/07_Delivery/a.mov); cd $D; rm -f *.mov",
                  f"for d in 05_Edit 07_Delivery; do (cd {p}/$d && rm -f *.mov); done", "cat list.txt | xargs rm", f"find {p} -type d -name 07_Delivery -exec rm -rf {{}} +",
                  f"find {p} -type d -name '07_*' -exec rm -rf {{}} +", f"find {p} -name '*.mov' | xargs rm", f"tar -xf x.tar -C {p}/07_Delivery", f"unzip -o x.zip -d {p}/07_Delivery",
                  f"((n = 1 << 3))\nrm {p}/07_Delivery/a.mov", f"cd {p}/07_Delivery; echo $(rm a.mov)", f"for f in {p}/05_Edit/a.mov {p}/07_Delivery/a.mov; do rm $f; done",
                  f"for f in $(ls {p}); do rm -rf {p}/$f; done", f"cat > /tmp/r.sh <<'E'\nrm {p}/07_Delivery/a.mov\nE\nbash /tmp/r.sh",
                  f"rm {p}/{{05_Edit,07_Delivery}}/a.mov", f"git -C {p} clean -fdx", f"rm '{p}/07_Delivery/a.mov", f"cat > /tmp/n <<'E'\ntext\nE\nrm {p}/07_Delivery/a.mov"):
            self.assertTrue(checks.guard(c, "/tmp"), c)
        self.assertTrue(checks.guard("rm 07_Delivery/a.mov", str(p)))

    def test_ci02_work_files_can_be_changed(self):
        p = self.p
        for c in (f"rm {p}/05_Edit/b.mov", f"cp {p}/07_Delivery/a.mov {p}/05_Edit/c.mov", f"cp {p}/05_Edit/b.mov {p}/07_Delivery/b_v002.mov", f"ls {p}/07_Delivery",
                  f"mv {p}/05_Edit/b.mov {p}/07_Delivery/", f"ffmpeg -n -i x.mov {p}/07_Delivery/n.mov",
                  f"find {p} -name '*.tmp' -delete", f"(cd {p}/07_Delivery; ls); rm -f a.mov.tmp", f"cd {p}/07_Delivery; cd -; rm a.mov", "T=$(mktemp -d); touch $T/a; rm -rf $T",
                  f"cat > {p}/05_Edit/n.md <<'END-X'\nrm {p}/07_Delivery/a.mov\nEND-X", f"echo 'rm {p}/07_Delivery/a.mov' # don't", "for i in 1 2; do rm -f /tmp/x$i; done",
                  f"ln -s {p}/07_Delivery/a.mov {p}/05_Edit/l.mov", f"rsync -an --delete {p}/05_Edit/ {p}/07_Delivery/",
                  f"for f in {p}/07_Delivery/*; do ffmpeg -y -i \"$f\" {p}/05_Edit/$(basename $f).png; done", f"cat > {p}/05_Edit/run.sh <<'E'\nrm -rf \"$1\"\nE\nchmod +x {p}/05_Edit/run.sh",
                  f"for i in $(seq 1 3); do rm -f {p}/05_Edit/zz_$i.png; done", f"O={p}/05_Edit/o_$(date +%s).mov; rm -f \"$O\"", f"rm -rf \"${{NOT_SET_HERE:-{p}/05_Edit}}\"",
                  "T=`mktemp`; rm -f $T", f"unzip -o {p}/07_Delivery/a.mov -d {p}/05_Edit", f"ls -O {p}/07_Delivery/a.mov", f"find {p} -name '*.tmp' | xargs rm -f",
                  f"tar -cf {p}/05_Edit/x.tar -C {p}/07_Delivery .", f"for d in 05_Edit; do (cd {p}/$d && rm -f *.mov); done",
                  f"rm -rf {p}/05_Edit/*", f"find {p} -name .DS_Store -delete", f"git commit -m 'note; rm {p}/07_Delivery/a.mov is blocked'", f"grep 'a|rm {p}/07_Delivery/a.mov' notes.md",
                  f"cp -n {p}/05_Edit/a.mov {p}/07_Delivery/a.mov", f"rsync -a {p}/07_Delivery/ {p}/05_Edit/", f"ffmpeg -y -i {p}/07_Delivery/a.mov {p}/05_Edit/o.mov 2>&1 | tail", f"rm {p}/link2",
                  f"python3 x.py --in {p}/07_Delivery/a.mov > {p}/05_Edit/log.txt 2>&1",
                  f"cat > /tmp/notes.md <<'E'\nrm {p}/07_Delivery/a.mov\nE"):  # words being saved are not a command being run
            self.assertEqual(checks.guard(c, "/tmp"), [], c)


class Words(unittest.TestCase):
    def test_ci02_only_a_real_push_counts_as_one(self):
        here = str(HERE)
        for c in ("git push", "git -C . push origin main", "true && git push --tags", "bash -c 'git push'", "git -c a.b=c push"):
            self.assertTrue(checks.pushes(c, here), c)
        for c in ("git stash push", "git log --grep push", "git commit -m 'then git push it'", "echo git push later > /dev/null; ls"):
            self.assertEqual([p for p in checks.pushes(c, here) if p[1][0] != "echo"], [], c)

    def test_ci02_the_check_cannot_be_skipped(self):
        for c in ("git push --no-verify", "git push --no-verif origin side", "git -c core.hooksPath=/dev/null push", "git config core.hooksPath /dev/null && git push",
                  "git config --unset core.hooksPath; git push", "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git push",
                  'echo "$(git push --no-verify origin side)"', "git send-pack ../x side", "git config core.hooksPath ''"):
            found = [b for _, w in checks.pushes(c, str(HERE)) for b in checks.sending(w, c)]
            self.assertTrue(any("privacy check" in b for b in found), (c, found))
        self.assertEqual(checks.pushes(f"git --git-dir='{HERE.parent}/.git' push", "/tmp")[0][0], HERE.parent)
        said = "git commit -F - <<'E'\nrefuse core.hooksPath changes\nE\ngit push --force-with-lease"
        self.assertFalse(checks.unhooks(said))
        self.assertFalse(checks.unhooks("git config core.hooksPath .githooks && git push"))
        self.assertTrue(checks.unhooks("bash -c 'git -c core.hooksPath=/x push'"))
        for c in ("git config core.hooksPath", "git config core.hooksPath .githooks", "git config user.name"):
            self.assertEqual([b for _, w in checks.pushes(c, str(HERE)) for b in checks.sending(w, c)], [], c)

    def test_ci02_a_kept_file_cannot_be_written_over_by_the_editor(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "07_Delivery/plan.json"
            p.parent.mkdir()
            p.write_text("{}")
            for f, want in ((p, 2), (p.with_name("new.json"), 0)):
                e = {"hook_event_name": "PreToolUse", "tool_input": {"file_path": str(f), "content": "x"}}
                r = subprocess.run([sys.executable, str(HERE / "checks.py"), "hook"], input=json.dumps(e), capture_output=True, text=True)
                self.assertEqual(r.returncode, want)


class Push(unittest.TestCase):
    """A made-up remote and a made-up copy."""
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r, self.far = Path(t.name) / "work", Path(t.name) / "far.git"
        subprocess.run(["git", "init", "-q", "--bare", str(self.far)], check=True, env=CLEAN)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.r)], check=True, env=CLEAN)
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.git("config", "commit.gpgsign", "false")
        self.git("remote", "add", "origin", str(self.far))
        self.put("readme.md", b"hello")
        self.commit()
        self.git("push", "-q", "origin", "main")

    def git(self, *a):
        return subprocess.run(["git", "-C", str(self.r), *a], check=True, capture_output=True, text=True, env=CLEAN).stdout.strip()

    def put(self, name, data):
        p = self.r / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        return p

    def commit(self):
        self.git("add", "-A", "-f")
        self.git("commit", "-q", "-m", "x")

    def says(self, text):
        self.assertIn(text, " | ".join(gitguard.about_to_go(self.r)))

    def test_ci02_plain_work_passes(self):
        self.put("tool.py", "print('caf\u00e9')".encode())
        self.commit()
        self.assertEqual(gitguard.about_to_go(self.r), [])

    def test_ci02_disguised_media_is_seen(self):
        for name, data, text in (("notes.txt", PNG, "really a PNG"), ("clip.dat", b"\0\0\0\x20ftypqt  " + b"\0" * 30, "really a video"), ("a.md", b"PK\x03\x04zip", "zip archive"),
                                 ("song.MOV", b"x", "is media"), ("x.png.txt", b"text", "is media"), ("odd.bin", b"ab\0cd", "binary"), ("Private/plan.md", b"x", "is private"),
                                 ("a/PRIVATE/plan.md", b"x", "is private"), (".env.local", b"x", "is private"), ("key.txt", b"gh" + b"p_" + b"a" * 36, "password or key"),
                                 ("big.csv", b"1,2\n" * 600000, "very large"), ("words.srt", b"1", "is media"), ("clip.mov ", b"x", "is media"), ("Private /p.md", b"x", "is private"), ("02_Media/n.md", b"x", "is private"),
                                 ("x.cr2", b"x", "is media"), ("t.dat", b"\xff\xfb\x90d" + b"a" * 50, "really an MP3"), ("p.svg", b"<svg>data:image/png;base64," + b"A" * 300, "hidden in its text"),
                                 ("b.txt", (b"Q" * 76 + b"\n") * 300, "hidden in its text"), ("c.py", b"password = " + b"'hunter2hunter2'", "password or key"), ("d.cfg", b"db_password=" + b"hunter2hunter2\n", "password or key")):
            self.put(name, data)
            self.git("add", "-f", name)
            self.says(text)  # staged
            self.git("rm", "-q", "-f", name)
            self.assertEqual(gitguard.about_to_go(self.r), [], name)

    def test_ci02_deleted_later_still_leaves_in_the_history(self):
        self.put("take.txt", PNG)
        self.commit()
        (self.r / "take.txt").unlink()
        self.commit()
        self.says("take.txt is really a PNG")

    def test_ci02_staged_copy_counts_even_when_the_folder_looks_clean(self):
        p = self.put("note.md", PNG)
        self.git("add", "note.md")
        p.write_text("harmless")
        self.says("note.md is really")

    def test_ci02_renamed_private_file_is_seen(self):
        self.put("shot.md", PNG)
        self.commit()
        self.git("mv", "shot.md", "readme2.md")
        self.commit()
        self.says("readme2.md is really")

    def test_ci02_links_that_point_outside(self):
        os.symlink("/etc/hosts", self.r / "link.md")
        self.git("add", "link.md")
        self.says("points outside")

    def gallery(self, **change):
        rec = {"path": "A/p.png", "title": "T", "creator": "C", "license": "CC0", "source": "https://example.com/p", "sha256": hashlib.sha256(PNG).hexdigest(), **change}
        self.put("X/production/visual-references/manifest.json", json.dumps({"records": [rec]}).encode())
        self.put("X/production/visual-references/A/p.png", PNG)
        self.commit()

    def test_ci02_a_credited_reference_picture_passes(self):
        self.gallery()
        self.assertEqual(gitguard.about_to_go(self.r), [])

    def test_ci02_an_uncredited_or_changed_one_does_not(self):
        for change in ({"license": ""}, {"license": "all rights reserved, private"}, {"creator": None}, {"source": "somewhere"}, {"sha256": "0" * 64}, {"path": "A/other.png"}):
            self.gallery(**change)
            self.says("no matching entry")
            self.git("reset", "-q", "--hard", "origin/main")

    def test_ci02_a_licensed_video_is_still_not_a_picture(self):
        film = b"\0\0\0\x20ftypqt  " + b"\0" * 30
        rec = {"path": "A/p.mov", "title": "T", "creator": "C", "license": "CC0", "source": "https://example.com/p", "sha256": hashlib.sha256(film).hexdigest()}
        self.put("X/production/visual-references/manifest.json", json.dumps({"records": [rec]}).encode())
        self.put("X/production/visual-references/A/p.mov", film)
        self.commit()
        self.says("is media")

    def line(self, name, obj, remote="origin"):
        return " | ".join(gitguard.push(self.r, [f"{name} {obj} {name} {'0' * 40}"], remote))

    def test_ci02_tags_that_hold_a_file_or_folder(self):
        self.put("x.txt", PNG)
        blob = self.git("hash-object", "-w", "x.txt")
        self.assertIn("loose blob", self.line("refs/tags/a", blob))
        self.git("tag", "-a", "-m", "x", "b", blob)
        self.assertIn("loose blob", self.line("refs/tags/b", self.git("rev-parse", "b")))
        self.assertIn("loose tree", self.line("refs/tags/c", self.git("rev-parse", "HEAD^{tree}")))
        self.git("tag", "-a", "-m", "fine", "d")
        self.assertEqual(self.line("refs/tags/d", self.git("rev-parse", "d")), "")

    def test_ci02_a_copy_on_another_remote_does_not_make_it_public(self):
        other = str(self.far) + "2"
        subprocess.run(["git", "init", "-q", "--bare", other], check=True, env=CLEAN)
        self.git("remote", "add", "backup", other)
        self.put("take.txt", PNG)
        self.commit()
        self.git("push", "-q", "backup", "main")
        self.git("fetch", "-q", "backup")
        self.assertIn("take.txt", self.line("refs/heads/new", self.git("rev-parse", "HEAD")))
        self.assertIn("take.txt", self.line("refs/heads/new", self.git("rev-parse", "HEAD"), "/nowhere/other.git"))

    def test_ci02_an_old_memory_of_the_remote_is_not_trusted(self):
        self.put("take.txt", PNG)
        self.commit()
        self.git("push", "-q", "origin", "main")  # nothing stops this one here; it stands for private history
        fresh = str(self.far) + "3"
        subprocess.run(["git", "init", "-q", "--bare", fresh], check=True, env=CLEAN)
        self.git("remote", "set-url", "origin", fresh)
        self.assertIn("take.txt", self.line("refs/heads/main", self.git("rev-parse", "HEAD")))

    def test_ci02_swapped_objects_ignored_files_and_messages(self):
        self.put("take.txt", PNG)
        blob = self.git("hash-object", "-w", "take.txt")
        self.put("clean.txt", b"clean")
        self.git("replace", blob, self.git("hash-object", "-w", "clean.txt"))
        self.git("add", "take.txt")
        self.says("take.txt is really")
        self.git("rm", "-q", "--cached", "-f", "take.txt")
        self.put(".gitignore", b"frames/\n")
        self.put("frames/list.md", b"x")
        self.git("add", "-f", ".gitignore", "frames/list.md")
        self.says(".gitignore keeps local")
        self.git("rm", "-q", "--cached", "-f", "frames/list.md")
        self.git("commit", "-q", "--allow-empty", "-m", "token gh" + "p_" + "a" * 36)
        self.says("commit message")

    def test_ci02_git_itself_stops_the_push(self):
        """The real pre-push file, with the real checker, on a real push to a made-up remote."""
        for f in ("checks.py", "av.py", "gitguard.py", "shellguard.py"):
            self.put("Production/" + f, (HERE / f).read_bytes())
        hook = self.put("hooks/pre-push", (HERE.parent / ".githooks/pre-push").read_bytes())
        hook.chmod(0o755)
        self.commit()
        self.git("config", "core.hooksPath", str(self.r / "hooks"))
        self.git("push", "-q", "origin", "main")
        self.put("secret.txt", PNG)
        self.commit()
        head = lambda: subprocess.run(["git", "-C", str(self.far), "rev-parse", "main"], capture_output=True, text=True).stdout
        before = head()
        for args in (("push", "origin", "main"), ("push", "origin", "HEAD:refs/heads/side"), ("push", "--force", "origin", "main")):
            r = subprocess.run(["git", "-C", str(self.r), *args], capture_output=True, text=True, env=CLEAN)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("secret.txt", r.stderr)
        self.assertEqual(head(), before)
        (self.r / "Production/checks.py").write_text("broken(")
        r = subprocess.run(["git", "-C", str(self.r), "push", "origin", "main:other"], capture_output=True, text=True, env=CLEAN)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Push stopped", r.stderr)


class Public(unittest.TestCase):
    def test_ci02_everything_already_public_is_allowed(self):
        if subprocess.run(["git", "-C", str(HERE.parent), "rev-parse", "HEAD"], capture_output=True).returncode:
            self.skipTest("not a Git checkout")
        found = set()
        for x in gitguard.git(HERE.parent, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
            if x:
                head, p = x.split(b"\t", 1)
                mode, _, blob = head.decode().split()
                found.add((p.decode(), mode, blob))
        self.assertEqual(gitguard.scan(HERE.parent, found), [])

    def test_ci02_paths_cannot_climb_out(self):
        import workspace
        for bad in ("../x", "Private/../x", "/etc/passwd", "Private//x", "Private/./x", "Private\\x", "C:/x", "Library/x", "", None, "Private/projects/x"):
            with self.assertRaises(ValueError):
                workspace.safe_local(bad)


if __name__ == "__main__":
    unittest.main()
