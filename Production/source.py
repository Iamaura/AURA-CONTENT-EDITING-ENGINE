#!/usr/bin/env python3
"""Find and download production assets, and record where each one came from.

  source.py find "wet asphalt" [--type material] [--from ambientcg]
  source.py get ambientcg:Foil002 --for off-trends:sh-030 --effect glass-skin
  source.py effect glass-skin [--get]     what an effect needs, and what is missing
  source.py list | verify

Looks in our own library first. Files go to Private/Library/Assets on the media drive.
Only free sources with clear terms: CC0, public-domain or Open Font License.
Never runs or installs what it downloads. No account, key or payment.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
from urllib.parse import quote, urlencode, urlparse
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace  # noqa: E402

UA = "asset-scout/1.0"
EFFECTS = Path(__file__).resolve().parent / "effects" / "effects.json"
FONTS = workspace.PRIVATE / "Upstream" / "google-fonts"
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
CATEGORY = {"model": "3D-Models", "material": "Materials", "overlay": "Textures", "hdri": "HDRI",
            "image": "Illustration", "video": "Motion-Elements", "font": "Fonts", "transition": "Motion-Elements", "look": "Looks"}
RES = ("1k", "2k", "4k", "8k")
MAX_ZIP_RATIO = 200


class HttpsOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlparse(newurl).scheme != "https":
            raise ValueError(f"Refusing a redirect away from https: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


# The python.org build ships without certificates, so use the system's when they are there.
SYSTEM_CERTS = Path("/etc/ssl/cert.pem")
TLS = ssl.create_default_context(cafile=SYSTEM_CERTS if SYSTEM_CERTS.is_file() else None)
OPENER = build_opener(HttpsOnly, HTTPSHandler(context=TLS))


def open_url(url, timeout=30):
    if urlparse(url).scheme != "https":
        raise ValueError(f"Refusing a non-https address: {url}")
    return OPENER.open(Request(quote(url, safe=":/?&=%#+,;@!$'()*[]~"), headers={"User-Agent": UA}), timeout=timeout)


def api(url, **params):
    with open_url(url + ("?" + urlencode(params) if params else "")) as r:
        return json.load(r)


def words(text):
    return [w for w in re.split(r"[^a-z0-9]+", text.lower()) if w]


def score(query, name, rest=""):
    """Every query word must appear. Names count more than tags."""
    n, r = name.lower(), rest.lower()
    total = 0
    for w in words(query):
        stem = re.sub(r"(?<=ch)es$|(?<=sh)es$|(?<=ss)es$|(?<=x)es$|(?<=[a-rt-z])s$", "", w) if len(w) > 3 else w
        if stem in n:
            total += 3
        elif stem in r:
            total += 1
        else:
            return 0
    return total


def hit(ref, kind, title, licence, note="", rank=0, clearance="clear"):
    return dict(ref=ref, type=kind, title=title, license=licence, note=note, rank=rank, clearance=clearance)


# --- providers: find(query, limit) -> hits; get(id, res) -> package description -------------

def polyhaven_find(q, limit):
    kinds = {0: "hdri", 1: "material", 2: "model"}
    out = []
    for ident, a in api("https://api.polyhaven.com/assets").items():
        s = score(q, f"{ident} {a['name']}", " ".join(a.get("tags", []) + a.get("categories", [])))
        if s and a.get("type") in kinds:
            out.append(hit(f"polyhaven:{ident}", kinds[a["type"]], a["name"], "CC0", ", ".join(a["authors"]), s))
    return sorted(out, key=lambda h: -h["rank"])[:limit]


def polyhaven_get(ident, res):
    info = api(f"https://api.polyhaven.com/info/{ident}")
    files = api(f"https://api.polyhaven.com/files/{ident}")

    def pick(table):
        return table.get(res) or table[max(table, key=lambda k: int(k[:-1]))]
    if info["type"] == 0:
        kind, chosen = "hdri", [(None, pick(files["hdri"])["exr"])]
    elif info["type"] == 1:
        kind = "material"
        maps = [m for m in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement", "Metal") if m in files]
        chosen = [(None, pick(files[m])["jpg"]) for m in maps]
    else:
        kind, g = "model", pick(files["gltf"])["gltf"]
        chosen = [(None, g)] + list(g.get("include", {}).items())
    return dict(kind=kind, title=info["name"], creator=", ".join(info["authors"]), license="CC0-1.0",
                license_url="https://polyhaven.com/license", source=f"https://polyhaven.com/a/{ident}",
                version=f"{info['files_hash'][:12]}-{res}", preview=info.get("thumbnail_url"), color="see map name",
                files=[dict(url=f["url"], path=p or f["url"].rsplit("/", 1)[1], md5=f.get("md5"), size=f.get("size"))
                       for p, f in chosen])


def ambientcg_find(q, limit):
    names = {"material": "material", "decal": "overlay", "atlas": "overlay", "hdri": "hdri", "3d-model": "model"}
    d = api("https://ambientcg.com/api/v3/assets", q=q, limit=limit, include="type,title")
    return [hit(f"ambientcg:{a['id']}", names[a["type"]], a["title"], "CC0", a["type"], 2)
            for a in d["assets"] if a.get("type") in names]


def ambientcg_get(ident, res):
    d = api("https://ambientcg.com/api/v3/assets", id=ident, include="type,title,downloads")
    a = next((x for x in d["assets"] if x["id"] == ident), None)
    if not a:
        raise ValueError(f"ambientCG has no asset named {ident}")
    zips = [x for x in a["downloads"] if x["extension"] == "zip"]
    want = res.upper()
    best = next((x for suffix in ("-JPG", "-PNG", "") for x in zips if x["attributes"] == want + suffix), None) \
        or min(zips, key=lambda x: x["size"])
    kind = {"decal": "overlay", "atlas": "overlay", "hdri": "hdri", "3d-model": "model"}.get(a["type"], "material")
    return dict(kind=kind, title=a["title"], creator="ambientCG", license="CC0-1.0",
                license_url="https://docs.ambientcg.com/license/", source=f"https://ambientcg.com/a/{ident}",
                version=best["attributes"].lower(), unzip=True,
                color="Color maps are sRGB; every other map is data. NormalGL for Blender",
                files=[dict(url=best["url"], path=f"{ident}.zip", size=best["size"])])


def openverse_find(q, limit):
    d = api("https://api.openverse.org/v1/images/", q=q, license="cc0,pdm", page_size=min(limit, 20))
    return [hit(f"openverse:{a['id']}", "image", a["title"] or "untitled", a["license"].upper(),
                f"{a['width']}x{a['height']} {a['source']}", 1, "check") for a in d["results"] if not a.get("mature")]


def openverse_get(ident, res):
    a = api(f"https://api.openverse.org/v1/images/{ident}/")
    if a["license"] not in ("cc0", "pdm"):
        raise ValueError(f"Licence is {a['license']}, not CC0 or public domain")
    ext = (a.get("filetype") or PurePosixPath(urlparse(a["url"]).path).suffix.lstrip(".") or "jpg").lower()
    return dict(kind="image", title=a["title"] or ident, creator=a.get("creator") or "unknown",
                license="CC0-1.0" if a["license"] == "cc0" else "Public Domain Mark", license_url=a["license_url"],
                source=a["foreign_landing_url"], version="original", preview=a.get("thumbnail"), clearance="check",
                files=[dict(url=a["url"], path=f"{ident}.{ext}")])


def cleveland_find(q, limit):
    d = api("https://openaccess-api.clevelandart.org/api/artworks/", q=q, cc0=1, has_image=1, limit=limit)
    return [hit(f"cleveland:{a['id']}", "image", a["title"], "CC0",
                f"{a.get('technique') or ''} {a.get('creation_date') or ''}".strip(), 1)
            for a in d["data"] if a["share_license_status"] == "CC0"]


def cleveland_get(ident, res):
    a = api(f"https://openaccess-api.clevelandart.org/api/artworks/{ident}")["data"]
    if a["share_license_status"] != "CC0":
        raise ValueError("The museum does not mark this work CC0")
    image = a["images"].get("full" if res == "8k" else "print") or a["images"]["web"]
    return dict(kind="image", title=a["title"], creator=a["tombstone"], license="CC0-1.0", license_url=CC0,
                source=a["url"], version="full" if res == "8k" else "print", preview=a["images"]["web"]["url"],
                files=[dict(url=image["url"], path=image["filename"])])  # their listed sizes are out of date


SI = "https://3d-api.si.edu/api/v1.0/content/file/search"


def smithsonian_find(q, limit):
    seen = {}
    for r in api(SI, q=q, file_type="glb", rows=100)["rows"]:
        seen.setdefault(r["content"]["model_url"].split(":", 1)[1], re.sub("<[^>]+>", "", r["title"]))
    return [hit(f"smithsonian:{i}", "model", t, "rights checked on download", "museum 3D scan", 1, "check")
            for i, t in list(seen.items())[:limit]]


def smithsonian_get(ident, res):
    """Only objects whose official museum record says CC0. The 3D viewer's own file never says."""
    doc = api(f"https://3d-api.si.edu/content/document/3d_package:{ident}/document.json")
    record = next((m["collection"]["edanRecordId"] for m in doc.get("metas", []) if m.get("collection", {}).get("edanRecordId")), None)
    if not record:
        raise ValueError("No official museum record, so the rights cannot be checked")
    # DEMO_KEY is the public key from their documentation. It allows a few dozen checks an hour.
    c = api(f"https://api.si.edu/openaccess/api/v1.0/content/{record}", api_key="DEMO_KEY")["response"]
    info = c["content"]["descriptiveNonRepeating"]
    media = [m.get("usage", {}).get("access") for m in info.get("online_media", {}).get("media", []) if "3d" in str(m.get("type"))]
    if info.get("metadata_usage", {}).get("access") != "CC0" or not media or set(media) != {"CC0"}:
        raise ValueError("The museum does not mark this 3D scan CC0")
    files = {r["content"]["quality"]: r["content"]["uri"] for r in api(SI, model_url=f"3d_package:{ident}", file_type="glb", rows=50)["rows"]}
    for quality in ("Medium", "High", "Low") if res in ("1k", "2k") else ("High", "Medium", "Low"):
        if quality in files:
            url = files[quality]
            return dict(kind="model", title=re.sub("<[^>]+>", "", c["title"]), creator="Smithsonian Institution", license="CC0-1.0",
                        license_url=CC0, source=info.get("record_link") or info.get("guid") or f"https://3d.si.edu/object/3d/{ident}",
                        version=quality.lower(), files=[dict(url=url, path=url.rsplit("/", 1)[1])])
    raise ValueError("No ready-to-use model file for this object")


