#!/usr/bin/env python3
"""Build the course from lessons/*.md into site/content.js (window.BOOK) and course.md.

Adapted from the .NET Handbook build. One edition only: Ukrainian explanations
with Polish phrases.

- Files are `lessons/NNN-slug.md`, ordered by numeric prefix. The URL slug is the
  part of the file name after the number (`205-gas-station.md` -> `#/gas-station`),
  so renaming a heading never breaks a link.
- `# Урок N: Назва` is a lesson, `# Рівень N: Назва` a level page, `# Додаток: Назва`
  an appendix. The sidebar section comes from LEVEL_RANGES.
- The study-time line under each H1 is regenerated on every build.
- Files starting with "_" are ignored.
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "lessons")
OUT_JS = os.path.join(ROOT, "site", "content.js")
OUT_MD = os.path.join(ROOT, "course.md")

LEVEL_RANGES = [
    (0, 99, "__home__"),
    (100, 199, "Рівень 0 · Ультрабаза"),
    (200, 299, "Рівень 1 · A1: щоденні ситуації"),
    (300, 399, "Рівень 2 · A2: вільніше в побуті"),
    (900, 999, "Додатки"),
]
WORDS_PER_MIN = 60  # phrases are read aloud and repeated, not skimmed


def level_for(num):
    for lo, hi, label in LEVEL_RANGES:
        if lo <= num <= hi:
            return label
    raise SystemExit("No level for file number %d: add a range to LEVEL_RANGES" % num)


def with_study_time(md, is_home):
    lines = [ln for ln in md.split("\n") if not ln.startswith("_⏱")]
    if is_home:
        return "\n".join(lines)
    words = sum(len(ln.split()) for ln in lines)
    mins = max(10, int(round(words / WORDS_PER_MIN / 5.0)) * 5)
    label = "%d хв" % mins if mins < 60 else ("%d год" % (mins // 60)) + (" %d хв" % (mins % 60) if mins % 60 else "")
    rt = "_⏱️ Орієнтовний час читання: ~%s · %d слів (з повторенням уголос)_" % (label, words)
    for i, ln in enumerate(lines):
        if re.match(r"^#\s+", ln):
            rest = lines[i + 1:]
            while rest and not rest[0].strip():
                rest.pop(0)
            return "\n".join(lines[:i + 1] + ["", rt, ""] + rest)
    raise SystemExit("A lesson has no H1 heading")


def build():
    entries = []
    for path in glob.glob(os.path.join(SRC, "*.md")):
        stem = os.path.basename(path)[:-3]
        m = re.match(r"^(\d+)-(.+)$", stem)
        if stem.startswith("_") or not m:
            continue
        entries.append((int(m.group(1)), stem, m.group(2), path))
    entries.sort()

    book, seen = [], set()
    for num, stem, slug, path in entries:
        if slug in seen:
            raise SystemExit("Duplicate slug: " + slug)
        seen.add(slug)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        is_home = num < 100
        md = with_study_time(raw, is_home)
        title = re.search(r"^#\s+(.+)$", md, re.MULTILINE).group(1).strip()
        part, group, nav, label = level_for(num), "book", title, ""
        m = re.match(r"^Урок\s+(\d+):\s*(.+)$", title)
        if m:
            label, nav = m.group(1), m.group(2)
        elif title.startswith("Додаток:"):
            label, nav = "Дод.", title[len("Додаток:"):].strip()
        if is_home:
            nav, group = "Про курс і план", "home"
        book.append({"id": stem, "slug": slug, "title": title, "nav": nav,
                     "part": part, "group": group, "num": label, "md": md})

    with open(OUT_JS, "w", encoding="utf-8") as f:
        f.write("window.BOOK = ")
        json.dump(book, f, ensure_ascii=False)
        f.write(";\nwindow.ALIASES = {};\n")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n\n---\n\n".join(c["md"] for c in book) + "\n")
    print("Wrote site/content.js: %d pages, %d KB" % (len(book), os.path.getsize(OUT_JS) // 1024))


if __name__ == "__main__":
    build()
