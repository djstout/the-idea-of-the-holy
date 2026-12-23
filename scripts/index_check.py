"""Check the index (PDF 551–559) against the book: every page an entry cites should contain its headword.

The index is set in two columns of small type; the vote reads its words well, but its page numbers can only be
checked against the text itself. An entry is a line that starts with a word; lines that start with a figure or a
roman numeral continue it. For each reference the headword (or, for a name, the surname; for a term, its first
word's stem) is looked for on the cited page, the page before and the page after (a word broken across a page,
or an entry that runs over); references that fail, numbers that do not rise and tokens that are not page numbers
are written to proofreading/index-check.md for checking on the scan.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
INDEX_PAGES = range(551, 560)
ROMAN = {r: i for i, r in enumerate("v vi vii viii ix x xi xii".split(), 5)}
PREFACE_PDF = {n: n + 2 for n in range(5, 11)}  # printed v..x = PDF 7..12
REF = re.compile(r"^(?:(\d+)(?:-(\d+))?n?|([ivx]+)(?:-([ivx]+))?)$")


def pdf_of(printed):
    return printed + 14


def index_lines():
    """proofreading/index.md: the two indexes, one printed line to a line, columns in reading order."""
    return (ROOT / "proofreading" / "index.md").read_text(encoding="utf-8").splitlines()


def entries(lines):
    """Entries with their references: a line starting with a figure or a small roman numeral continues the entry
    above, as does one starting in lower case (a headword broken over a line)."""
    out = []
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if not s or s.startswith(("#", "<!--")):
            continue
        if out and (re.match(r"^[\divx]+(?:[,\-–n ]|$)", s) or s[0].islower() and not s.startswith(("de ", "von "))):
            e = out[-1]
            if re.match(r"^[\divx]+(?:[,\-–n ]|$)", s) or e["refs"]:
                e["refs"] = e["refs"].rstrip() + ("" if e["refs"].rstrip().endswith("-") else " ") + s
            else:
                e["head"] = (e["head"][:-1] if e["head"].endswith("-") else e["head"] + " ") + s
            continue
        out.append({"line": i, "head": s, "refs": ""})
    for e in out:  # split "Head, 12, 34" into head and references
        m = re.match(r"^(.*?),\s*((?:\(?[\dvix]+[\d\-–nvix]*\)?(?: \(def\.\))?,?\s*)+)$", e["head"])
        if m and not e["refs"]:
            e["head"], e["refs"] = m.group(1), m.group(2)
        elif m:
            head_refs = m.group(2).rstrip()
            e["head"], e["refs"] = m.group(1), head_refs + ("" if head_refs.endswith("-") else " ") + e["refs"].lstrip()
    return out


def words(head):
    head = re.sub(r"\(.*?\)", "", head)
    first = re.split(r"[,;]", head)[0].strip()
    ws = [w for w in re.findall(r"[A-Za-zÀ-ž’]+", first) if len(w) > 2 and w.lower() not in
          {"the", "and", "professor", "sir", "of", "in", "its", "for"}]
    return ws[:1] if first[:1].isupper() and len(ws) and " " not in first else ws[:2]


def stem(w):
    w = w.lower().replace("’", "")
    return w[:6] if len(w) > 6 else w


CONFUSE = {"0": "689", "1": "47", "3": "85", "4": "1", "5": "368", "6": "508", "7": "1", "8": "3506", "9": "0"}


def variants(n):
    s = str(n)
    for i, c in enumerate(s):
        for d in CONFUSE.get(c, ""):
            v = int(s[:i] + d + s[i + 1:])
            if 1 <= v <= 533:
                yield v


def page_text(pages, pdf):
    return " ".join(pages.get(q, "") for q in (pdf - 1, pdf, pdf + 1)).lower().replace("-\n", "").replace("\n", " ")


def main():
    pages = text.load()
    rows = []
    for e in entries(index_lines()):
        refs = [r.strip() for r in re.split(r",", e["refs"]) if r.strip()]
        last = 0
        for r in refs:
            m = REF.match(r.replace("–", "-"))
            if not m:
                rows.append((e, r, "not a page number"))
                continue
            if m.group(1):
                a, b = int(m.group(1)), int(m.group(2) or m.group(1))
                if b < a and m.group(2):
                    b = int(str(a)[: len(str(a)) - len(m.group(2))] + m.group(2))  # 233-45 style
                if a < last or a > 533 or b < a:
                    rows.append((e, r, "out of order" if a <= 533 else "past the last page"))
                last = a
                targets = [pdf_of(a)] if a == b else [pdf_of(a), pdf_of(b)]
            else:
                a = ROMAN.get(m.group(3))
                if a is None:
                    rows.append((e, r, "not a page number"))
                    continue
                targets = [PREFACE_PDF[a]]
            ws = words(e["head"])
            if not ws:
                continue
            for t in targets:
                tx = page_text(pages, t)
                if not any(stem(w) in tx for w in ws):
                    hits = [v for v in variants(t - 14) if any(stem(w) in page_text(pages, pdf_of(v)) for w in ws)]
                    if hits and t > 16:
                        rows.append((e, r, f"‘{ws[0]}’ not on p. {t - 14}, but on p. {', '.join(map(str, hits))}"))
    out = ["# Index check", "", f"{len(rows)} references to check on the scan.", "",
           "| index.md line | entry | ref | problem |", "|---|---|---|---|"]
    for e, r, why in rows:
        out.append(f"| {e['line']} | {e['head'][:50]} | {r} | {why} |")
    (ROOT / "proofreading" / "index-check.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(entries(index_lines())), "entries;", len(rows), "references to check")


if __name__ == "__main__":
    main()