def archive_find(q, limit):
    d = api("https://archive.org/advancedsearch.php", q=f"({q}) AND collection:prelinger AND "
            "mediatype:movies AND licenseurl:*publicdomain*", **{"fl[]": "identifier,title,year"}, rows=limit, output="json")
    return [hit(f"archive:{a['identifier']}", "video", a["title"], "Public domain (Prelinger)",
                str(a.get("year", "")), 1, "check") for a in d["response"]["docs"]]


def archive_get(ident, res):
    d = api(f"https://archive.org/metadata/{ident}")
    m = d["metadata"]
    if "publicdomain" not in str(m.get("licenseurl")) or "prelinger" not in str(m.get("collection")):
        raise ValueError("Only public-domain films from the Prelinger collection are accepted")
    films = [f for f in d["files"] if f["name"].lower().endswith((".mp4", ".mpeg", ".mpg"))]
    best = max(films, key=lambda f: int(f["size"])) if res in ("4k", "8k") else \
        min(films, key=lambda f: (not f["name"].endswith(".mp4"), int(f["size"])))
    return dict(kind="video", title=m["title"], creator=str(m.get("creator", "unknown")), license="Public Domain Mark",
                license_url=m["licenseurl"], source=f"https://archive.org/details/{ident}", clearance="check",
                version=PurePosixPath(best["name"]).suffix.lstrip("."), preview=f"https://archive.org/services/img/{ident}",
                files=[dict(url=f"https://archive.org/download/{ident}/{best['name']}",
                            path=PurePosixPath(best["name"]).name, md5=best.get("md5"), size=int(best["size"]))])


