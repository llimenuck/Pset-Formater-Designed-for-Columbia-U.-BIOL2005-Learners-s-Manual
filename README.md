# Learner's Manual Navigator

A study companion for problem-set PDFs. It was built for *A Learner's Manual: Problems in Biochemistry, Genetics, & Molecular Biology* (26th ed., 2026), used in Columbia's Intro Bio (UN2005), and works with other PDFs that have a similar layout.

- Jump to any problem set or problem (type `7-11`, `3R-2`, …)
- The problem pages and that problem's answer from the key sit side by side
- Answers start hidden under an index card you slide down a bit at a time, or show all at once
- Open or close the answer panel (button or **H**)
- Search problem text, mark problems done, flag them for review
- Starred exam problems are shown in red
- Works with other PDFs: problems numbered like `3-12`, `4.7`, `3R-2` or `5.` are found automatically, the answer key at the back is detected, and if there is no key the answer side is left blank
- Keyboard: ← → to move between problems, Space to peek, A to show all, D to mark done, H to toggle answers, / to search

## Using it

Open `index.html` in a browser (or serve it with GitHub Pages) and choose a PDF. The PDF is read in the browser and never uploaded. It is kept in IndexedDB so it reopens on the next visit.

- **The 2026 Learner's Manual** is recognized and uses a checked, built-in index (`src/idx.js`).
- **Any other PDF** is indexed when it opens: the app reads the text positions with pdf.js, finds numbered problems at the left margin, groups them into sets (by the number prefix, or by headings like "Chapter 2" / "Problem Set 3"), and finds where the answer key starts by trying each page and keeping the split where the most problems line up with an answer. If the guess is wrong, set the key's start page (or "No answer key") under **This document** in the sidebar.

Limits: scanned PDFs (images without text) can't be indexed, and answers placed right after each question (rather than in a key at the back) aren't detected.

No PDFs are in this repo; you need your own copy.

## Layout

- `index.html` – the built app (single file; loads pdf.js 3.11.174 from cdnjs)
- `src/app.html` – app template, including the in-browser problem and answer-key detection
- `src/idx.js` – generated index: problem → page/position in the problems and the key
- `tools/build_index.py` – builds `src/idx.js` from the PDF's word positions
- `tools/build_page.py` – injects the index into the template to write `index.html`

## Rebuilding for a new edition

```sh
pdftotext -bbox Learners_Manual_2026.pdf bbox.html   # poppler-utils
python3 tools/build_index.py bbox.html
python3 tools/build_page.py
```

The page ranges for each set (`QS`, `KS`) and the page offset (`OFF` in `src/app.html`) are set by hand from the table of contents, so check them against a new edition.
