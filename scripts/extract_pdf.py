#!/usr/bin/env python3
"""Extract raw text, images, and unclipped endnotes (1..202) from the source English PDF."""
import json
import re
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
SRC_PDF = ROOT / "pdf" / "Messy-Jobs-EN-2026.pdf"
OUT_ENDNOTES = ROOT / "data" / "endnotes.json"
OUT_IMAGES = ROOT / "assets" / "images"


def main():
    doc = pymupdf.open(str(SRC_PDF))
    print(f"Opened {SRC_PDF.name}: {len(doc)} pages")

    # Extract all embedded images
    OUT_IMAGES.mkdir(parents=True, exist_ok=True)
    for i, page in enumerate(doc):
        for j, img in enumerate(page.get_images(full=True)):
            base = doc.extract_image(img[0])
            out_path = OUT_IMAGES / f"extracted_p{i+1:03d}_{j+1}.{base['ext']}"
            out_path.write_bytes(base["image"])
            print(f"  Image: {out_path.name} ({base['width']}x{base['height']})")

    # Extract unclipped endnotes from pages 157..169 (calibre clips margins visually)
    raw_lines = []
    for pno in range(157, len(doc) + 1):
        txt = doc[pno - 1].get_text("text", clip=pymupdf.INFINITE_RECT(), flags=0)
        for line in txt.splitlines():
            s = line.strip()
            if not s or (pno == 157 and s == "Endnotes"):
                continue
            raw_lines.append(s)

    endnotes = {}
    cur, expected = None, 1
    for line in raw_lines:
        m = re.match(r"^(\d{1,3})\s+(.*)$", line)
        if m and int(m.group(1)) == expected:
            cur = expected
            endnotes[str(cur)] = m.group(2)
            expected += 1
        elif cur is not None:
            prev = endnotes[str(cur)]
            if prev.endswith("-") and "http" in prev.split()[-1]:
                endnotes[str(cur)] = prev + line
            else:
                endnotes[str(cur)] = prev + " " + line

    OUT_ENDNOTES.write_text(json.dumps(endnotes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Extracted {len(endnotes)} endnotes -> {OUT_ENDNOTES}")


if __name__ == "__main__":
    main()
