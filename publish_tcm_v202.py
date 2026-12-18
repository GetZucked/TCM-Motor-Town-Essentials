"""One-time release of the approved installer. No draft publication before 22:00 UTC."""
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import time
import urllib.request
import urllib.parse

REPO = "GetZucked/TCM-Motor-Town-Essentials"
TAG = "v2.0.2"
ASSET = "TCM_v2.0.2_Setup.exe"
SHA = "d1c1e13cf1f5983372467b507bd18d686bf23f0615f00adefb5ff86d6a00d744"
OLD_SHA = "84d35d5e7513cc7df29f8c437d8c0a6e596540a031e62b06a9b0019ffa6e4486"
TARGET = dt.datetime(2026, 12, 19, 22, 0, tzinfo=dt.timezone.utc)
RELEASE_URL = f"https://github.com/{REPO}/releases/tag/{TAG}"
ANNOUNCEMENT = f"""**TCM v2.0.2 — Community Quality of Life Update is LIVE!**

Motor Town v0.7.20 Stable

With no confirmed release date for Motor Town v0.7.21, we've brought community-requested customization and language support forward instead of making you wait for v2.5.0.

**What's new**
• Feature illustration toggle and adjustable menu opacity
• Startup animation toggle/replay, alternate menu shortcut, saved window size/position and layout presets
• Saved menu preferences and last/default tab
• Live language switching: English, Português (Brasil), Deutsch, Español, Français
• Official Discord and manual Check for Updates buttons

All 68 existing gameplay capabilities and the v2.0.1 Instant Construction hotfix are retained. Developer tested on 0.7.20 Stable; local Malwarebytes scan reported no detections.

Special thanks to THEO for sound design and Brazilian Portuguese localization review, and to everyone who provided feedback.

**Download:** {RELEASE_URL}
Close Motor Town and run the new installer. No uninstall required for a compatible existing installation.

100% Free. No subscriptions. No paywalls.
Less Grinding. More Playing. Your Game. Your Rules."""
FILES = ("index.html", "roadmap.html", "ROADMAP.md", "README.md", "motor-town-trainer.html")

def gh(endpoint, method=None, body=None, pages=False):
    args = ["gh", "api", endpoint]
    if pages:
        args += ["--paginate", "--slurp"]
    if method:
        args += ["--method", method]
    if body is not None:
        args += ["--input", "-"]
    raw = subprocess.run(args, input=json.dumps(body) if body is not None else None,
                         text=True, capture_output=True, check=True).stdout
    return json.loads(raw) if raw.strip() else {}

def check_release():
    pages = gh(f"repos/{REPO}/releases?per_page=100", pages=True)
    releases = [r for page in pages for r in page if r["tag_name"] == TAG]
    if len(releases) != 1:
        raise RuntimeError("Create exactly one draft release tagged v2.0.2.")
    r = releases[0]
    if r.get("prerelease"):
        raise RuntimeError("Uncheck pre-release; v2.0.2 is the next stable release.")
    assets = r.get("assets", [])
    if len(assets) != 1 or assets[0]["name"] != ASSET:
        raise RuntimeError("Draft must contain only the approved TCM_v2.0.2_Setup.exe asset, not source ZIPs.")
    a = assets[0]
    if a.get("state") != "uploaded" or a.get("size", 0) <= 0:
        raise RuntimeError("Installer upload is incomplete.")
    if (a.get("digest") or "").lower() != "sha256:" + SHA:
        raise RuntimeError("GitHub asset SHA-256 doesn't match the certified installer. Do not publish.")
    if SHA not in (r.get("body") or ""):
        raise RuntimeError("Paste the exact certified SHA-256 into the draft release notes.")
    print(f"Validated {ASSET}: {SHA}; draft={r.get('draft')}", flush=True)
    return r

def replace(s, old, new):
    if old in s:
        return s.replace(old, new)
    if new in s:
        return s
    raise RuntimeError("Website source does not match expected text: " + old[:100])

