#!/usr/bin/env python3
import os
from pdfminer.high_level import extract_text
from pdfminer.pdfparser import PDFSyntaxError

INPUT_DIR = "corpus"
OUTPUT_DIR = os.path.join(INPUT_DIR, "txt_conversions")

def convert_pdf(pdf_path: str, txt_path: str) -> None:
    # os.makedirs(os.path.dirname(txt_path), exist_ok=True)
    try:
        text = extract_text(pdf_path) or ""
    except PDFSyntaxError:
        text = ""  # skip malformed PDFs silently (basic behavior)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)

def main():
    # os.makedirs(OUTPUT_DIR, exist_ok=True)
    count = 0
    for root, _, files in os.walk(INPUT_DIR):
        for name in files:
            if not name.lower().endswith(".pdf"):
                continue
            pdf_path = os.path.join(root, name)
            rel = os.path.relpath(pdf_path, INPUT_DIR)
            txt_rel = os.path.splitext(rel)[0] + ".txt"
            txt_path = os.path.join(OUTPUT_DIR, txt_rel)
            convert_pdf(pdf_path, txt_path)
            print(f"Converted -> {txt_path}")
            count += 1
    print(f"\nDone. Converted {count} PDF(s).")



def test():
    sample_pdf = "corpus/2507_MeshAndGo_TechSpec_Install.pdf"
    sample_txt = "corpus/txt_conversions/2507_MeshAndGo_TechSpec_Install.txt"
    convert_pdf(sample_pdf, sample_txt)
    with open(sample_txt, "r", encoding="utf-8") as f:
        content = f.read()
        print(content[:500])  # print first 500 characters of the converted text


if __name__ == "__main__":
    main()