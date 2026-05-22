import fitz

doc = fitz.open("data/amu prospecrus.pdf")
with open("scratch/page_173.txt", "w", encoding="utf-8") as f:
    f.write(doc[172].get_text())

print("Saved page 173 to scratch/page_173.txt successfully!")