def website_changes():
    data = {f: Path(f).read_text(encoding="utf-8") for f in FILES}
    orig = data.copy()
    s = data["index.html"]
    s = replace(s, 'href="#community-update">Next Update</a>', 'href="#community-update">Latest Update</a>')
    s = replace(s, 'Next: v2.0.2 · December 19 at 4 PM CST ↓', 'Now available: v2.0.2 · Community Quality of Life Update ↓')
    s = replace(s, '/releases/download/v2.0.1/TCM_v2.0.1_Setup.exe', '/releases/download/v2.0.2/TCM_v2.0.2_Setup.exe')
    s = replace(s, 'Download TCM v2.0.1 Windows installer', 'Download TCM v2.0.2 Windows installer')
    s = replace(s, 'Download TCM v2.0.1 for Windows', 'Download TCM v2.0.2 for Windows')
    s = replace(s, 'id="version">v2.0.1', 'id="version">v2.0.2')
    s = replace(s, 'Gameplay &amp; management features in v2.0.1', 'Gameplay &amp; management features in v2.0.2')
    s = replace(s, 'Next public update / v2.0.2', 'Latest public release / v2.0.2')
    s = replace(s, 'Release candidate · Tested on v0.7.20 Stable', 'Released · Tested on v0.7.20 Stable')
    s = replace(s, 'Planned release: December 19, 2026 · 4:00 PM CST', 'Released: December 19, 2026')
    s = replace(s, 'v2.0.1 remains the current public download until v2.0.2 is released.', 'v2.0.2 is now the current public GitHub release.')
    s = replace(s, 'The developer reports no threats detected by Malwarebytes for v2.0.1.', 'The developer reports no threats detected by Malwarebytes for v2.0.1 and v2.0.2. The v2.0.2 installer was validated in-game on Motor Town v0.7.20 Stable.')
    s = replace(s, 'Current v2.0.1 installer SHA-256', 'Current v2.0.2 installer SHA-256')
    s = replace(s, OLD_SHA, SHA)
    s = s.replace('planned for v2.0.2', 'delivered in v2.0.2').replace('now planned for v2.0.2', 'now available in v2.0.2')
    # Published mirrors are updated independently; keep historical ModDB claims and URL.
    s = s.replace('v2.0.1 authorized</small>', 'v2.0.1 authorized · v2.0.2 mirror pending</small>')
    s = s.replace(f'v2.0.1 authorized · v2.0.2 mirror pending · v2.0.2 mirror pending', 'v2.0.1 authorized · v2.0.2 mirror pending')
    s = s.replace('<a class="btn" href="roadmap.html#v202">View the updated roadmap →</a>', f'<a class="btn primary" href="{RELEASE_URL}">Download v2.0.2 ↗</a><a class="btn" href="roadmap.html#v202">View the updated roadmap →</a>') if 'Download v2.0.2 ↗' not in s else s
    s = s.replace('Personalization arrives earlier', 'Personalization is now available')
    data["index.html"] = s
    s = data["roadmap.html"]
    s = replace(s, 'Last updated · December 18, 2026', 'Last updated · December 19, 2026')
    s = replace(s, 'Released · Current public version</div><p class="version">v2.0.1', 'Released · Previous version</div><p class="version">v2.0.1')
    s = replace(s, 'Planned next release · v0.7.20 Stable', 'Released · Current public version')
    s = replace(s, 'Planned release: December 19, 2026 · 4:00 PM CST', 'Released: December 19, 2026')
    s = replace(s, 'Release candidate · Developer-tested on v0.7.20 Stable', 'Released · Developer-tested on v0.7.20 Stable')
    s = replace(s, 'TCM v2.0.1 remains the current public version until the planned release.', f'TCM v2.0.2 is now the current public version. <a href="{RELEASE_URL}">View release ↗</a>.')
    s = s.replace('TCM v2.0.1 remains the current public release.', 'TCM v2.0.2 is the current public release.')
    s = s.replace('now scheduled to arrive earlier in v2.0.2', 'now available in v2.0.2')
    s = s.replace('The planned v2.0.2 release is December 19, 2026 at 4:00 PM CST;', 'v2.0.2 was released December 19, 2026;')
    data["roadmap.html"] = s
    s = data["ROADMAP.md"]
    s = replace(s, 'Last updated: December 18, 2026', 'Last updated: December 19, 2026')
    s = replace(s, '| v2.0.1 | Instant Construction Hotfix | Released — current public version |', '| v2.0.1 | Instant Construction Hotfix | Previous release |')
    s = replace(s, 'Planned December 19, 2026 at 4:00 PM CST; release candidate tested on v0.7.20 Stable', 'Released December 19, 2026 — current public version')
    s = replace(s, 'Released — current public version (December 17, 2026)', 'Previous public version (December 17, 2026)')
    s = replace(s, 'Release candidate — tested by the developer on Motor Town v0.7.20 Stable; not yet publicly released.', 'Released — current public version; developer validated on Motor Town v0.7.20 Stable.')
    s = replace(s, 'Planned public release: Saturday, December 19, 2026 at 4:00 PM CST (22:00 UTC).', 'Public release: Saturday, December 19, 2026.')
    s = replace(s, 'TCM v2.0.1 remains the current public release until v2.0.2 is published.', 'TCM v2.0.2 is the current public release.')
    s = s.replace('The v2.0.2 release candidate provides', 'v2.0.2 provides')
    s = s.replace('The planned v2.0.2 release is December 19, 2026 at 4:00 PM CST.', 'v2.0.2 was released December 19, 2026.')
    if '[View v2.0.2 release]' not in s:
        s = s.replace('**Public release: Saturday, December 19, 2026.**', f'**Public release: Saturday, December 19, 2026.**\n\n[View v2.0.2 release]({RELEASE_URL})')
    data["ROADMAP.md"] = s
    s = data["README.md"]
    s = replace(s, 'Current public release: [v2.0.1 — Instant Construction Hotfix](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.0.1)', f'Current public release: [v2.0.2 — Community Quality of Life Update]({RELEASE_URL})')
    s = replace(s, 'Current v2.0.1 Installer SHA-256', 'Current v2.0.2 Installer SHA-256')
    s = replace(s, OLD_SHA, SHA)
    s = replace(s, 'This checksum applies to `TCM_v2.0.1_Setup.exe`.', 'This checksum applies to `TCM_v2.0.2_Setup.exe`.')
    data["README.md"] = s
    s = data["motor-town-trainer.html"]
    s = replace(s, '/releases/download/v2.0.1/TCM_v2.0.1_Setup.exe', '/releases/download/v2.0.2/TCM_v2.0.2_Setup.exe')
    s = s.replace('TCM v2.0.1', 'TCM v2.0.2').replace('current v2.0.1 features', 'current v2.0.2 features')
    data["motor-town-trainer.html"] = s
    # Verify intentional preservation of all existing browser scripts and screenshot bytes.
    for name in ("index.html", "roadmap.html", "motor-town-trainer.html"):
        for regex in (r"<script\b[^>]*>.*?</script>", r"<img\b[^>]*>"):
            if re.findall(regex,orig[name],re.S) != re.findall(regex,data[name],re.S):
                raise RuntimeError(f"Unexpected script/image edit in {name}")
    return {f: s for f,s in data.items() if s != orig[f]}

