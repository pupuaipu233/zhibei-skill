#!/usr/bin/env python3
"""Supplement an assistant's web research with public GitHub and Hacker News APIs."""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = "zhibei-project-research/1.0 (public research discovery)"


def fetch(url: str, accept: str = "application/json") -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.load(response)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="Search phrase without student names or private details")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    query = args.query.strip()
    if not query:
        parser.error("query cannot be empty")
    limit = max(1, min(args.limit, 10))
    outcomes = 0

    endpoints = (
        (
            "GitHub repositories",
            "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": query, "sort": "updated", "per_page": limit}),
            lambda payload: [
                {"title": item.get("full_name"), "url": item.get("html_url"), "description": item.get("description"), "updated_at": item.get("updated_at"), "stars": item.get("stargazers_count"), "license": (item.get("license") or {}).get("spdx_id")}
                for item in payload.get("items", [])
            ],
        ),
        (
            "Hacker News discussions",
            "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({"query": query, "tags": "(story,comment)", "hitsPerPage": limit}),
            lambda payload: [
                {"title": item.get("title") or (item.get("story_title") or "Comment"), "url": item.get("url") or item.get("story_url") or ("https://news.ycombinator.com/item?id=" + str(item.get("objectID", ""))), "date": item.get("created_at"), "excerpt": (item.get("comment_text") or "").replace("<p>", " ").replace("</p>", " ")[:350]}
                for item in payload.get("hits", [])
            ],
        ),
    )

    for label, url, normalize in endpoints:
        print(f"\n## {label}")
        try:
            payload = fetch(url)
            items = normalize(payload)
            outcomes += 1
            if items:
                for item in items:
                    print(json.dumps(item, ensure_ascii=False))
            else:
                print("No results returned.")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            reason = getattr(exc, "reason", None) or str(exc)
            status = getattr(exc, "code", None)
            print(f"Search unavailable (HTTP {status if status else 'network'}): {reason}", file=sys.stderr)
    if outcomes == 0:
        print("Neither public API responded. Treat live research as unavailable and state the evidence gap.", file=sys.stderr)
        return 2
    print("\nDiscovery results only. Open original sources, verify dates and claims, and report the search date before drawing conclusions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