def fonts_git(*args):
    if not FONTS.is_dir():
        raise ValueError("Font catalog missing. Run: fetch_upstream.py --fetch google-fonts")
    r = subprocess.run(["git", "-C", str(FONTS), *args], capture_output=True, text=True)
    if r.returncode:
        raise ValueError(f"Not in the font catalog: {args[-1].rsplit('/', 1)[-1]}")
    return r.stdout


def fonts_find(q, limit):
    key = "".join(words(q))
    names = [n for n in fonts_git("ls-tree", "--name-only", "HEAD:ofl").split() if key in n]
    return [hit(f"fonts:{n}", "font", n, "OFL", "", 3 if n == key else 1)
            for n in sorted(names, key=lambda n: (n != key, len(n)))[:limit]]


def fonts_get(ident, res):
    commit = fonts_git("rev-parse", "HEAD").strip()
    names = fonts_git("ls-tree", "--name-only", f"HEAD:ofl/{ident}").splitlines()
    keep = [n for n in names if n.endswith(".ttf") or n == "OFL.txt"]
    if "OFL.txt" not in keep:
        raise ValueError("No Open Font License file in this family")
    raw = f"https://raw.githubusercontent.com/google/fonts/{commit}/ofl/{ident}/"
    return dict(kind="font", title=ident, creator="see OFL.txt", license="OFL-1.1",
                license_url="https://openfontlicense.org", source=f"https://github.com/google/fonts/tree/{commit}/ofl/{ident}",
                version=commit[:12], files=[dict(url=raw + n, path=n) for n in keep])


