#!/usr/bin/env python3
"""Every in-course link `[text](#slug)` must point at a lesson's slug (its file name
without the number). Details tags must sit on their own lines (the reader passes
only those through as HTML)."""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(ROOT, "lessons", "[0-9]*.md")))
slugs = {re.match(r"^\d+-(.+)\.md$", os.path.basename(f)).group(1) for f in files}
errors = []
for f in files:
    text = open(f, encoding="utf-8").read()
    for target in re.findall(r"\]\(#([^)\s]+)\)", text):
        if target not in slugs:
            errors.append("%s: unknown link #%s" % (os.path.basename(f), target))
    for line in text.splitlines():
        if re.search(r"</?(details|summary)", line) and not re.match(r"^\s*(<details>|</details>|<summary>.*</summary>)\s*$", line):
            errors.append("%s: details/summary tag not on its own line: %s" % (os.path.basename(f), line))
    if text.count("<details>") != text.count("</details>"):
        errors.append("%s: unbalanced <details>" % os.path.basename(f))
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("Links OK: %d pages" % len(files))
