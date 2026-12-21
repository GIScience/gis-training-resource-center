"""Put translated QGIS UI labels back into translated markdown pages.

Inline code spans (`...`) are locked placeholders in the Okapi/Crowdin
pipeline, so pages merged back from Crowdin keep the English UI labels
(`Layer`, `OK`, `Add Vector Layer`). This script replaces those spans with the
translated labels from localisation/terminology/ui_terms.csv.

Only inline code spans whose whole content matches an English term exactly are
replaced. Fenced code blocks and YAML front matter are left alone.

Usage:
    python scripts/localisation/apply_ui_terms.py --lang es [--check] [PATH ...]

PATH defaults to content/<lang>. --check reports what would change without
writing. The terms file has one column per language (en, es, fr, ...); empty
cells are skipped.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TERMS = ROOT / "localisation" / "terminology" / "ui_terms.csv"

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
# a single-backtick inline code span: `...` (no backticks or line breaks inside)
SPAN = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")


def load_terms(lang, path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if rows and lang not in rows[0]:
        print(f"No column '{lang}' in {path}: no UI labels to apply.")
        return {}
    terms = {}
    for r in rows:
        en, tr = r["en"].strip(), (r.get(lang) or "").strip()
        if en and tr and en != tr:
            terms[en.strip("`")] = tr.strip("`")
    return terms


def apply(text, terms):
    out, n, in_fence, fence = [], 0, False, ""
    lines = text.split("\n")
    i = 0
    # skip YAML front matter
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                out.extend(lines[: j + 1])
                i = j + 1
                break
    for line in lines[i:]:
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if not in_fence:
                in_fence, fence = True, mark[0] * 3
            elif mark.startswith(fence):
                in_fence = False
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue

        def sub(mm):
            nonlocal n
            t = terms.get(mm.group(1))
            if t is None:
                return mm.group(0)
            n += 1
            return f"`{t}`"

        out.append(SPAN.sub(sub, line))
    return "\n".join(out), n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", required=True)
    ap.add_argument("--terms", default=str(TERMS))
    ap.add_argument("--check", action="store_true", help="report only, do not write")
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args()
    if a.lang == "en":
        sys.exit("Refusing to rewrite the English source pages.")
    terms = load_terms(a.lang, a.terms)
    if not terms:
        print(f"No UI labels for '{a.lang}'; nothing to do.")
        return
    paths = [Path(p) for p in a.paths] or [ROOT / "content" / a.lang]
    files = [f for p in paths if p.exists() for f in (sorted(p.rglob("*.md")) if p.is_dir() else [p])]
    total = changed = 0
    for f in files:
        raw = f.read_bytes().decode("utf-8")
        new, n = apply(raw, terms)
        if n:
            total += n
            changed += 1
            print(f"{n:4d}  {f.relative_to(ROOT) if f.is_relative_to(ROOT) else f}")
            if not a.check:
                f.write_bytes(new.encode("utf-8"))
    verb = "would replace" if a.check else "replaced"
    print(f"{verb} {total} labels in {changed} of {len(files)} files ({len(terms)} terms for '{a.lang}')")


if __name__ == "__main__":
    main()
