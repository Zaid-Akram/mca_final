import fitz  # PyMuPDF
import re

pdf_path = "data/amu prospecrus.pdf"
doc = fitz.open(pdf_path)

print(f"Total pages: {len(doc)}")

search_terms = ["botany", "sfs", "self finance", "self-finance"]

for page_num in range(len(doc)):
    page = doc[page_num]
    text = page.get_text()
    text_lower = text.lower()
    
    if "botany" in text_lower:
        print(f"\n--- Page {page_num + 1} ---")
        # Print lines containing botany or surrounding lines
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if "botany" in line.lower():
                # print 3 lines before and after
                start = max(0, i - 3)
                end = min(len(lines), i + 4)
                print(f"Match at line {i}:")
                for j in range(start, end):
                    prefix = "--> " if j == i else "    "
                    print(f"{prefix}{lines[j]}")
                print("-" * 20)
