#!/usr/bin/env python3
"""Build update.json from the GitHub Releases of this repo (sha256 comes from the release itself).

Release rules
  * tag = version, e.g. v2.1 / v2.2  (dotted numbers, leading v ignored)
  * attach the ROM .zip to the release; the first .zip asset is used
  * drafts and pre-releases are skipped
  * release body = changelog
sha256 is taken from the asset "digest" that GitHub computes on upload.  If GitHub has none (old assets),
the zip is downloaded once and hashed here.  Nothing is ever written without a sha256.
Usage: GITHUB_TOKEN=... python3 make_update_json.py [owner/repo]   (default aqbaloch6205/Thunder_Next_Ota)
"""
import hashlib, json, os, re, sys, urllib.request

REPO = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITHUB_REPOSITORY", "aqbaloch6205/Thunder_Next_Ota")
VER = re.compile(r"^[vV]?(\d+(?:\.\d+)*)$")


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "thunder-ota"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    return urllib.request.urlopen(req, timeout=60)


def sha_of(url):
    h = hashlib.sha256()
    with get(url) as r:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def key(v):
    return tuple(int(x) for x in v.split("."))


def build(releases):
    out = []
    for r in releases:
        m = VER.match(r.get("tag_name", ""))
        if not m or r.get("draft") or r.get("prerelease"):
            continue
        zips = [a for a in r.get("assets", []) if a["name"].lower().endswith(".zip")]
        if not zips:
            continue
        a = zips[0]
        d = (a.get("digest") or "")
        sha = d.split(":", 1)[1] if d.startswith("sha256:") else sha_of(a["browser_download_url"])
        out.append({
            "version": m.group(1),
            "file": a["browser_download_url"],
            "sha256": sha.lower(),
            "size": a.get("size", 0),
            "url": r["html_url"],
            "changelog": (r.get("body") or "").strip(),
        })
    out.sort(key=lambda e: key(e["version"]))
    return out


def main():
    with get("https://api.github.com/repos/%s/releases?per_page=100" % REPO) as r:
        rel = build(json.load(r))
    if not rel:
        sys.exit("no usable releases (need a v<number> tag with a .zip asset)")
    last = rel[-1]
    doc = {
        # top-level = newest release, kept for old Settings builds; new builds read "releases"
        "version": last["version"], "file": last["file"], "sha256": last["sha256"],
        "url": last["url"], "changelog": last["changelog"],
        "releases": rel,
    }
    with open("update.json", "w") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")
    print("update.json:", ", ".join(e["version"] for e in rel))


if __name__ == "__main__":
    main()