PROVIDERS = {"polyhaven": (polyhaven_find, polyhaven_get), "ambientcg": (ambientcg_find, ambientcg_get),
             "cleveland": (cleveland_find, cleveland_get), "openverse": (openverse_find, openverse_get),
             "smithsonian": (smithsonian_find, smithsonian_get), "archive": (archive_find, archive_get), "fonts": (fonts_find, fonts_get)}


# --- library ------------------------------------------------------------------------------

def library():
    """Every asset we hold, in one shape: the original BlenderAssets set plus Library/Assets."""
    base = workspace.safe_local("Private/Library")
    out = []
    legacy = base / "BlenderAssets"
    known = set()
    names = {"models": "model", "textures": "material", "hdris": "hdri"}
    if (legacy / "registry.json").is_file():
        for a in json.loads((legacy / "registry.json").read_text(encoding="utf-8")):
            known.add(a["id"])
            out.append(dict(ref=f"polyhaven:{a['id']}", type=names[a["type"]], title=f"{a['name']} ({a['group']})",
                            path=legacy / a["type"] / a["id"], root=legacy, files=a["files"], key="path"))
    for p in legacy.glob("*/*/source.json"):
        if p.parent.name not in known and not p.name.startswith("._"):
            a = json.loads(p.read_text(encoding="utf-8"))
            out.append(dict(ref=f"polyhaven:{a['id']}", type=names[p.parent.parent.name], title=a["id"],
                            path=p.parent, root=legacy, files=a["files"], key="path"))
    for p in (base / "Assets").glob("*/*/*/asset.json"):
        a = json.loads(p.read_text(encoding="utf-8"))
        out.append(dict(ref=a["ref"], type=a["type"], title=a["title"], path=p.parent, root=p.parent,
                        files=a["files"], key="relative_path"))
    return out


def safe_name(name):
    p = PurePosixPath(name)
    if p.is_absolute() or not p.parts or any(x in ("..", "") or "\\" in x or ":" in x for x in p.parts):
        raise ValueError(f"Unsafe file name from the source: {name!r}")
    return p


def download(f, dest, limit):
    md5, total = hashlib.md5(), 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open_url(f["url"], 60) as r, dest.open("xb") as out:
        while chunk := r.read(1 << 20):
            total += len(chunk)
            if total > limit:
                raise ValueError(f"{dest.name} is over the size limit. Raise --max-mb if you want it")
            md5.update(chunk)
            out.write(chunk)
    if f.get("md5") and md5.hexdigest() != f["md5"]:
        raise ValueError(f"{dest.name} does not match the publisher's checksum")
    if f.get("size") and total != f["size"]:
        raise ValueError(f"{dest.name}: got {total} bytes, expected {f['size']}")


