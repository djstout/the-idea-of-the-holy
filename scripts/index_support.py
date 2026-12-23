"""How many of the eight free readings support each line of the index draft.

A line counts as supported by a reading when its words and numbers occur, in order and together, in that reading
of the same page (columns and line breaks aside). Lines that fewer than four readings support are written to
proofreading/index-weak.md: those are checked on the scan.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reconcile  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def norm(s):
    return " " + " ".join(re.findall(r"[a-z]+|\d+|[ivx]+", s.lower().replace("’", "").replace("'", ""))) + " "


def readings(pdf):
    out = [" ".join(l[0] for l in reconcile.base_pages()[pdf]), " ".join(reconcile.vision_lines(pdf))]
    for _, pages in reconcile.witnesses():
        out.append(" ".join(pages.get(pdf - 14, [])))
    return [norm(r) for r in out]


def main():
    draft = (ROOT / "proofreading" / "index-draft.md").read_text(encoding="utf-8")
    weak, total = [], 0
    for n, body in re.findall(r"<!-- Page (\d+) -->\n\n(.*?)(?=\n<!-- Page|\Z)", draft, re.S):
        rs = readings(int(n))
        for i, line in enumerate(body.splitlines()):
            k = norm(line)
            if len(k.split()) == 0:
                continue
            total += 1
            votes = sum(k in r for r in rs)
            if votes < 4:
                weak.append(f"| {n}:{i} | {votes} | {line} |")
    out = ["# Index lines with weak support", "", f"{len(weak)} of {total} lines are supported by fewer than four readings.",
           "", "| PDF:line | readings | line |", "|---|---|---|"] + weak
    (ROOT / "proofreading" / "index-weak.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(weak)} of {total} lines weak")


if __name__ == "__main__":
    main()
