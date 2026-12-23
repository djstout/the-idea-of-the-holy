"""proofreading/index-draft.md -> proofreading/index.md: the corrections below were each checked on the scan.

Lines are addressed by page and line in the draft, with the draft's text asserted, so a changed draft cannot
silently misapply them. Running heads, page numbers and the split titles are dropped; the two indexes get headings.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FIXES = {
    (551, 12): ("Bixler, Professor J. 8., 106n", "Bixler, Professor J. S., 106n"),
    (551, 13): ("Bradley, Vil, vill, 69, 85, 23Uj\\iaols", "Bradley, vii, viii, 69, 85, 237, 281,"),
    (551, 16): ("Carson, A awe Can Des", "Carson, W. F. J., 522"),
    (551, 22): ("140, 186, 196, 198, 206-209, 213-", "140, 186, 196, 198, 206-209, 218-"),
    (554, 20): ("286, 293, 341, 349, 350, B12, all,", "286, 293, 341, 349, 350, 372, 377,"),
    (554, 66): ("ahi 31, 251, 292, 348, 425,", "Diversity, 31, 251, 292, 348, 425,"),
    (554, 67): ("Division, 28, 35, 96, 1038, 108, 124,", "Division, 28, 35, 96, 103, 108, 124,"),
    (555, 24): ("Final 128, 129, 159, 281, 320,", "Final cause, 128, 129, 159, 281, 320,"),
    (555, 102): ("225, 221, 2a: Ga, GLO, :O01, Oc by", "225, 227, 233, 344, 345, 367, 377,"),
    (556, 97): ("§30 Sal.", "530"),
    (557, 12): ("' Obligations, 30, 39", "Obligations, categoreal, 30, 39"),
    (557, 13): ("Occasion, 32, Boe LLG: 119, 124,", "Occasion, 32, 33, 113, 119, 124,"),
    (557, 20): ("Order, 50, 64, 103, 127-167, 169, 373,.", "Order, 50, 64, 103, 127-167, 169, 373,"),
    (557, 37): ("pice feeling, 397-405, 406-", "Perceptive feeling, 397-405, 406-"),
    (557, 47): ("DAI Pee, 280,201, O21; S00, oo", "227, 232, 233, 257, 321, 353, 361"),
    (557, 57): ("35, 99, 248, 248, 249, 280, 290, 325,", "35, 99, 243, 248, 249, 280, 290, 325,"),
    (557, 71): ("Possibility, ‘46, 945, 336, 421", "Possibility, 46, 245, 336, 421"),
    (557, 78): ("188, 22 336-840, 470", "188, 227, 336-340, 470"),
    (557, 79): ("Power, 88- 222, 320", "Power, 88-91, 123, 222, 320"),
    (557, 80): ("Practice, 19, 12 “303, 221, Dal poate", "Practice, 19, 125, 203, 221, 231, 237,"),
    (557, 90): ("Presentational immediacy, 48, 99,", "Presentational immediacy, 43, 99,"),
    (559, 17): ("Tetrahedron, 467 33", "Tetrahedron, 467"),
    (559, 18): ("Theories (cf. Propositions), 245,", "Theories (cf. Propositions), 33, 245,"),
    (559, 42): ("490", "420"),
    (559, 51): ("Vacuous actuality, vill, 43, 253,", "Vacuous actuality, viii, 43, 253,"),
    (551, 20): ('Descartes, v, 1x, 9, 10, 16, 29, 63-', 'Descartes, v, ix, 9, 10, 16, 29, 63-'),
    (554, 34): ('Cosmology, vil, 168, 195, 237, 254,', 'Cosmology, vii, 168, 195, 237, 254,'),
    (554, 48): ('| 136, 168, 173-178, 180, 183, 216,', '136, 168, 173-178, 180, 183, 216,'),
    (554, 65): ('‘', ''),
    (556, 11): ('_', ''),
    (557, 69): ('Positive’ prehensions (cf. Feelings),', 'Positive prehensions (cf. Feelings),'),
    (557, 75): ('Potentiality, general, 101, 102, 249,-—~ -—~', 'Potentiality, general, 101, 102, 249,'),
    (559, 30): ('390, 383-390, “438, ‘441, ‘482, 517', '390, 383-390, 438, 441, 482, 517'),
    (553, 54): ("4", ""),
    (553, 79): (".", ""),
    (556, 106): ("51", "517"),
    (557, 2): ("361.", "361"),
    (557, 21): (".", ""),
    (557, 39): (".", ""),
    (555, 77): ('381, 382, 398 .', '381, 382, 398'),
    (555, 85): ('Imagination, 26 175, 201, 245, 374,', 'Imagination, 26, 175, 201, 245, 374,'),
    (557, 48): ('- -Phases of concrescence, 39, 75, 104,', 'Phases of concrescence, 39, 75, 104,'),
    (557, 50): ('261, 311, 313; 323, 343, 362, 370,', '261, 311, 313, 323, 343, 362, 370,'),
    (557, 77): ('Potentiality, real, 101-103, 113) 147,', 'Potentiality, real, 101-103, 113, 147,'),
}
# PDF 552 (p. 538) is a short page whose gutter the word boxes do not show: transcribed from the scan.
PAGE_TEXT = {552: """94, 97, 111, 126-129, 140-147, 209,
241, 318, 319, 370, 381, 461
Ross, Professor W. D., 79, 522
Russell, Bertrand, 11n
Santayana, 77, 85, 215, 216, 231,
240
Sheffer, Professor H. M., 225
Spinoza, 10, 11, 16, 76, 114, 125,
135, 228, 378
Taylor, Professor A. E., 67, 68, 126
Tennyson, 169
von Staudt, 505, 507
Weierstrass, 500
Whewell, 17, 18
Wordsworth, 212
Zeno, 53, 105, 106, 107, 468"""}
FOLIO = r"(?:\(?[0O]?(?:53[7-9]|54[0-5]|038|042|5495))"  # the index's own page numbers (the text ends at p. 533)
HEADS = re.compile(rf"^(?:{FOLIO} )?(?:P?I?NDE ?x?X?|INDEX|OF|PROPER|NAMES|TERMS|THER|MS|OR|\(OF|{FOLIO})(?: (?:INDEX|OF|PROPER|NAMES|TERMS|THER MS|OR|{FOLIO}))*$")


def main():
    draft = (ROOT / "proofreading" / "index-draft.md").read_text(encoding="utf-8")
    out = ["# Index of Proper Names", ""]
    used = set()
    for n, body in re.findall(r"<!-- Page (\d+) -->\n\n(.*?)(?=\n<!-- Page|\Z)", draft, re.S):
        n = int(n)
        if n == 553:
            out += ["", "# Index of Terms", ""]
        out.append(f"<!-- Page {n} -->")
        if n in PAGE_TEXT:
            out += PAGE_TEXT[n].splitlines()
            continue
        for i, line in enumerate(body.splitlines()):
            if (n, i) in FIXES:
                old, new = FIXES[(n, i)]
                if line != old:
                    raise SystemExit(f"{n}:{i}: expected {old!r}, found {line!r}")
                line = new
                used.add((n, i))
            if not line.strip() or HEADS.match(line.strip()):
                continue
            out.append(line)
    missing = set(FIXES) - used
    if missing:
        raise SystemExit(f"fixes not applied: {sorted(missing)}")
    (ROOT / "proofreading" / "index.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(out), "lines")


if __name__ == "__main__":
    main()
