import os
import shutil

pdf_source = "pdfs"
pdf_target = "selected_pdfs"

os.makedirs(pdf_target, exist_ok=True)

pdf_files = os.listdir(pdf_source)[:1000]

for pdf in pdf_files:
    shutil.copy(
        os.path.join(pdf_source, pdf),
        os.path.join(pdf_target, pdf)
    )

print("Copied PDFs:", len(pdf_files))
