#!/usr/bin/env python3
"""Release approved pieces whose date has come. No dependencies, no AI.

A waiting piece is one folder:

    _scheduled/<name>/publish.json   {"at": "2027-01-07T18:30:00+05:30",
                                      "url": "/work/<page>.html",
                                      "shelf": "series"}
    _scheduled/<name>/card.html      the homepage card, one <a class="item"> element
    _scheduled/<name>/files/...      the files, at the paths they will have on the site

GitHub Pages does not serve folders whose name starts with an underscore.

    publish_due.py --check   test every waiting piece, change nothing
    publish_due.py --next    print the seconds until the next release within a day
    publish_due.py           release what is due and print the address of each
"""
import json
import math
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

DAY = 24 * 60 * 60


def load(folder, root):
    """Return the piece as a dict, or raise ValueError saying what is wrong."""
    def need(ok, why):
        if not ok:
            raise ValueError(f"{folder.name}: {why}")

    for name in ("publish.json", "card.html"):
        need((folder / name).is_file(), f"{name} is missing")
    try:
        meta = json.loads((folder / "publish.json").read_text(encoding="utf-8"))
        at = datetime.fromisoformat(meta["at"])
        url, shelf = meta["url"], meta["shelf"]
    except (KeyError, TypeError, ValueError) as err:
        raise ValueError(f"{folder.name}: publish.json is not usable ({err!r})")
    need(at.tzinfo is not None, 'the time needs its offset, for example "+05:30"')

    base = folder / "files"
    files = sorted(p for p in base.rglob("*") if p.is_file())
    paths = [p.relative_to(base) for p in files]
    need(not any(p.is_symlink() for p in base.rglob("*")), "links are not allowed in files/")
    need(url.startswith("/") and Path(url[1:]) in paths, f"files/ does not hold the page {url}")
    for path in paths:
        need(path.parts[0] in ("work", "assets"), f"{path} is outside work/ and assets/")
        need(not (root / path).exists(), f"{path} is already on the site")

    card = (folder / "card.html").read_text(encoding="utf-8").strip()
    need(card.startswith("<a class=\"item") and card.endswith("</a>"), "card.html is not one card")
    need(f'href="{url}"' in card, f"the card does not link to {url}")
    return {"folder": folder, "at": at, "url": url, "shelf": shelf, "card": card, "paths": paths}


def add_card(home, piece):
    """Put the card first in its shelf."""
    if f'href="{piece["url"]}"' in home:
        raise ValueError(f'{piece["folder"].name}: the homepage already links to {piece["url"]}')
    start = re.search(
        r'<section class="shelf" id="%s">(?:(?!</section>).)*?<div class="grid[^"]*">\n'
        % re.escape(piece["shelf"]), home, re.S)
    if not start:
        raise ValueError(f'{piece["folder"].name}: no shelf called {piece["shelf"]}')
    return home[:start.end()] + "      " + piece["card"] + "\n" + home[start.end():]


def pieces(root):
    """Return (pieces that can be released, problems found)."""
    waiting, problems = [], []
    for folder in sorted((root / "_scheduled").glob("*/")):
        try:
            piece = load(folder, root)
            add_card((root / "index.html").read_text(encoding="utf-8"), piece)
            waiting.append(piece)
        except ValueError as err:
            problems.append(str(err))
    return waiting, problems


def seconds_to_next(root, now):
    """Seconds until the next release, 0 if one is due, None if none is within a day."""
    left = [(piece["at"] - now).total_seconds() for piece in pieces(root)[0]]
    left = [s for s in left if s <= DAY]
    return max(0, math.ceil(min(left))) if left else None


def run(root, now, check=False):
    """Release what is due. Returns (addresses released, problems found)."""
    index = root / "index.html"
    released = []
    waiting, problems = pieces(root)
    # Oldest first, so the newest card ends up on top.
    for piece in sorted(waiting, key=lambda p: p["at"]):
        if check:
            print(f'{piece["at"].isoformat()}  {piece["url"]}', file=sys.stderr)
            continue
        if piece["at"] > now:
            continue
        try:
            home = add_card(index.read_text(encoding="utf-8"), piece)
            clash = [p for p in piece["paths"] if (root / p).exists()]
            if clash:
                raise ValueError(f'{piece["folder"].name}: {clash[0]} is already on the site')
        except ValueError as err:
            problems.append(str(err))
            continue
        for path in piece["paths"]:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(piece["folder"] / "files" / path, root / path)
        index.write_text(home, encoding="utf-8")
        shutil.rmtree(piece["folder"])
        released.append(piece["url"])
    return released, problems


if __name__ == "__main__":
    if "--next" in sys.argv:
        seconds = seconds_to_next(Path.cwd(), datetime.now(timezone.utc))
        print("" if seconds is None else seconds)
        sys.exit(0)
    done, wrong = run(Path.cwd(), datetime.now(timezone.utc), check="--check" in sys.argv)
    print("\n".join(done))
    for line in wrong:
        print(f"::error::{line}", file=sys.stderr)
    sys.exit(1 if wrong and "--check" in sys.argv else 0)
