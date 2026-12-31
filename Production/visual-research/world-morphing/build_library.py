#!/usr/bin/env python3
"""Build the World Morphing library from sequences.json, systems.json and captured stills.

Stills are internal research references and stay on the media drive, never in Git.
  build_library.py --captures DIR   file new captures (DIR holds map.csv and PNGs), then build
  build_library.py                  rebuild boards and documents from the filed stills
  build_library.py --check          verify the library; writes nothing
"""
import argparse, csv, hashlib, html, json, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOGICAL = "Private/Projects/world-morphing-research/01_Preproduction/References/IAMAURA-Visual-Research/World-Morphing"
STATES = {"1": "origin", "2": "transformation", "3": "destination"}
DOCS = {"04-Fusion-Implementation": "FUSION_GUIDE.md", "05-Original-IAMAURA-Concepts": "CONCEPTS.md",
        "06-Production-Requirements": "PRODUCTION.md", "07-Development-Backlog": "BACKLOG.md"}


def load():
    data = json.loads((HERE / "sequences.json").read_text())
    return data, json.loads((HERE / "systems.json").read_text())


def library():
    out = subprocess.run([sys.executable, str(ROOT / "Production/workspace.py"), "where", LOGICAL],
                         capture_output=True, text=True)
    if out.returncode:
        sys.exit(out.stderr or "Media drive is not available")
    return Path(out.stdout.strip())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clock(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def ingest(captures, lib, data):
    ids = {q["id"] for q in data["sequences"]}
    frames = []
    for row in csv.DictReader(open(captures / "map.csv")):
        seq, n = row["tag"].rsplit("_", 1)
        video = data["videos"][seq[:2]]
        if seq not in ids or row["video_id"] != video["youtube_id"]:
            sys.exit(f"Capture does not match the plan: {row}")
        t = float(row["time"])
        rel = f"01-Source-References/{video['folder']}/{seq}_{n}-{STATES[n]}_{t:07.2f}s.png"
        dest = lib / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(captures / row["file"], dest)
        if digest(dest) != digest(captures / row["file"]):
            sys.exit(f"Copy failed: {dest}")
        frames.append({"reference_id": f"{seq}_{n}", "sequence": seq, "state": STATES[n], "timestamp_s": t,
                       "timestamp": clock(t), "video": video["title"], "director": video["director"],
                       "source_url": f"https://www.youtube.com/watch?v={video['youtube_id']}&t={int(t)}s",
                       "category": next(q["category"] for q in data["sequences"] if q["id"] == seq),
                       "source_size": row["source_size"], "file": rel, "sha256": digest(dest)})
    frames.sort(key=lambda f: f["reference_id"])
    (HERE / "manifest.json").write_text(json.dumps({"use": "Internal research reference only. Not cleared for publication.",
                                                   "frames": frames}, indent=1, ensure_ascii=False) + "\n")


def by_sequence():
    out = {}
    for f in json.loads((HERE / "manifest.json").read_text())["frames"]:
        out.setdefault(f["sequence"], []).append(f)
    return out


def board(path, title, seqs, frames, lib):
    from PIL import Image, ImageDraw, ImageFont
    big, small = (ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", s) for s in (40, 20))
    w, h, gap, left = 600, 338, 12, 330
    im = Image.new("RGB", (left + 3 * (w + gap) + 20, 150 + len(seqs) * (h + 28)), "#111")
    d = ImageDraw.Draw(im)
    d.text((24, 24), title, font=big, fill="#fff")
    d.text((24, 80), "Origin  >  Transformation  >  Destination.  Internal research reference only.", font=small, fill="#aaa")
    for r, q in enumerate(seqs):
        y = 130 + r * (h + 28)
        words, line, yy = q["name"].split(), "", y + 40
        d.text((24, y + 6), q["id"], font=small, fill="#e8b04a")
        for word in words + [None]:
            if word is None or d.textlength(f"{line} {word}", font=small) > left - 44:
                d.text((24, yy), line, font=small, fill="#fff"); yy += 26; line = word or ""
            else:
                line = f"{line} {word}".strip()
        for t in (q["category"], frames[q["id"]][0]["video"]):
            d.text((24, yy + 8), t[:32], font=small, fill="#aaa"); yy += 26
        for c, f in enumerate(frames[q["id"]]):
            still = Image.open(lib / f["file"]).convert("RGB")
            still.thumbnail((w, h))
            x = left + c * (w + gap)
            im.paste(still, (x + (w - still.width) // 2, y + (h - still.height) // 2))
            d.rectangle((x, y, x + 88, y + 26), fill="#111")
            d.text((x + 6, y + 3), f["timestamp"], font=small, fill="#fff")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=88)


def breakdown(key, data, systems, frames):
    v = data["videos"][key]
    url = f"https://www.youtube.com/watch?v={v['youtube_id']}"
    out = [f"# {v['title']} ({v['year']})", "",
           f"Director: {v['director']}. Source: [official video]({url}).", "",
           f"**Production facts.** {v['production_facts']} [Source]({v['facts_source']}). {v['facts_status']}.", "",
           "**How to read this.** The change, camera, light, layers and subject lines describe what is visible in the "
           "sampled frames. The method line is our reading unless it names a source. The last lines are our own plan.", ""]
    for q in (q for q in data["sequences"] if q["id"].startswith(key)):
        s, fr = systems[q["system"]], frames[q["id"]]
        stamps = ", ".join(f"[{f['timestamp']}]({f['source_url']})" for f in fr)
        out += [f"## {q['id']}: {q['name']}", "",
                f"- **Time:** {fr[0]['timestamp']} to {fr[-1]['timestamp']}. Frames: {stamps}",
                f"- **Stills:** " + ", ".join(f"`{Path(f['file']).name}`" for f in fr),
                f"- **Technique:** {q['category']} ({q['section']})",
                f"- **Strength:** {q['strength']}", f"- **Change:** {q['change']}", f"- **Camera:** {q['camera']}", f"- **Light:** {q['light']}",
                f"- **Foreground and background:** {q['layers']}", f"- **Subject:** {q['subject']}",
                f"- **Likely method:** {q['method']}", f"- **Confidence in method:** {q['method_confidence']}",
                f"- **What we would need:** {s['need']}",
                f"- **Our system:** [{s['name']}](FUSION_GUIDE.md#{s['name'].lower().replace(' ', '-')}), with Resolve, Fusion and Blender steps",
                f"- **IAMAURA version:** {q['adaptation']}", f"- **Words in our version:** {s['words']}", f"- **Complexity:** {q['complexity']}", ""]
    return "\n".join(out)


def generated(systems, data):
    """Fill the generated part of the guide and backlog from systems.json."""
    names = {q["id"]: q["name"] for q in data["sequences"]}
    parts = []
    for k, s in systems.items():
        used = [f"{i} {n}" for i, n in names.items() if next(q for q in data["sequences"] if q["id"] == i)["system"] == k]
        parts += [f"## {s['name']}", "", f"{s['idea']} Family: {s['engine']}.", "", f"- **Resolve Edit page:** {s['resolve']}",
                  f"- **Words:** {s['words']}", f"- **Fusion:** {s['fusion']}", f"- **Blender or other route:** {s['alt']}", f"- **Plan before the shoot:** {s['need']}",
                  f"- **On footage we have:** {s['on_existing']}", f"- **Seen in:** {'; '.join(used)}", ""]
    rows = []
    for k, s in systems.items():
        rows.append((s["value"] * 2 - s["effort"] + {"yes": 2, "partly": 1, "no": 0}[s["existing"]],
                     sum(q["system"] == k for q in data["sequences"]), s))
    rows.sort(key=lambda r: (-r[0], -r[1]))
    table = ["| Rank | System | Family | Score | Value | Effort | Current footage | Seen in |", "|---|---|---|---|---|---|---|---|"]
    table += [f"| {i} | [{s['name']}](FUSION_GUIDE.md#{s['name'].lower().replace(' ', '-')}) | {s['engine']} | {n} | {s['value']} | {s['effort']} | {s['existing'].capitalize()} | {c} |"
              for i, (n, c, s) in enumerate(rows, 1)]
    for name, marker, body, end in (("FUSION_GUIDE.md", "<!-- systems: written by build_library.py from systems.json -->", "\n".join(parts), None),
                                    ("BACKLOG.md", "<!-- table: written by build_library.py -->", "\n".join(table) + "\n", "## Order of work")):
        text = (HERE / name).read_text()
        head, tail = text.split(marker)
        tail = end + tail.split(end, 1)[1] if end else ""
        (HERE / name).write_text(f"{head}{marker}\n\n{body}\n{tail}".rstrip() + "\n")


def page(data, systems, frames):
    cards = []
    for q in data["sequences"]:
        f, v = frames[q["id"]], data["videos"][q["id"][:2]]
        imgs = "".join(f'<figure><img loading="lazy" src="../{html.escape(x["file"])}" alt="{x["state"]}">'
                       f'<figcaption><a href="{html.escape(x["source_url"])}">{x["timestamp"]}</a> {x["state"]}</figcaption></figure>' for x in f)
        rows = "".join(f"<p><b>{a}:</b> {html.escape(b)}</p>" for a, b in
                       (("Strength", q["strength"]), ("Change", q["change"]), ("Camera", q["camera"]), ("Likely method", q["method"]), ("IAMAURA version", q["adaptation"]), ("Words in our version", systems[q["system"]]["words"])))
        cards.append(f'<article data-v="{q["id"][:2]}" data-s="{html.escape(q["section"])}" data-y="{q["system"]}"><h2>{q["id"]} {html.escape(q["name"])}</h2>'
                     f'<small>{html.escape(v["title"])} | {html.escape(q["category"])} | {systems[q["system"]]["name"]} | method confidence: {q["method_confidence"]}</small><div class="row">{imgs}</div>{rows}</article>')
    def select(k, label, items):
        return f'<label>{label} <select data-k="{k}"><option value="">All</option>' + "".join(
            f'<option value="{html.escape(a)}">{html.escape(b)}</option>' for a, b in items) + "</select></label>"
    sections = sorted({q["section"] for q in data["sequences"]})
    controls = (select("v", "Video", [(k, v["title"]) for k, v in data["videos"].items()]) + select("s", "Section", [(s, s) for s in sections])
                + select("y", "System", [(k, s["name"]) for k, s in systems.items()]))
    return ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>World Morphing library</title><style>'
            'body{background:#111;color:#eee;font:16px/1.5 Helvetica,Arial,sans-serif;margin:24px;max-width:1500px}a{color:#e8b04a}small{color:#aaa}'
            'nav{position:sticky;top:0;background:#111;padding:12px 0;display:flex;gap:20px;flex-wrap:wrap}article{border-top:1px solid #444;padding:20px 0}'
            '.row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}figure{margin:12px 0}img{width:100%}p{margin:4px 0;max-width:80ch}h2{margin:0;font-size:22px}'
            '@media(max-width:700px){.row{grid-template-columns:1fr}}</style><h1>World Morphing library</h1><p>Internal research reference only. Do not publish these stills.</p>'
            f'<nav>{controls}<span id="n"></span></nav>{"".join(cards)}<script>const s=[...document.querySelectorAll("select")],a=[...document.querySelectorAll("article")];'
            'function f(){let n=0;for(const e of a){const ok=s.every(x=>!x.value||e.dataset[x.dataset.k]===x.value);e.hidden=!ok;n+=ok}document.getElementById("n").textContent=n+" sequences"}'
            's.forEach(x=>x.onchange=f);f()</script></html>')


def build(lib, data, systems):
    frames = by_sequence()
    generated(systems, data)
    boards = lib / "02-Inspiration-Boards"
    seqs = {q["id"]: q for q in data["sequences"]}
    board(boards / "Master-Board.jpg", "World Morphing: 12 strongest transformations", [seqs[i] for i in data["master_board"]], frames, lib)
    for k, v in data["videos"].items():
        board(boards / f"{v['folder']}.jpg", v["title"], [q for q in data["sequences"] if q["id"].startswith(k)], frames, lib)
        text = breakdown(k, data, systems, frames)
        (HERE / f"BREAKDOWN_{v['folder']}.md").write_text(text)
        out = lib / "03-Technical-Breakdowns"; out.mkdir(parents=True, exist_ok=True)
        (out / f"{v['folder']}.md").write_text(text.replace("](FUSION_GUIDE.md", "](../04-Fusion-Implementation/FUSION_GUIDE.md"))
    (boards / "Library.html").write_text(page(data, systems, frames))
    for folder, name in DOCS.items():
        (lib / folder).mkdir(parents=True, exist_ok=True)
        text = (HERE / name).read_text().replace("](FUSION_GUIDE.md", "](../04-Fusion-Implementation/FUSION_GUIDE.md")
        text = text.replace("[Director's Room](../../DIRECTOR_ROOM.md)", "Director's Room (in the repository)")
        text = text.replace("[Words and worlds move as one](../../EDITOR_PLAYBOOK.md#words-and-worlds-move-as-one)", "Words and worlds move as one (editor playbook, in the repository)")
        (lib / folder / name).write_text(text)
    for name in ("manifest.json", "sequences.json", "systems.json"):
        shutil.copyfile(HERE / name, lib / name)


def check(lib, data, systems):
    errors, frames = [], by_sequence()
    for q in data["sequences"]:
        f = frames.get(q["id"], [])
        if [x["state"] for x in f] != list(STATES.values()): errors.append(f"{q['id']}: needs three states")
        if [x["timestamp_s"] for x in f] != sorted(x["timestamp_s"] for x in f): errors.append(f"{q['id']}: times out of order")
        if q["system"] not in systems: errors.append(f"{q['id']}: unknown system")
        elif not systems[q["system"]].get("words"): errors.append(f"{q['system']}: no word move")
    for f in (x for v in frames.values() for x in v):
        p = lib / f["file"]
        if not p.is_file() or digest(p) != f["sha256"]: errors.append(f"{f['reference_id']}: missing or changed still")
    if set(frames) - {q["id"] for q in data["sequences"]}: errors.append("manifest has unknown sequences")
    hashes = [f["sha256"] for v in frames.values() for f in v]
    if len(set(hashes)) != len(hashes): errors.append("duplicate stills")
    if len(data["master_board"]) != 12: errors.append("master board needs 12")
    wanted = ["02-Inspiration-Boards/Master-Board.jpg", "02-Inspiration-Boards/Library.html"] + [f"{a}/{b}" for a, b in DOCS.items()]
    wanted += [f"02-Inspiration-Boards/{v['folder']}.jpg" for v in data["videos"].values()]
    wanted += [f"03-Technical-Breakdowns/{v['folder']}.md" for v in data["videos"].values()]
    errors += [f"missing {w}" for w in wanted if not (lib / w).is_file()]
    print(f"{len(hashes)} stills, {len(frames)} sequences, {len(errors)} problems")
    print("\n".join(errors))
    return not errors


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--captures", type=Path)
    a.add_argument("--check", action="store_true")
    a = a.parse_args()
    lib, (data, systems) = library(), load()
    if not a.check:
        if a.captures: ingest(a.captures, lib, data)
        build(lib, data, systems)
    sys.exit(0 if check(lib, data, systems) else 1)
