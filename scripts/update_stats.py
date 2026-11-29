#!/usr/bin/env python3
"""Refresh the catalog's machine-managed GitHub release statistics."""
import argparse
import difflib
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

API = "https://api.github.com"
NEXT_PAGE = re.compile(r'<([^>]+)>;\s*rel="next"')


class RateLimited(Exception):
    pass


def get_json(url):
    if not url.startswith(f"{API}/"):
        raise ValueError("expected a GitHub API URL")
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "vicuna-plugins-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response), response.headers.get("Link", "")
    except HTTPError as error:
        with error:
            if error.code == 429 or (
                error.code == 403
                and (
                    error.headers.get("X-RateLimit-Remaining") == "0"
                    or error.headers.get("Retry-After")
                    or b"rate limit" in error.read().lower()
                )
            ):
                raise RateLimited from error
        raise


def pages(url):
    url += "?per_page=100"
    while url:
        items, links = get_json(url)
        if not isinstance(items, list):
            raise ValueError("expected a paginated list from GitHub")
        yield from items
        next_page = NEXT_PAGE.search(links)
        url = next_page.group(1) if next_page else None


def repo_stats(source):
    url = f"{API}/repos/{source}"
    repo, _ = get_json(url)
    if repo["private"]:
        raise ValueError("source repository is private")
    downloads = 0
    latest = ""
    for release in pages(f"{url}/releases"):
        if release["draft"]:
            continue
        latest = max(latest, release["published_at"])
        for asset in pages(f"{url}/releases/{release['id']}/assets"):
            count = asset["download_count"]
            if type(count) is not int or count < 0:
                raise ValueError("invalid GitHub asset download count")
            downloads += count
    if downloads >= 2**53:
        raise ValueError("download count exceeds Vicuna's supported range")

    stats = {"downloads": downloads, "addedAt": repo["created_at"]}
    updated = latest or repo["pushed_at"]
    if updated:
        stats["updatedAt"] = updated
    return stats


def refresh(index):
    changed = False
    for entry in index["plugins"]:
        source = entry["source"]
        try:
            stats = repo_stats(source)
        except RateLimited:
            print(f"warning: GitHub API rate limit at {source}. "
                  "Keeping existing stats for this and remaining entries.", file=sys.stderr)
            break
        except (OSError, ValueError, KeyError, TypeError) as error:
            # Keep all old values if any request for this source failed.
            print(f"warning: {source}: {error}. Keeping existing stats.", file=sys.stderr)
            continue
        if any(entry.get(key) != value for key, value in stats.items()):
            entry.update(stats)
            changed = True
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="print a diff without writing")
    args = parser.parse_args()

    path = Path("index.json")
    before = path.read_text(encoding="utf-8")
    index = json.loads(before)
    if not refresh(index):
        print("No catalog stats changed.")
        return

    after = json.dumps(index, indent=2) + "\n"
    if args.dry_run:
        sys.stdout.writelines(difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile="a/index.json",
            tofile="b/index.json",
        ))
    else:
        path.write_text(after, encoding="utf-8")


if __name__ == "__main__":
    main()