def post_discord():
    webhook = os.environ.get("DISCORD_RELEASE_WEBHOOK_URL", "")
    if not webhook:
        print("No release-channel webhook configured; post Discord announcement manually.")
        return
    url = urllib.parse.urlparse(webhook)
    if url.scheme != "https" or url.hostname not in ("discord.com", "discordapp.com") or not url.path.startswith("/api/webhooks/"):
        print("::warning::Invalid Discord release webhook URL; post the release announcement manually.")
        return
    req = urllib.request.Request(webhook, method="POST",
        data=json.dumps({"content": ANNOUNCEMENT, "allowed_mentions":{"parse":[]}}).encode(),
        headers={"Content-Type":"application/json","User-Agent":"TCM-release/2.0.2"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print("Discord release announcement sent.", resp.status)
    except Exception:
        # Do not expose secret webhook URL in logs, and do not retry a possibly successful request.
        print("::warning::Discord announcement could not be confirmed; check channel and post manually if missing.")

def main():
    now = dt.datetime.now(dt.timezone.utc)
    if os.environ.get("RELEASE_EVENT") == "schedule" and now.date() != TARGET.date():
        print("This one-time release schedule is not for today."); return
    if os.environ.get("GITHUB_REPOSITORY","").lower() != REPO.lower():
        raise RuntimeError("Unexpected repository.")
    r = check_release()
    verify_only = os.environ.get("VERIFY_ONLY") == "true"
    if verify_only:
        print("Website preflight:", list(website_changes()))
        print("Verification only: no release, commit, or announcement was sent.")
        return
    if now < TARGET:
        wait = (TARGET - now).total_seconds()
        if wait > 12*60:
            raise RuntimeError("Too early to publish. Use verify_only or wait until the release window.")
        print(f"Waiting {wait:.1f}s until 22:00 UTC.", flush=True)
        while dt.datetime.now(dt.timezone.utc) < TARGET:
            time.sleep(min(1,max(0.01,(TARGET-dt.datetime.now(dt.timezone.utc)).total_seconds())))
        r = check_release()
    if dt.datetime.now(dt.timezone.utc) < TARGET:
        raise RuntimeError("Never publish before the planned release time.")
    if r["draft"]:
        r=gh(f"repos/{REPO}/releases/{r['id']}", "PATCH", {"draft":False,"prerelease":False,"make_latest":"true"})
        if r.get("draft") or r.get("prerelease") or r.get("tag_name") != TAG:
            raise RuntimeError("Release publication could not be confirmed.")
        print("Release published:", RELEASE_URL, flush=True)
        post_discord()
    else:
        print("Already published; reconciling website without another announcement.")
    # Update website only after the asset is public. Reconcile against the latest branch.
    subprocess.run(["git","pull","--ff-only"],check=True)
    updates=website_changes()
    if updates:
        for f,s in updates.items():
            Path(f).write_text(s,encoding="utf-8")
        subprocess.run(["git","config","user.name","github-actions[bot]"],check=True)
        subprocess.run(["git","config","user.email","41898282+github-actions[bot]@users.noreply.github.com"],check=True)
        subprocess.run(["git","add","--",*updates],check=True)
        subprocess.run(["git","commit","-m","Publish TCM v2.0.2 release information"],check=True)
        subprocess.run(["git","push"],check=True)
        print("Updated website and README.")
    else:
        print("Website already updated.")
    # GITHUB_TOKEN commits do not themselves trigger branch-source Pages.
    try:
        gh(f"repos/{REPO}/pages/builds","POST")
        print("GitHub Pages build requested.")
    except subprocess.CalledProcessError:
        print("::warning::Release is public and site files are committed. Pages build request failed; trigger Pages rebuild manually.")
        raise

if __name__ == "__main__":
    main()
