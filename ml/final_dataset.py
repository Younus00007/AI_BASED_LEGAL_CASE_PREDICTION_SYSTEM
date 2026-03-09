import pandas as pd
import os

from ml.label_extraction import (
    extract_outcome,
    extract_judgment_type,
    extract_case_type
)

meta_df = pd.read_csv("filtered_judgments.csv")
meta_df.columns = meta_df.columns.str.lower()

records = []

text_dir = "extracted_text"

for file in os.listdir(text_dir):
    with open(os.path.join(text_dir, file), "r", encoding="utf-8") as f:
        text = f.read()

    outcome = extract_outcome(text)
    judgment_type = extract_judgment_type(text)

    if outcome == "Unknown":
        continue  # skip uncertain labels

    records.append({
        "case_description": text,
        "case_type": extract_case_type("crl" if "crl" in text else "civil"),
        "outcome": outcome,
        "judgment_type": judgment_type
    })

final_df = pd.DataFrame(records)
final_df.to_csv("final_ml_dataset.csv", index=False)

print("Final dataset shape:", final_df.shape)
