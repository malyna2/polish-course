# polish-course

Polish course for Ukrainians living in Poland, everyday situations, from survival basics to A2. Prose is Ukrainian; Polish phrases come with a Cyrillic pronunciation (stress marked with a combining acute, ł written as ў) and a Ukrainian meaning.

- Lessons: `lessons/NNN-slug.md`; the slug after the number is the URL, so links are `[Урок 8](#supermarket)`. Titles: `# Урок N: …`, `# Рівень N: …`, `# Додаток: …`. Sidebar sections come from `LEVEL_RANGES` in `build_site.py`.
- Lesson shape: intro (what you can do after it) · Ключові фрази · Що вам можуть сказати · Діалог · Граматика на хвилинку · Вправи with answers in `<details>`/`<summary>` on their own lines (the only raw HTML the reader passes through).
- After any edit: `python3 build_site.py && python3 check_links.py`, and commit the regenerated `site/content.js` and `course.md`.
- Lesson numbers run continuously across levels; renumbering means updating the home page plan, the level pages and the study plan.
- The reader (`site/app.js`) is the .NET Handbook reader running with one Ukrainian edition; the language toggle is hidden and sync is off.
