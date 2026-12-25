<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: The Idea of the Holy, by Rudolf Otto, 1923" width="260">
</p>

<h1 align="center">The Idea of the Holy</h1>

<p align="center">
  <em>An Inquiry into the Non-Rational Factor in the Idea of the Divine and its Relation to the Rational,<br>
  by Rudolf Otto, translated by John W. Harvey · third impression, revised with additions (1925)</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/the-idea-of-the-holy/releases/latest/download/The.Idea.of.the.Holy.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/the-idea-of-the-holy/releases/latest/download/The.Idea.of.the.Holy.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/the-idea-of-the-holy/releases/latest/download/The.Idea.of.the.Holy.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/ideaofholy0000rudo_t8y9/ideaofholy0000rudo_t8y9.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/the-idea-of-the-holy/releases">All releases</a>
</p>

---

*The Idea of the Holy* is Rudolf Otto's *Das Heilige* (1917), the book that gave the study of religion the word
*numinous*. Otto argues that at the heart of religion is something no concept captures: the experience of the
*mysterium tremendum et fascinans*, a mystery that makes the creature tremble and yet draws it in. He traces it from
the "daemonic dread" of primitive religion through the Old and New Testaments, Luther and the mystics to Indian
religion, and asks how it comes to be joined with the rational and moral ideas of God. John W. Harvey's translation
appeared in 1923; this Anamnesis Edition rebuilds its third impression of 1925, which Harvey revised, from a scan, so
you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/the-idea-of-the-holy/releases/latest/download/The.Idea.of.the.Holy.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: the notes pop up, and every page number in the index is a link. |
| [**PDF**](https://github.com/djstout/the-idea-of-the-holy/releases/latest/download/The.Idea.of.the.Holy.pdf) | For a computer, or for printing: 286 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/the-idea-of-the-holy/releases/latest/download/The.Idea.of.the.Holy.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/ideaofholy0000rudo_t8y9/ideaofholy0000rudo_t8y9.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/ideaofholy0000rudo_t8y9).

## Why this edition

The translation in print is Harvey's second edition of 1950, reset with new appendixes and still in copyright. The
1923 translation and its 1925 revision are in the public domain in the United States, but they are not on Project
Gutenberg, Standard Ebooks or Wikisource: there are only scans and their raw OCR, with no italics, the notes run into
the text, and the Greek, German, Latin and Sanskrit garbled.

Otto's argument lives in its foreign words. A reader needs the italics that mark them, the Greek and the Sanskrit
with their accents, the notes, and the page numbers the literature cites.

## What the edition adds

- **Notes that pop up.** All 108, linked both ways and numbered through each chapter (the book numbers them afresh
  on each page). Each gives the page it is printed on, and verse quoted in a note is set line by line.
- **The index, linked.** All 366 of its page numbers are links to their pages.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye: Otto's emphasis, titles, and the German, Latin and Sanskrit of *mysterium tremendum*,
  *Ahndung* and *Ātman*.
- **The Greek and the Sanskrit.** None of the readings could read the Greek; it was set from the scan, accents and
  breathings included, and so were the marks of the Sanskrit.
- **The book's structure.** The Foreword, the Translator's Preface and Note, twenty-one chapters and twelve
  appendixes, the section heads and the Bhagavad-Gītā's numbered verses, each checked against the printed Contents.
- **The 1925 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers,
  and the index and the book's cross-references match them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by five free readings: the Internet Archive's OCR of this copy
and of three other scanned copies printed from the same plates, and Apple Vision. Where they differ, the reading most
of them share was taken, and every place that did not settle it was checked on the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py), each checked against the scan:
  misreadings all the readings shared (the Greek, the Sanskrit, German umlauts, the capitals of chapter openings,
  quotation marks and note figures) and the book's one obvious misprint, *absoluté* (p. 96). It is listed in
  [`proofreading/book-errors.md`](proofreading/book-errors.md) with the word as printed. Otto's and Harvey's
  spellings, *aweful* among them, are kept.
- Paragraphs, notes, quotations and verse were laid out from the position and size of every printed line, and the
  doubtful places checked on the scan.
- The index was read from the scan and every page number checked against the text.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/the-idea-of-the-holy/issues) with the page number, what the edition says,
and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG and the scan's page images (see `scripts/read_scan.py`).

```sh
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # the notes, tied to their marks
python3 scripts/find_italics.py  # the italics, from the slant of each word
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/The Idea of the Holy.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover
scripts/
  read_scan.py         the Apple Vision reading of every page
  reconcile.py         the five readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, small type, verse and notes, from the position of each line
  notes.py             ties each note to its mark
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics (italics_mark.py records each check)
  index_draft.py       a first reading of the index (index_check.py checks the finished one against the text)
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the readings, the settled text, the index as read, the italics, the book's own mistakes, and the
                 note on the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States only.** The translation was published in 1923 and
revised in 1925; both are free in the United States. Elsewhere they are not yet: Otto died in 1937, but his
translator, John Wilfred Harvey, lived until 1967, so in the UK, the EU and other countries that count seventy years
from the translator's death, the translation stays in copyright until the end of 2037. If you are outside the US,
check your own country's rules before downloading or sharing it.

The scan comes from the [Internet Archive](https://archive.org/details/ideaofholy0000rudo_t8y9).
