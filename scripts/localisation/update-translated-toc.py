#!/usr/bin/env python3
"""Rebuild the table of contents of a translated book from the English one.

The French and Spanish menus follow the structure of `content/en/_toc.yml`, but list only
pages that are translated. Placeholder pages (create-placeholder-pages.py) are left out. If a
page isn't translated but pages below it are, those pages move up a level.

Translated pages that the translated menu lists but the English menu doesn't (for example
About/about_1.md) stay in their part.

Captions ("Modules", "Exercices", ...) are taken from the current translated menu: a part keeps
its translated caption if it contains the same pages as the English part. New parts get the
English caption, which can then be translated in the file.

usage: python scripts/localisation/update-translated-toc.py --lang fr [--content-root content]
"""

from pathlib import Path
import argparse
import re
import sys


PLACEHOLDER = "translation_placeholder: true"
CAPTION = re.compile(r"^(\s*)- caption:\s*(.+?)\s*$")
FILE = re.compile(r"^(\s*)- file:\s*(\S+)\s*$")
NUMBERED = re.compile(r"^\s*numbered:\s*(\S+)\s*$")

HEADER = """# Table of contents
# Generated from content/en/_toc.yml by scripts/localisation/update-translated-toc.py.
# Only translated pages are listed. Captions can be translated here; they are kept.

format: jb-book
root: {root}
options:  # The options key will be applied to all chapters, but not sub-sections
parts:
"""


def parse(path: Path):
    """Return [(caption, numbered, [(file, [children...])])] from a jb-book _toc.yml."""
    parts = []
    stack = []  # (indent, children list)
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := CAPTION.match(line):
            parts.append([m.group(2), None, []])
            stack = [(-1, parts[-1][2])]
        elif (m := NUMBERED.match(line)) and parts:
            parts[-1][1] = m.group(1)
        elif (m := FILE.match(line)) and parts:
            indent = len(m.group(1))
            while stack[-1][0] >= indent:
                stack.pop()
            entry = (m.group(2), [])
            stack[-1][1].append(entry)
            stack.append((indent, entry[1]))
    return parts


def files(entries):
    for name, children in entries:
        yield name
        yield from files(children)


class Toc:
    def __init__(self, content_root: Path, lang: str):
        self.content_root = content_root
        self.lang = lang
        self.en_toc = content_root / "en" / "_toc.yml"
        self.toc = content_root / lang / f"{lang}_toc.yml"
        self.moved_up = []
        self.kept = []

    def translated(self, name: str) -> str:
        """Module_2/en_qgis_basemap.md -> Module_2/fr_qgis_basemap.md"""
        if not name.endswith(".md"):
            name += ".md"
        folder, _, page = name.rpartition("/")
        page = page[len("en_"):] if page.startswith("en_") else page
        return f"{folder}/{self.lang}_{page}" if folder else f"{self.lang}_{page}"

    def status(self, name: str):
        page = self.content_root / self.lang / name
        if not page.exists():
            return None
        text = page.read_text(encoding="utf-8")
        return "placeholder" if text.startswith("---") and PLACEHOLDER in text.split("\n---", 1)[0] else "translated"

    def entries(self, en_entries):
        result = []
        for name, children in en_entries:
            name = self.translated(name)
            kept = self.entries(children)
            if self.status(name) == "translated":
                result.append((name, kept))
            else:
                # A translated page below one that isn't translated moves up a level.
                if kept:
                    self.moved_up.append(name)
                result.extend(kept)
        return result

    def build(self) -> str:
        old = {}
        if self.toc.exists():
            for caption, _, entries in parse(self.toc):
                for name in files(entries):
                    old.setdefault(name, caption)

        parts = []
        for caption, numbered, en_entries in parse(self.en_toc):
            entries = self.entries(en_entries)
            if not entries:
                continue
            names = list(files(entries))
            captions = [old[n] for n in names if n in old]
            caption = max(set(captions), key=captions.count) if captions else caption
            parts.append((caption, numbered, entries))

        # Translated pages that only the translated menu lists (no English page of that name)
        # stay in their part.
        listed = {n for _, _, entries in parts for n in files(entries)}
        for name, caption in old.items():
            if name not in listed and self.status(name) == "translated":
                part = next((p for p in parts if p[0] == caption), None)
                if part is None:
                    part = (caption, None, [])
                    parts.append(part)
                part[2].append((name, []))
                self.kept.append(name)

        out = [HEADER.format(root=f"{self.lang}_intro.md")]
        for caption, numbered, entries in parts:
            out.append(f"  - caption: {caption}\n")
            if numbered:
                out.append(f"    numbered: {numbered}\n")
            out.append("    chapters:\n")
            out.extend(self.lines(entries, 6))
        return "".join(out)

    def lines(self, entries, indent):
        for name, children in entries:
            yield f"{' ' * indent}- file: {name}\n"
            if children:
                yield f"{' ' * (indent + 2)}sections:\n"
                yield from self.lines(children, indent + 4)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--lang", required=True, help="Target language code, for example fr or es.")
    parser.add_argument("--content-root", default="content", help="Content root folder. Default: content")
    args = parser.parse_args()

    toc = Toc(Path(args.content_root), args.lang)
    if not toc.toc.parent.exists():
        print(f"Translated content folder does not exist: {toc.toc.parent}", file=sys.stderr)
        return 1

    before = set(files(e for _, _, part in parse(toc.toc) for e in part)) if toc.toc.exists() else set()
    text = toc.build()
    after = {m.group(2) for m in map(FILE.match, text.splitlines()) if m}

    changed = not toc.toc.exists() or toc.toc.read_text(encoding="utf-8") != text
    if changed:
        toc.toc.write_text(text, encoding="utf-8", newline="\n")
    print(f"Updated {toc.toc.as_posix()}: {'yes' if changed else 'no changes'}")
    print(f"Pages in the menu: {len(after)}")
    for label, pages in (("Added", after - before), ("Removed", before - after)):
        print(f"{label}: {len(pages)}")
        for page in sorted(pages):
            print(f"  {page}")
    if toc.kept:
        print(f"Kept, although the English menu has no page of that name: {len(toc.kept)}")
        for page in toc.kept:
            print(f"  {page}")
    if toc.moved_up:
        print(f"Not translated, so the pages below them moved up a level: {len(toc.moved_up)}")
        for page in toc.moved_up:
            print(f"  {page}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
