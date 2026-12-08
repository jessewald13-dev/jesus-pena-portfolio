#!/usr/bin/env python3
"""Give site.css and site.js content-hashed filenames.

A static site with no build step has no way to tell a browser that a
stylesheet changed. The old fix was a hand-maintained ?v= query, which only
works if you remember to bump it; forget once and a returning visitor gets
new HTML with a stale stylesheet. Hashing the filename makes the name change
whenever the bytes change, so the browser has no cached copy to reuse and the
old name can be cached forever.

    python3 tools/hash-assets.py            rename to match content, rewrite index.html
    python3 tools/hash-assets.py --check    exit 1 if anything is out of date

Run it before every deploy. --check is the one to wire into CI or a hook.
"""

import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
HASH_LEN = 8

# (directory, stem, suffix) for each asset that gets a hashed name
ASSETS = [
    ("assets/css", "site", ".css"),
    ("assets/js", "site", ".js"),
]


def find_current(folder: pathlib.Path, stem: str, suffix: str) -> pathlib.Path:
    """The one file on disk for this asset, hashed or not."""
    exact = folder / f"{stem}{suffix}"
    hashed = sorted(folder.glob(f"{stem}.*{suffix}"))
    # a .css glob of "site.*.css" will not match "site.css", so these are disjoint
    found = ([exact] if exact.exists() else []) + hashed
    if not found:
        sys.exit(f"error: no {stem}*{suffix} in {folder}")
    if len(found) > 1:
        names = ", ".join(f.name for f in found)
        sys.exit(f"error: {folder} holds more than one {stem}{suffix}: {names}\n"
                 f"       delete the stale ones, keep the file index.html points at")
    return found[0]


def digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:HASH_LEN]


def main() -> int:
    check_only = "--check" in sys.argv
    page = PAGE.read_text(encoding="utf-8")
    original_page = page
    renames = []
    stale = []

    for folder_name, stem, suffix in ASSETS:
        folder = ROOT / folder_name
        current = find_current(folder, stem, suffix)
        want = folder / f"{stem}.{digest(current)}{suffix}"

        # the reference in index.html, with or without a ?v= query
        ref = re.compile(
            re.escape(f"{folder_name}/{stem}") + r"(?:\.[0-9a-f]+)?" + re.escape(suffix) + r"(?:\?[^\"']*)?"
        )
        new_ref = f"{folder_name}/{want.name}"
        if not ref.search(page):
            sys.exit(f"error: index.html does not reference {folder_name}/{stem}{suffix}")

        if current != want:
            stale.append(f"{current.name} -> {want.name}")
            if not check_only:
                current.rename(want)
                renames.append((current.name, want.name))

        updated = ref.sub(new_ref, page)
        if updated != page and check_only:
            stale.append(f"index.html points at the wrong name for {stem}{suffix}")
        page = updated

    if check_only:
        if stale:
            print("out of date:")
            for s in stale:
                print(f"  {s}")
            print("run: python3 tools/hash-assets.py")
            return 1
        print("hashed asset names match their content")
        return 0

    if page != original_page:
        PAGE.write_text(page, encoding="utf-8")

    if renames:
        for old, new in renames:
            print(f"{old} -> {new}")
        print("index.html updated")
    else:
        print("already current, nothing to do")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
