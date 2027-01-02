"""Submit new or changed pages to IndexNow (Bing, Naver, Yandex, etc.).

Usage, in this order around a deployment:
  ping-indexnow.py prepare         After build-site.py: add the ownership key file and a page
                                   hash list to dist/, then print a JSON list of the pages whose
                                   content differs from the live hash list (all pages if the live
                                   list cannot be read, so that no change is lost).
  ping-indexnow.py submit '<json>' Send that list once the new version is live.

Requires INDEXNOW_KEY in the environment. Keep it out of the repository: only the site
owner and the search engines should know it. When it is unset, nothing is written or sent.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

from site_common import ORIGIN, ROOT

INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
HOST = ORIGIN.removeprefix("https://").removeprefix("http://").rstrip("/")
DIST = ROOT / "dist"
STATE_FILE = "indexnow-state.json"
RETRY_DELAYS = [10, 30, 60]


def request(target):
    """Open a URL, retrying because a lost submission is not picked up by later builds."""
    for delay in [*RETRY_DELAYS, None]:
        try:
            with urllib.request.urlopen(target, timeout=20) as resp:
                return resp.status, resp.read()
        except OSError as error:
            # A missing file stays missing: the first run has no live hash list yet.
            if delay is None or getattr(error, "code", None) == 404:
                raise
            print(f"{error}; retrying in {delay}s", file=sys.stderr)
            time.sleep(delay)


def page_file(url):
    path = url.removeprefix(ORIGIN).lstrip("/")
    if path.endswith(".html"):
        return DIST / path
    index = DIST / path / "index.html"
    return index if index.is_file() else DIST / f"{path}.html"


def page_hash(url):
    source = page_file(url).read_text(encoding="utf-8")
    # Scripts, JSON-LD and asset version stamps change without the page content changing.
    source = re.sub(r"<script\b.*?</script>", "", source, flags=re.S)
    source = re.sub(r"\?v=[\w.-]+", "", source)
    # The footer's end year changes on every page each January.
    source = re.sub(r"(© \d{4})–\d{4}", r"\1", source)
    return hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]


def prepare(key):
    urls = re.findall(r"<loc>([^<]+)</loc>", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
    if not urls:
        raise ValueError("no URLs found in dist/sitemap.xml")
    built = {url: page_hash(url) for url in urls}
    try:
        live = json.loads(request(f"{ORIGIN}/{STATE_FILE}")[1])
    except (OSError, ValueError) as error:
        print(f"Live hash list unavailable ({error}); listing every page.", file=sys.stderr)
        live = {}
    (DIST / f"{key}.txt").write_text(key, encoding="utf-8")
    (DIST / STATE_FILE).write_text(json.dumps(built, indent=0), encoding="utf-8")
    return [url for url in urls if live.get(url) != built[url]]


def submit(key, urls):
    if not urls:
        print("No changed pages; skipping IndexNow.")
        return
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{ORIGIN}/{key}.txt",
        "urlList": urls,
    }
    status, _ = request(urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    ))
    print(f"IndexNow submitted {len(urls)} URLs: HTTP {status}")


def main():
    command = sys.argv[1:]
    if command != ["prepare"] and not (len(command) == 2 and command[0] == "submit"):
        print(__doc__, file=sys.stderr)
        return 2
    key = os.environ.get("INDEXNOW_KEY", "").strip()
    if not key:
        print("INDEXNOW_KEY not set; skipping IndexNow.", file=sys.stderr)
        if command == ["prepare"]:
            print("[]")
        return 0
    if not re.fullmatch(r"[A-Za-z0-9-]{8,128}", key):
        print("INDEXNOW_KEY must be 8-128 alphanumeric or hyphen characters.", file=sys.stderr)
        return 1
    if command == ["prepare"]:
        print(json.dumps(prepare(key)))
    else:
        submit(key, json.loads(command[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
