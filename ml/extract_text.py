import pdfplumber
import os

pdf_dir = "selected_pdfs"
text_dir = "extracted_text"
error_log = "bad_pdfs.txt"

os.makedirs(text_dir, exist_ok=True)

def extract_text_safe(pdf_path):
    try:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except Exception as e:
        return None

bad_files = []

for pdf_file in os.listdir(pdf_dir):
    pdf_path = os.path.join(pdf_dir, pdf_file)
    text = extract_text_safe(pdf_path)

    if text and len(text.strip()) > 50:
        with open(
            os.path.join(text_dir, pdf_file + ".txt"),
            "w",
            encoding="utf-8"
        ) as f:
            f.write(text)
    else:
        bad_files.append(pdf_file)

# save bad PDFs list
with open(error_log, "w") as f:
    for bf in bad_files:
        f.write(bf + "\n")

print("Text extraction completed")
print("Valid PDFs:", len(os.listdir(text_dir)))
print("Bad PDFs skipped:", len(bad_files))
