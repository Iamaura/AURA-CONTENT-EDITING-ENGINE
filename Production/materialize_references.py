#!/usr/bin/env python3
"""Materialize only explicit CC0 JPEG stills in an ignored local reference folder.
No video/audio, no archives, no source-project writes or third-party media scraping."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "Production/references/catalog.json"
HOSTS = {"upload.wikimedia.org", "images.metmuseum.org", "dl.polyhaven.org"}
MAX_BYTES = 40 * 1024 * 1024

def checked_url(url):
    from urllib.parse import urlsplit
    u = urlsplit(url)
    if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password:
        raise ValueError("Unapproved still-image download host: " + url)
    return url

class StillRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, checked_url(newurl))

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_jpg(data, expected):
    if not data.startswith(b"\xff\xd8") or len(data) > MAX_BYTES:
        raise ValueError("Expected bounded JPEG image")
    actual = digest(data)
    if expected and expected != actual:
        raise ValueError("SHA-256 disagrees with pinned registry hash; review source instead of replacing")
    return actual

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path, help="project-local production/references.json")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    manifest = a.manifest.resolve()
    if not manifest.is_relative_to(ROOT) or manifest.parent.name != "production" or manifest.name != "references.json":
        p.error("Manifest must be inside this repository under <project>/production/references.json")
    dest = manifest.parent.parent / "references-for-assets"
    catalog = {i["id"]: i for i in json.loads(CATALOG.read_text())["items"]}
    selected = json.loads(manifest.read_text())["reference_ids"]
    if len(set(selected)) != len(selected) or any(i not in catalog for i in selected):
        p.error("Duplicate or invalid reference IDs")
    records = []
    errors = 0
    opener = urllib.request.build_opener(StillRedirect())
    for ref_id in selected:
        if not ref_id.startswith("R-") or not ref_id.replace("-", "").isalnum():
            p.error("Invalid reference ID")
        item = catalog[ref_id]
        status = {"id": ref_id, "source": item["source"], "creator": item["creator"],
                  "license": item["license"], "license_url": item["license_url"],
                  "download": item["download"], "expected_sha256": item["sha256"]}
        if not item["download"] or item["license"] != "CC0 1.0":
            status["status"] = "manual-source-review"
            print(f"{ref_id}: open source page manually")
        elif a.dry_run:
            checked_url(item["download"])
            status["status"] = "planned"
            print(f"{ref_id}: CC0 JPEG -> {dest / ref_id / 'reference.jpg'}")
        else:
            target = dest / ref_id / "reference.jpg"
            try:
                if target.exists():
                    data = target.read_bytes()
                    status["sha256"] = validate_jpg(data, item["sha256"])
                    status["status"] = "existing"
                else:
                    req = urllib.request.Request(checked_url(item["download"]), headers={"User-Agent": "AURA-Reference-Research/1.0"})
                    with opener.open(req, timeout=30) as response:
                        checked_url(response.geturl())
                        if response.headers.get_content_type() not in ("image/jpeg", "application/octet-stream"):
                            raise ValueError("Unexpected content type")
                        data = response.read(MAX_BYTES + 1)
                    status["sha256"] = validate_jpg(data, item["sha256"])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open("xb") as output:
                        output.write(data)
                    status["status"] = "downloaded"
                status["file"] = str(target.relative_to(dest))
                print(f"{ref_id}: {status['status']} ({status['sha256'][:12]})")
            except (OSError, ValueError) as exc:
                errors += 1
                status["status"] = "blocked"
                status["error"] = str(exc)
                print(f"{ref_id}: blocked: {exc}", file=sys.stderr)
        records.append(status)
    if not a.dry_run:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "manifest.json").write_text(json.dumps({"status":"reference-only; inspect and separately clear before production","items":records}, indent=2)+"\n")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
