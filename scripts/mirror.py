#!/usr/bin/env python3
"""Mirror the latest APK of each app in apps.json into this repo's `apks` release.

Uses the gh CLI (GH_TOKEN must be set). Writes apks.json-derived manifest to
manifest.json. Only re-downloads an app when its upstream version changed.
"""
import hashlib, json, os, re, subprocess, sys, tempfile, datetime

REPO = os.environ["GITHUB_REPOSITORY"]
TAG = "apks"

def gh(*args, json_out=True):
    out = subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out) if json_out else out

def pick_release(app):
    if not app.get("prerelease") and not app.get("tag"):
        return gh("api", f"repos/{app['repo']}/releases/latest")
    rx = re.compile(app.get("tag", "."))
    for rel in gh("api", f"repos/{app['repo']}/releases?per_page=30"):
        if rel["draft"] or not rx.search(rel["tag_name"]):
            continue
        if rel["prerelease"] and not app.get("prerelease"):
            continue
        return rel
    raise RuntimeError("no matching release")

def main():
    apps = json.load(open("apps.json"))
    try:
        old = {a["id"]: a for a in json.load(open("manifest.json"))["apps"]}
    except FileNotFoundError:
        old = {}

    # make sure the release exists
    if subprocess.run(["gh", "release", "view", TAG, "-R", REPO], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", TAG, "-R", REPO, "--title", "Mirrored APKs",
                        "--notes", "Unmodified APKs mirrored weekly from each project's own GitHub releases. See manifest.json for versions, checksums and source links.",
                        "--latest=false"], check=True)

    out, failed = [], []
    tmp = tempfile.mkdtemp()
    for app in apps:
        try:
            rel = pick_release(app)
            rx = re.compile(app["asset"])
            assets = [a for a in rel["assets"] if rx.search(a["name"])]
            if not assets:
                raise RuntimeError("no matching asset in " + rel["tag_name"])
            asset = assets[0]
            prev = old.get(app["id"])
            entry = {
                "id": app["id"], "name": app["name"], "cat": app["cat"], "desc": app["desc"],
                "license": app["license"], "repo": app["repo"],
                "version": rel["tag_name"], "upstream_asset": asset["name"],
                "source": f"https://github.com/{app['repo']}/tree/{rel['tag_name']}",
                "release": rel["html_url"], "file": f"{app['id']}.apk",
            }
            if prev and prev.get("version") == rel["tag_name"] and prev.get("upstream_asset") == asset["name"]:
                entry.update({k: prev[k] for k in ("size", "sha256", "updated")})
                print(f"= {app['name']} {rel['tag_name']} (unchanged)")
            else:
                path = os.path.join(tmp, entry["file"])
                subprocess.run(["curl", "-fsSL", "-o", path, asset["browser_download_url"]], check=True)
                data = open(path, "rb").read()
                if data[:2] != b"PK":
                    raise RuntimeError("download is not an APK/zip")
                entry["size"] = len(data)
                entry["sha256"] = hashlib.sha256(data).hexdigest()
                entry["updated"] = datetime.date.today().isoformat()
                subprocess.run(["gh", "release", "upload", TAG, path, "--clobber", "-R", REPO], check=True)
                print(f"+ {app['name']} {rel['tag_name']} ({len(data)/1048576:.1f} MB)")
            out.append(entry)
        except Exception as e:  # keep the last good copy on failure
            print(f"! {app['name']}: {e}", file=sys.stderr)
            failed.append(app["name"])
            if app["id"] in old:
                out.append(old[app["id"]])

    manifest = {"release": f"https://github.com/{REPO}/releases/download/{TAG}/",
                "checked": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
                "apps": out}
    json.dump(manifest, open("manifest.json", "w"), indent=1)
    if failed:
        print("Failed: " + ", ".join(failed), file=sys.stderr)

if __name__ == "__main__":
    main()
