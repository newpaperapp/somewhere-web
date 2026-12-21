"""Submit URLs from dist/sitemap.xml to IndexNow (Bing, Yandex, Naver, etc.).

Requires INDEXNOW_KEY in the environment and a matching <INDEXNOW_KEY>.txt file
served at the site root. When INDEXNOW_KEY is unset, the script exits 0 cleanly.
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

from site_common import ORIGIN, ROOT

INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
HOST = ORIGIN.removeprefix("https://").removeprefix("http://").rstrip("/")


def main():
    key = os.environ.get("INDEXNOW_KEY", "").strip()
    if not key:
        print("INDEXNOW_KEY not set; skipping IndexNow ping.")
        return 0
    if not re.fullmatch(r"[A-Za-z0-9-]{8,128}", key):
        print("INDEXNOW_KEY must be 8-128 alphanumeric or hyphen characters.", file=sys.stderr)
        return 1

    sitemap = ROOT / "dist/sitemap.xml"
    if not sitemap.is_file():
        print("dist/sitemap.xml not found; run scripts/build-site.py first.", file=sys.stderr)
        return 1

    urls = re.findall(r"<loc>([^<]+)</loc>", sitemap.read_text())
    if not urls:
        print("No URLs found in dist/sitemap.xml.", file=sys.stderr)
        return 1
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{ORIGIN}/{key}.txt",
        "urlList": urls,
    }
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        print(f"IndexNow submitted {len(urls)} URLs: HTTP {resp.status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
