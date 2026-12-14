"""Restore clickable contact links after an Affinity PDF export."""
from pathlib import Path

import pdfplumber
from pypdf import PdfWriter
from pypdf.annotations import Link

resume = Path(__file__).resolve().parents[1] / "public/Nikhil_Patel-Resume_2026.pdf"
targets = {
    "nikhil.patel1@edu.sait.ca": "mailto:nikhil.patel1@edu.sait.ca",
    "nikhil-eng.com": "https://www.nikhil-eng.com/",
    "github.com/nikhil-iso": "https://github.com/nikhil-iso",
    "linkedin.com/in/nikhil-patel-eng": "https://www.linkedin.com/in/nikhil-patel-eng/",
}

writer = PdfWriter(clone_from=resume)
added = 0
with pdfplumber.open(resume) as pdf:
    for label, uri in targets.items():
        matches = [(page, word) for page in pdf.pages for word in page.extract_words()
                   if word["text"] == label]
        if len(matches) != 1:
            raise SystemExit(f"Check the exported text and update the link for {label}")
        page, word = matches[0]
        x = (word["x0"] + word["x1"]) / 2
        y = (word["top"] + word["bottom"]) / 2
        existing = [a for a in page.hyperlinks if a["x0"] <= x <= a["x1"]
                    and a["top"] <= y <= a["bottom"]]
        if existing:
            if any(a["uri"] != uri for a in existing):
                raise SystemExit(f"Check the existing link for {label}")
            continue
        rect = (word["x0"] - 2, page.height - word["bottom"] - 2,
                word["x1"] + 2, page.height - word["top"] + 2)
        writer.add_annotation(page.page_number - 1, Link(rect=rect, url=uri))
        added += 1

if added:
    temp = resume.with_suffix(".tmp.pdf")
    writer.write(temp)
    temp.replace(resume)
print(f"Added {added} links")
