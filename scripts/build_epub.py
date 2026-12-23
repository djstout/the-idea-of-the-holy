#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Process and Reality* (Alfred North Whitehead; Macmillan, New York, 1929).

    python3 scripts/build_epub.py      # writes build/Process and Reality.epub

Sources, all made from free readings of the scan and settled on the scan itself (docs/plan.md):
  proofreading/text-final.md   the text, page by page: headings, paragraphs, small type, notes, italics
                               (scripts/layout.py, notes.py, find_italics.py)
  proofreading/abstracts.md    the Abstract at the head of each Part
  proofreading/index.md        the two indexes, line by line (scripts/index_fix.py)
  artwork/figures/             Diagrams I and II (scripts/figures.py)

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDF. The printed page is N - 14 from the Part I
title (scan 15, p. 1) to the Corrigenda (scan 561, p. 547); the title, preface and contents (scans 5-14) are
pp. iii-xii.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
ABSTRACTS = ROOT / "proofreading" / "abstracts.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
FIGURE_DIR = ROOT / "artwork" / "figures"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
OUT = ROOT / "build" / "Process and Reality.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/process-and-reality/1929"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/process-and-reality"
SCAN = "https://archive.org/details/processrealityes00whit_1"

ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"]


def page_label(pdf):
    if 5 <= pdf <= 14:
        return ROMAN[pdf - 3]
    if 15 <= pdf <= 547 or 551 <= pdf <= 561:
        return str(pdf - 14)
    return None


PART_TITLES = {"I": "The Speculative Scheme", "II": "Discussions and Applications", "III": "The Theory of Prehensions",
               "IV": "The Theory of Extension", "V": "Final Interpretation"}

# The Contents as printed (pp. xi-xii): Part, chapter (None: the Abstract), title, page. The build checks the
# headings of the text against it.
CONTENTS = [
    ("I", None, "Abstract", 3), ("I", "I", "Speculative Philosophy", 4), ("I", "II", "The Categoreal Scheme", 27),
    ("I", "III", "Some Derivative Notions", 46),
    ("II", None, "Abstract", 57), ("II", "I", "Fact and Form", 62), ("II", "II", "The Extensive Continuum", 95),
    ("II", "III", "The Order of Nature", 127), ("II", "IV", "Organisms and Environment", 168),
    ("II", "V", "Locke and Hume", 198), ("II", "VI", "From Descartes to Kant", 218),
    ("II", "VII", "The Subjectivist Principle", 238), ("II", "VIII", "Symbolic Reference", 255),
    ("II", "IX", "Propositions", 280), ("II", "X", "Process", 317),
    ("III", None, "Abstract", 331), ("III", "I", "Feelings", 334), ("III", "II", "The Primary Feelings", 361),
    ("III", "III", "The Transmission of Feelings", 373), ("III", "IV", "Propositions and Feelings", 391),
    ("III", "V", "The Higher Phases of Experience", 406),
    ("IV", None, "Abstract", 431), ("IV", "I", "Coordinate Division", 433), ("IV", "II", "Extensive Connection", 449),
    ("IV", "III", "Flat Loci", 460), ("IV", "IV", "Strains", 472), ("IV", "V", "Measurement", 491),
    ("V", None, "Abstract", 511), ("V", "I", "The Ideal Opposites", 512), ("V", "II", "God and the World", 519),
]

# where the chapter's own head differs from the Contents (proofreading/book-errors.md): the head is kept
HEADS_DIFFER = {("II", "IX"): "The Propositions", ("III", "I"): "The Theory of Feelings"}

VERSE_PAGES = {160, 183, 332, 530}       # the small type on these pages is verse, a line to a line
SIGNATURE_PAGE = 12                      # the Preface's sign-off
FIGURE_ALT = {
    "diagrams-1": "Diagrams I: six pairs of regions A and B, drawn as circles: (i) and (iii) B inside A, touching it "
                  "in (i) at one point and in (iii) along an arc; (ii) A and B sharing a boundary arc within a larger "
                  "circle; (iv) A and B overlapping; (v) and (vi) A and B touching from outside.",
    "diagrams-2": "Diagrams II: regions A and B that are not connected but are mediately connected by a region C: "
                  "(i) C touching both A and B; (ii) C overlapping both; (iii) A and B inside a larger circle C.",
}

