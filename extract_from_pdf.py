"""Read the plotted points of the Fig. 2f inset out of the article PDF (page 4).

Optional: needs PyMuPDF (pip install pymupdf) and the PDF in sources/PMC11695594.1.pdf (the
PMC Open Access copy, https://pmc-oa-opendata.s3.amazonaws.com/PMC11695594.1/PMC11695594.1.pdf).
It writes dac_inset_points.csv, which is committed already, so you only need this to check the
transcription.

Each dot of the inset is a small filled circle drawn with a translation `1 0 0 1 X Y cm`; X and Y
are PDF page coordinates (points, origin bottom-left) written by the plotting software to three
decimals (the stream shows them as 32-bit floats, e.g. 472.726013183 for 472.726). The 101 blue
dots come first in the stream, then the 101 red dots.
"""
import csv
import re
import sys

import fitz  # PyMuPDF

PDF = sys.argv[1] if len(sys.argv) > 1 else "sources/PMC11695594.1.pdf"
doc = fitz.open(PDF)
page = doc[3]                                   # page 4
stream = b"".join(doc.xref_stream(x) for x in page.get_contents()).decode("latin1")

MARK = re.compile(r"1 0 0 1 ([\d.\-]+) ([\d.\-]+) cm\n0 0 m\n(?:[^\n]* c\n){4}f\n")
start = stream.find("101.942001342 472.726013183 cm")      # first blue dot
if start < 0:
    sys.exit("first dot of the inset not found")
dots = MARK.findall(stream[start - 20:start + 200000])[:202]
rows = []
for i, (x, y) in enumerate(dots):
    rows.append(["blue" if i < 101 else "red", i % 101 + 1, round(float(x), 3), round(float(y), 3), y])
with open("dac_inset_points.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["series", "point", "x_pt", "y_pt", "y_stream_text"])
    w.writerows(rows)
print(len(rows), "dots written")