def unpack(archive, dest, limit):
    with zipfile.ZipFile(archive) as z:
        members = [m for m in z.infolist() if not m.is_dir()]
        size = sum(m.file_size for m in members)
        if size > limit * 4 or size > archive.stat().st_size * MAX_ZIP_RATIO:
            raise ValueError("Archive unpacks to an unreasonable size")
        for m in members:
            target = dest.joinpath(*safe_name(m.filename).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(m) as src, target.open("xb") as out:
                shutil.copyfileobj(src, out)


def use(folder, project, effect):
    """Note which shot and effect an asset serves, beside the asset."""
    if not (project or effect):
        return
    log = folder / "usage.json"
    rows = json.loads(log.read_text(encoding="utf-8")) if log.is_file() else []
    row = {"for": project, "effect": effect}
    if row not in [{k: r.get(k) for k in row} for r in rows]:
        rows.append({**row, "date": datetime.now(timezone.utc).date().isoformat()})
        log.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


def get(ref, res="2k", project=None, effect=None, max_mb=600):
    provider, _, ident = ref.partition(":")
    if provider not in PROVIDERS or not re.fullmatch(r"[A-Za-z0-9_.-]+", ident):
        raise ValueError(f"Use provider:id with one of {', '.join(PROVIDERS)}. Got {ref!r}")
    have = next((a for a in library() if a["ref"] == ref), None)
    if have:
        use(have["path"], project, effect)
        return "already have", have["path"]
    pkg = PROVIDERS[provider][1](ident, res)
    slug = f"ast-{provider}-{re.sub(r'[^a-z0-9]+', '-', ident.lower()).strip('-')}"
    version = re.sub(r"[^a-z0-9.]+", "-", pkg["version"].lower())
    parent = workspace.safe_local(f"Private/Library/Assets/{CATEGORY[pkg['kind']]}/{slug}")
    final = parent / version
    if final.exists():
        raise ValueError(f"{final} exists without a valid record. Look at it before trying again")
    limit = max_mb * 1_000_000
    if sum(f.get("size") or 0 for f in pkg["files"]) > limit:
        raise ValueError(f"{ref} is over {max_mb} MB. Choose a smaller --res or raise --max-mb")
    parent.mkdir(parents=True, exist_ok=True)
    # Build beside the destination and rename, so a failed download never looks complete.
    temp = Path(tempfile.mkdtemp(prefix=".partial-", dir=parent))
    try:
        for f in pkg["files"]:
            dest = temp.joinpath("original", *safe_name(f["path"]).parts)
            download(f, dest, limit)
            if pkg.get("unzip"):
                unpack(dest, temp / "original", limit)
                dest.unlink()
        if pkg.get("preview"):
            try:
                download({"url": pkg["preview"]}, temp / "preview" / "preview.img", 20_000_000)
            except (OSError, ValueError) as e:
                print(f"  no preview: {e}", file=sys.stderr)
        files = [dict(relative_path=p.relative_to(temp).as_posix(), sha256=workspace.sha256(p), bytes=p.stat().st_size)
                 for p in sorted((temp / "original").rglob("*")) if p.is_file() and not p.name.startswith("._")]
        record = dict(schema_version=1, ref=ref, asset_id=slug, type=pkg["kind"], title=pkg["title"],
                      category=CATEGORY[pkg["kind"]], source_url=pkg["source"], creator=pkg["creator"],
                      source_version=pkg["version"], acquired_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      license=pkg["license"], license_url=pkg["license_url"],
                      production_clearance=pkg.get("clearance", "clear"),
                      branding_likeness_review="pending", color=pkg.get("color"),
                      downloads=[f["url"] for f in pkg["files"]], files=files)
        (temp / "asset.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        temp.rename(final)
    except BaseException:
        shutil.rmtree(temp, ignore_errors=True)
        raise
    use(final, project, effect)
    return "downloaded", final


# --- commands -----------------------------------------------------------------------------

def effects():
    return {e["id"]: e for e in json.loads(EFFECTS.read_text(encoding="utf-8"))["effects"]}


def cmd_find(a):
    ours = {x["ref"]: x for x in library()}
    mine = {r for r, x in ours.items() if score(a.query, f"{r} {x['title']}", x["type"])}
    names = a.source or list(PROVIDERS)
    problems = []

    def run(n):
        try:
            return PROVIDERS[n][0](a.query, a.limit)
        except Exception as e:  # one library being down must not hide the others
            problems.append(f"{n}: {e}")
            return []
    with ThreadPoolExecutor(len(names)) as pool:
        found = [h for hits in pool.map(run, names) for h in hits]
    mine |= {h["ref"] for h in found} & set(ours)  # also ours when only the publisher's tags match
    for r in sorted(mine):
        if a.type in (None, ours[r]["type"]):
            print(f"HAVE  {r:<42} {ours[r]['type']:<9} {ours[r]['title']}")
    for h in sorted(found, key=lambda h: -h["rank"]):
        if h["ref"] not in ours and a.type in (None, h["type"]):
            flag = "CHECK" if h["clearance"] == "check" else "free "
            print(f"{flag} {h['ref']:<42} {h['type']:<9} {h['title'][:60]} | {h['license']} | {h['note'][:60]}")
    for p in problems:
        print(f"could not search {p}", file=sys.stderr)
    return 1 if len(problems) == len(names) else 0


def cmd_get(a):
    bad = 0
    for ref in a.ref:
        try:
            state, path = get(ref, a.res, a.project, a.effect, a.max_mb)
            print(f"{state}: {ref} -> {path}", flush=True)
        except (OSError, ValueError, KeyError) as e:
            bad = 1
            print(f"failed: {ref}: {e}", file=sys.stderr, flush=True)
    return bad


def cmd_effect(a):
    table = effects()
    if not a.id:
        for e in table.values():
            print(f"{e['id']:<20} {e['status']:<12} {e['name']}")
        return 0
    if a.id not in table:
        raise ValueError(f"Unknown effect {a.id!r}. Run: source.py effect")
    e = table[a.id]
    print(json.dumps(e, indent=1, ensure_ascii=False))
    have = {x["ref"]: x["path"] for x in library()}
    bad = 0
    for ref in e["assets"]:
        if ref in have:
            use(have[ref], a.project, a.id if a.project else None)
            print(f"HAVE    {ref}  {have[ref]}")
        elif a.get:
            state, path = get(ref, a.res, a.project, a.id)
            print(f"{state}: {ref} -> {path}")
        else:
            bad = 1
            print(f"MISSING {ref}")
    return bad


def cmd_list(a):
    for x in sorted(library(), key=lambda x: (x["type"], x["ref"])):
        if a.type in (None, x["type"]):
            print(f"{x['type']:<9} {x['ref']:<42} {x['title']}")
    return 0


def cmd_verify(a):
    bad = n = 0
    for x in library():
        for f in x["files"]:
            n += 1
            p = x["root"] / f[x["key"]]
            if not p.is_file() or workspace.sha256(p) != f["sha256"]:
                bad += 1
                print(f"PROBLEM {x['ref']}: {p}")
    print(f"{n} files checked, {bad} problems")
    return bool(bad)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    f = s.add_parser("find")
    f.add_argument("query")
    f.add_argument("--type", choices=CATEGORY)
    f.add_argument("--from", dest="source", action="append", choices=PROVIDERS)
    f.add_argument("--limit", type=int, default=8)
    f.set_defaults(run=cmd_find)
    g = s.add_parser("get")
    g.add_argument("ref", nargs="+")
    g.add_argument("--effect")
    g.add_argument("--max-mb", type=int, default=600)
    g.set_defaults(run=cmd_get)
    e = s.add_parser("effect")
    e.add_argument("id", nargs="?")
    e.add_argument("--get", action="store_true")
    e.set_defaults(run=cmd_effect)
    for x in (g, e):
        x.add_argument("--res", choices=RES, default="2k")
        x.add_argument("--for", dest="project", help="project-id or project-id:shot-id")
    ls = s.add_parser("list")
    ls.add_argument("--type", choices=CATEGORY)
    ls.set_defaults(run=cmd_list)
    s.add_parser("verify").set_defaults(run=cmd_verify)
    a = p.parse_args()
    try:
        return a.run(a)
    except (OSError, ValueError) as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