CORRIGENDA = (   # p. 547, as printed: an addition of the author's, not a list of misprints
    '<p class="first"><i>Page {459}</i>—An explanatory paragraph is required at the end of this chapter to make '
    "clear the principle that a certain determinate boundedness is required for the notion of a region—<i>i.e.,</i> "
    "for the notion of an extensive standpoint in the real potentiality for actualization. The inside of a region, its "
    "volume, has a complete boundedness denied to the extensive potentiality external to it. The boundedness applies "
    "both to the spatial and the temporal aspects of extension. Wherever there is ambiguity as to the contrast of "
    "boundedness between inside and outside, there is no proper region. In the next chapter all the ovals, members of "
    "one ovate class, preserve this property of boundedness, in the same sense for each of the ovals. Thus in the case "
    "of Elliptic Geometry (page {504}) no oval can include half a straight line. On page {463}, <i>Condition vii</i> "
    "has been expressed carelessly, so as to apply only to the case of infinite spatiality, <i>i.e.,</i> to Euclidean "
    "and Hyperbolic Geometry.</p>")


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def typeset(s, refs=None):
    """Escape, then italics (*...*), page markers and note references ([^n])."""
    s = re.sub(r"\*(?=\d+\.\d)", "\x10", s)             # a star before a number is printed: *110.643
    if s.count("*") % 2:
        sys.exit(f"unbalanced italics: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = s.replace("\x10", "*")
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    s = re.sub(r"\[\^(\d+)\]", (lambda m: refs(int(m.group(1)))) if refs else (lambda m: ""), s)
    return s


def opening_caps(t, refs=None):
    """A chapter's or section's first word, which the book sets in small capitals: THIS course."""
    m = re.match(r"((?:\x03[^\x04]*\x04)*[‘“(]?)([A-Za-z][a-z’]*)(?![A-Za-z])", t)
    if not m:
        return typeset(t, refs)
    return typeset(m.group(1)) + f'<span class="sc">{html.escape(m.group(2))}</span>' + \
        (" " if t[m.end():m.end() + 1] == " " else "") + typeset(t[m.end():], refs)


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, part=None, number=None, title=""):
        self.kind, self.first, self.part, self.number, self.title = kind, first, part, number, title
        self.blocks = []          # [kind, text] or [kind, [lines]]
        self.notes = {}           # n: (text, pdf)
        if kind == "chapter":
            self.file = f"part{part.lower()}-ch{number.lower()}.xhtml"
        elif kind in ("part", "abstract"):
            self.file = f"part{part.lower()}{'-abstract' if kind == 'abstract' else ''}.xhtml"
        else:
            self.file = f"{kind}.xhtml"


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def sections_from_text(pages, words):
    secs = []
    sec = None
    pending = []                  # page labels not yet placed
    part = None

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    for pdf in sorted(pages):
        label = page_label(pdf)
        lines = pages[pdf]
        if lines and lines[0] == "{abstract}":
            lines = lines[1:]     # the Abstract's page: its marker goes in the Abstract (abstract_doc)
        elif label:
            pending.append(label)
        for line in lines:
            if line.startswith("# Part "):
                m = re.match(r"# Part ([IVX]+): (.+)", line)
                part = m.group(1)
                if m.group(2) != PART_TITLES[part]:
                    sys.exit(f"Part {part}: {m.group(2)!r} is not the Contents' {PART_TITLES[part]!r}")
                sec = Section("part", pdf, part, title=m.group(2))
                sec.marks = mark()
                secs.append(sec)
                secs.append(Section("abstract", pdf + 2, part, title="Abstract"))
                continue
            if line == "## Preface":
                sec = Section("preface", pdf, title="Preface")
                sec.marks = mark()
                secs.append(sec)
                continue
            m = re.match(r"## Chapter ([IVX]+): (.+)", line)
            if m:
                sec = Section("chapter", pdf, part, m.group(1), m.group(2))
                sec.marks = mark()
                secs.append(sec)
                continue
            m = re.match(r"### Section ([IVX]+)(?:: (.+))?$", line)
            if m:
                sec.blocks.append(["section", mark() + f"Section {m.group(1)}", m.group(2)])
                continue
            m = re.match(r"\{figure ([\w-]+)\}", line)
            if m:
                sec.blocks.append(["figure", m.group(1), mark()])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                n = int(m.group(1))
                if n in sec.notes:
                    sys.exit(f"{sec.title}: note {n} twice")
                sec.notes[n] = (m.group(2), pdf)
                continue
            small = line.startswith("> ")
            if small:
                line = line[2:]
            if line.startswith("+ "):
                prev = next((b for b in reversed(sec.blocks) if b[0] in ("p", "small")), None)
                if prev is None or sec.blocks[-1] is not prev and sec.blocks[-1][0] != "figure":
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if small and pdf == SIGNATURE_PAGE:
                sec.blocks.append(["signature", mark()])
                continue
            if small and pdf in VERSE_PAGES:
                if sec.blocks and sec.blocks[-1][0] == "verse" and sec.blocks[-1][2] == pdf:
                    sec.blocks[-1][1].append(mark() + line)
                else:
                    sec.blocks.append(["verse", [mark() + line], pdf])
                continue
            sec.blocks.append(["small" if small else "p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks=""):
    return (f'<div class="chapter-header">' + (f'<p class="chapter-kicker">{marks}{kicker}</p>' if kicker else "")
            + f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
            + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>')


class Notes:
    """A chapter's notes: the book numbers them through the chapter, and so does this edition."""

    def __init__(self, notes):
        self.notes, self.used = notes, []

    def ref(self, n):
        if n not in self.notes:
            sys.exit(f"reference {n} but no such note")
        if n in self.used:
            sys.exit(f"note {n} referred to twice")
        self.used.append(n)
        return (f'<a class="fn-ref" id="fnref-{n}" href="#fn-{n}" epub:type="noteref" role="doc-noteref">'
                f'<sup>{n}</sup></a>')

    def html(self):
        missing = sorted(set(self.notes) - set(self.used))
        if missing:
            sys.exit(f"notes without a reference: {missing}")
        if self.used != sorted(self.used) or self.used != list(range(1, len(self.used) + 1)):
            sys.exit(f"notes out of order: {self.used}")
        if not self.used:
            return ""
        rows = []
        for n in self.used:
            t, pdf = self.notes[n]
            rows.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{n}"><p>'
                        f'<a class="fn-back" href="#fnref-{n}" title="Back to the text">{n}</a> {typeset(t)} '
                        f'<span class="fn-page">(p. {page_label(pdf)})</span></p></aside>')
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                '<h2 class="footnotes-heading">Notes</h2>' + "\n".join(rows) + "</section>")


def figure_html(name, marks):
    path = FIGURE_DIR / f"{name}.jpg"
    w, h = Image.open(path).size
    # the scan's own title, DIAGRAMS I, is in the picture
    return (f'<div class="figure"><p class="figure-img">{marks}<img src="images/{name}.jpg" width="{w}" height="{h}" '
            f'alt="{html.escape(FIGURE_ALT[name])}"/></p></div>')


def body_html(sec, notes):
    out = []
    opening = sec.kind == "chapter"
    for b in sec.blocks:
        kind = b[0]
        if kind == "section":
            out.append(f'<h2 class="section-number">{typeset(b[1])}</h2>')
            if b[2]:
                out.append(f'<p class="section-title">{typeset(b[2])}</p>')
            opening = True
        elif kind == "p" and re.fullmatch(r"(\x03[^\x04]*\x04)*(\([a-z]\) )?\*[^*]+\*", b[1]):
            # the italic heads: The Category of the Ultimate, ... (Part I, ch. II); (a) The Non-Abstractive Group, ...
            out.append(f'<h3 class="subheading">{typeset(re.sub(r"\*([^*]+)\*", r"<\1>", b[1])).replace("&lt;", "<i>", 1).replace("&gt;", "</i>", 1)}</h3>')
            opening = False
        elif kind == "p":
            if opening:
                out.append(f'<p class="first">{opening_caps(b[1], notes.ref)}</p>')
                opening = False
            else:
                out.append(f"<p>{typeset(b[1], notes.ref)}</p>")
        elif kind == "small":
            out.append(f'<p class="small-print">{typeset(b[1], notes.ref)}</p>')
        elif kind == "verse":
            out.append('<div class="poem">' + "".join(f'<p class="line">{typeset(l, notes.ref)}</p>' for l in b[1])
                       + "</div>")
        elif kind == "signature":
            out.append(f'<div class="signature"><p>{typeset(b[1])}A. N. W.</p></div>'
                       '<p class="first">Harvard University<br/>January, 1929</p>')
        elif kind == "figure":
            out.append(figure_html(b[1], typeset(b[2])))
    return out


def chapter_doc(sec):
    notes = Notes(sec.notes)
    if sec.kind == "chapter":
        head = header(typeset(sec.title), f"Chapter {sec.number}", typeset(sec.marks))
    else:
        head = header(typeset(sec.title), marks=typeset(sec.marks))
    body = body_html(sec, notes)
    title = f"Chapter {sec.number}: {sec.title}" if sec.kind == "chapter" else sec.title
    return page_doc(title, head + "\n".join(body) + notes.html())


def part_doc(sec):
    return page_doc(f"Part {sec.part}: {sec.title}",
                    f'<div class="part-header solo"><p class="part-number">{typeset(sec.marks)}Part {sec.part}</p>'
                    f'<h1 class="part-title">{sec.title}</h1></div>')


def letters(s):
    """s in lower-case letters only, with where each letter came from."""
    out, where = [], []
    for i, c in enumerate(s):
        if c.isalpha():
            out.append(c.lower())
            where.append(i)
    return "".join(out), where


def abstracts():
    """{Part: [(chapter heading, [(numeral, text)])]} from abstracts.md, in order of the Parts."""
    parts = re.split(r"^ABSTRACT\n", ABSTRACTS.read_text(encoding="utf-8"), flags=re.M)[1:]
    out = {}
    for part, body in zip(PART_TITLES, parts):
        chapters = []
        for line in body.strip().splitlines():
            m = re.match(r"## Chapter ([IVX]+)\. (.+)", line)
            if m:
                chapters.append((m.group(1), m.group(2), []))
                continue
            m = re.match(r"([IVX]+)\. (.+)", line)
            if not m:
                sys.exit(f"abstracts.md: {line[:60]!r}")
            chapters[-1][2].append((m.group(1), m.group(2)))
        out[part] = chapters
    return out


def abstract_doc(sec, chapters, raw, pages_of):
    """A Part's Abstract. Its page markers go where each page begins, found from the page's first words."""
    rows = []                          # [html prefix, text] so the markers can go into the text
    for num, title, items in chapters:
        rows.append(["h", f"Chapter {num}. {title}"])
        for k, (n, t) in enumerate(items):
            rows.append(["s", n, t])
    flat = "\x00".join(r[-1] for r in rows)
    norm, where = letters(flat)
    inserts = []
    for p in pages_of:
        label = page_label(p)
        if p == pages_of[0]:
            inserts.append((0, label))
            continue
        lines = [l for l in raw[p].splitlines() if l.strip()]
        found = None
        for l in lines[:6]:
            key = letters(re.sub(r"^[IVX]+\.\s*", "", l))[0][:24]       # the section's numeral is set apart
            if len(key) >= 12 and norm.count(key) == 1:
                found = where[norm.index(key)]
                while found and flat[found - 1] in "‘“(":
                    found -= 1
                break
        if found is None:
            sys.exit(f"Abstract of Part {sec.part}: can't find where page {p} begins")
        inserts.append((found, label))
    for pos, label in sorted(inserts, reverse=True):
        flat = flat[:pos] + f"{PB_OPEN}{label}{PB_CLOSE}" + flat[pos:]
    texts = flat.split("\x00")
    body = []
    for r, t in zip(rows, texts):
        if r[0] == "h":
            body.append(f'<h2 class="abstract-chapter">{typeset(t)}</h2>')
        else:
            pre = re.match(r"(\x03[^\x04]*\x04)*", t).group()
            body.append(f'<p class="abstract-section">{typeset(pre)}<span class="abstract-num">{r[1]}.</span> '
                        f'{typeset(t[len(pre):])}</p>')
    head = ('<div class="chapter-header"><p class="chapter-kicker">Part ' + sec.part + "</p>"
            '<h1 class="chapter-title"><i>Abstract</i></h1>'
            '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>')
    return page_doc(f"Part {sec.part}: Abstract", head + "\n".join(body))


def index_entries():
    """The two indexes: [(index title, [(scan page the entry begins on, heading and references)])]. A line that
    begins with a figure, a small roman numeral or a lower-case letter carries on the entry above."""
    words = (set(), set())
    out = []
    page = None
    for line in INDEX_MD.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        m = re.match(r"<!-- Page (\d+) -->", s)
        if m:
            page = int(m.group(1))
            continue
        if s.startswith("# "):
            out.append((s[2:], []))
            continue
        entries = out[-1][1]
        if entries and (re.match(r"^[\divx]+(?:[,\-–n ]|$)", s) or s[0].islower() and not s.startswith(("de ", "von "))
                        or entries[-1][1].count("(") > entries[-1][1].count(")")):     # (Logical / Subject)
            p, t = entries[-1]
            if t.endswith("-") and not re.search(r"\d-$", t):
                t = layout.join_lines(t, s, words) if layout.in_dictionary(
                    re.search(r"(\w+)-$", t).group(1) + re.match(r"\w+", s).group()) else t + s
            elif t.endswith("-"):
                t += s                     # a range broken at the line end: 63-/65
            else:
                t += " " + s
            entries[-1] = (p, t)
            continue
        entries.append((page, s))
    return out


def index_doc(page_file):
    linked = 0

    def link(m):
        nonlocal linked
        n = m.group(1)
        if n not in page_file:
            sys.exit(f"index: page {n} is not in the book")
        linked += 1
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'

    out = [header("Index"),
           '<p class="readers-note first">The book’s two indexes. Tap a page number to go to that page.</p>']
    seen_pages = set()
    for k, (title, entries) in enumerate(out_entries := index_entries()):
        first_letters = []
        rows = []
        letter = None
        for p, t in entries:
            marks = ""
            if p not in seen_pages:
                seen_pages.add(p)
                marks = pb(page_label(p))
            c = t[0].upper()                         # the book files de Laguna under D, von Staudt under V
            if c != letter:
                letter = c
                first_letters.append(c)
                rows.append(f'<h3 class="idx-letter" id="idx{k}-{c}">{c}</h3>')
            body = html.escape(t, quote=False)
            body = re.sub(r"(?<=\d)-(?=\d)", "–", body)                     # ranges: 454–508
            body = re.sub(r"(?<![\w.])(\d{1,3}|[vix]{1,4})(?=n?(?![\w.-]))", link, body)     # 106n: a note
            rows.append(f'<p class="idx-entry">{marks}{body}</p>')
        out.append(f'<h2 class="idx-part" id="idx{k}">{title}</h2>')
        out.append('<p class="az-bar">' + " ".join(f'<a href="#idx{k}-{c}">{c}</a>' for c in first_letters) + "</p>")
        out += rows
    missing = [p for p in range(551, 560) if p not in seen_pages]
    if missing:
        sys.exit(f"index pages with no entry beginning on them: {missing}")
    return page_doc("Index", "\n".join(out)), linked


def corrigenda_doc(page_file):
    def link(m):
        n = m.group(1)
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'
    return page_doc("Corrigenda", header("Corrigenda", marks=pb("547")) + re.sub(r"\{(\d+)\}", link, CORRIGENDA))


def title_page():
    return page_doc("Process and Reality", f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("iii")}1929 · Anamnesis Edition</p>
  <h1 class="book-title">Process and Reality</h1>
  <p class="book-subtitle">An Essay in Cosmology</p>
  <p class="colophon-small">Gifford Lectures Delivered in the University of Edinburgh During the Session 1927–28</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">Alfred North Whitehead</p>
  <p class="colophon-small">F.R.S., Sc.D., LL.D.<br/><i>Fellow of Trinity College in the University of Cambridge
  and Professor of Philosophy in Harvard University</i></p>
  <p class="colophon-small">New York: The Macmillan Company · Cambridge, England: At the University Press · 1929</p>
  <p class="colophon-small">{pb("iv")}Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def contents_page(secs):
    rows = []
    for s in secs:
        if s.kind == "preface":
            rows.append(f'<ul class="toc-list"><li><a href="{s.file}">Preface</a> <span class="toc-pg">p. v</span></li></ul>')
        elif s.kind == "part":
            rows.append(f'<h2 class="toc-group"><a href="{s.file}">Part {s.part}: {s.title}</a></h2><ul class="toc-list">')
        elif s.kind == "abstract":
            rows.append(f'<li><a href="{s.file}"><i>Abstract</i></a> <span class="toc-pg">p. {page_label(s.first)}</span></li>')
        elif s.kind == "chapter":
            rows.append(f'<li><a href="{s.file}">{s.number}. {typeset(s.title)}</a> '
                        f'<span class="toc-pg">p. {page_label(s.first)}</span></li>')
            if s is secs[-1] or secs[secs.index(s) + 1].kind == "part":
                rows.append("</ul>")
    rows.append('<ul class="toc-list"><li><a href="index.xhtml">Index</a> <span class="toc-pg">p. 537</span></li>'
                '<li><a href="corrigenda.xhtml">Corrigenda</a> <span class="toc-pg">p. 547</span></li></ul>'
                '<h2 class="toc-group">Anamnesis Edition</h2><ul class="toc-list">'
                '<li><a href="about.xhtml">About This Edition</a></li></ul>')
    first = rows[0].replace('<li>', f'<li>{pb("xi")}', 1)
    return page_doc("Contents", header("Contents") + first + "\n".join(rows[1:]).replace(
        '<h2 class="toc-group"><a href="partiv.xhtml">', f'<h2 class="toc-group">{pb("xii")}<a href="partiv.xhtml">'))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="contents.xhtml">Contents</a></li>']
    for s in secs:
        if s.kind == "preface":
            toc.append(f'<li><a href="{s.file}">Preface</a></li>')
        elif s.kind == "part":
            group = [c for c in secs if c.part == s.part and c.kind in ("abstract", "chapter")]
            toc.append(f'<li><a href="{s.file}">Part {s.part}: {s.title}</a><ol>'
                       + "".join(f'<li><a href="{c.file}">'
                                 + ("Abstract" if c.kind == "abstract" else f"{c.number}. {typeset(c.title)}")
                                 + "</a></li>" for c in group) + "</ol></li>")
    toc += ['<li><a href="index.xhtml">Index</a></li>', '<li><a href="corrigenda.xhtml">Corrigenda</a></li>',
            '<li><a href="about.xhtml">About This Edition</a></li>']
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="parti.xhtml">Part I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="image/jpeg"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>Process and Reality</dc:title>
<dc:creator>Alfred North Whitehead</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1929</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>An Essay in Cosmology. The Gifford Lectures of 1927-28, in the first American edition (Macmillan, 1929), rebuilt from a scan, keeping its page numbers, with its notes linked, its two diagrams, and its indexes linked to the pages.</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked notes, described diagrams, and the printed page numbers.</meta>
<meta property="pageBreakSource">Process and Reality, The Macmillan Company, New York, 1929</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def check_contents(secs):
    have = [(s.part, s.number if s.kind == "chapter" else None,
             s.title if s.kind == "chapter" else "Abstract", int(page_label(s.first)))
            for s in secs if s.kind in ("chapter", "abstract")]
    printed = [(pt, n, HEADS_DIFFER.get((pt, n), t), pg) for pt, n, t, pg in CONTENTS]
    if have != printed:
        for a, b in zip(have, printed):
            if a != b:
                print("text:", a, " contents:", b)
        sys.exit("the headings of the text are not those of the Contents")


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)
    check_contents(secs)
    abs_ = abstracts()
    abstract_pages = sorted(layout.ABSTRACT_PAGES | {p for p, ls in load_pages().items() if ls[:1] == ["{abstract}"]})

    docs = {}
    if COVER.exists():
        docs["cover.xhtml"] = page_doc("Cover", '<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                       'width="832" height="1248"/></div>')
    docs["title.xhtml"] = title_page()
    docs["contents.xhtml"] = ""
    nnotes = 0
    parts = [s for s in secs if s.kind == "part"]
    for s in secs:
        if s.kind == "part":
            docs[s.file] = part_doc(s)
        elif s.kind == "abstract":
            nxt = next((p.first for p in parts if p.first > s.first), 548)
            docs[s.file] = abstract_doc(s, abs_[s.part], raw, [p for p in abstract_pages if s.first <= p < nxt])
        else:
            docs[s.file] = chapter_doc(s)
            nnotes += len(s.notes)
    page_file = {pid: f for f, x in docs.items() for pid in re.findall(r'<span class="pb" id="p([^"]+)"', x)}
    docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["corrigenda.xhtml"] = corrigenda_doc(page_file)
    docs["contents.xhtml"] = contents_page(secs)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN, *map(str, range(1, 600))])}
    page_targets.sort(key=lambda t: order[t[0]])
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=order.get)}")
    blank = layout.SKIP - {13, 14} | {548, 549, 550, 560}          # blank pages; the contents are pp. xi-xii
    expected = [page_label(p) for p in range(5, 562) if page_label(p) and p not in blank]
    lost = [l for l in expected if l not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")

    files = list(docs)
    images = (["cover.jpg"] if COVER.exists() else []) + sorted(p.name for p in FIGURE_DIR.glob("*.jpg"))
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURE_DIR / img
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{nnotes} notes, {len(page_targets)} page markers, {nlinks} index links")


if __name__ == "__main__":
    main()
