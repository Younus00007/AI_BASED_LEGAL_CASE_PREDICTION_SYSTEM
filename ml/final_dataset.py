# =============================================================
# final_dataset.py
# Build the ML dataset from extracted text files
# =============================================================

import os
import sys
import pandas as pd

# Add project root to path for imports
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from ml.label_extraction import (
    extract_outcome,
    extract_judgment_type,
    extract_case_type,
)

# =============================================================
# Configuration
# =============================================================
TEXT_DIR = os.path.join(BASE_DIR, "extracted_text")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "final_ml_dataset.csv")

MIN_WORD_COUNT = 100           # skip extremely short documents
MAX_WORD_COUNT = 100_000       # skip corrupted/concatenated docs
FOCUS_HEAD_WORDS = 2000        # first N words (facts + arguments)
FOCUS_TAIL_WORDS = 2000        # last N words (operative portion)


def focus_text(text):
    """
    Keep the first and last portions of the document.
    This focuses on facts (head) and the judgment/order (tail),
    which are the most predictive parts.
    """
    words = text.split()
    n = len(words)

    if n <= FOCUS_HEAD_WORDS + FOCUS_TAIL_WORDS:
        return text  # short enough, keep all

    head = " ".join(words[:FOCUS_HEAD_WORDS])
    tail = " ".join(words[-FOCUS_TAIL_WORDS:])
    return head + " " + tail


# =============================================================
# Build Dataset
# =============================================================

def build_dataset():
    if not os.path.exists(TEXT_DIR):
        print(f"ERROR: Text directory not found: {TEXT_DIR}")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    files = [f for f in os.listdir(TEXT_DIR) if f.endswith(".txt")]
    print(f"Found {len(files)} text files in {TEXT_DIR}")

    records = []
    skipped_short = 0
    skipped_long = 0
    skipped_unknown = 0

    for i, filename in enumerate(files):
        filepath = os.path.join(TEXT_DIR, filename)

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception as e:
            print(f"  ⚠ Could not read {filename}: {e}")
            continue

        word_count = len(text.split())

        # Quality filters
        if word_count < MIN_WORD_COUNT:
            skipped_short += 1
            continue

        if word_count > MAX_WORD_COUNT:
            skipped_long += 1
            continue

        # Extract labels from the FULL text
        outcome = extract_outcome(text)
        judgment_type = extract_judgment_type(text)
        case_type = extract_case_type(text)

        if outcome == "Unknown":
            skipped_unknown += 1
            continue

        # For the feature text, use focused version
        focused_text = focus_text(text)

        records.append({
            "case_description": focused_text,
            "case_type": case_type,
            "outcome": outcome,
            "judgment_type": judgment_type,
        })

        if (i + 1) % 100 == 0:
            print(f"  Processed {i + 1}/{len(files)} files...")

    # Create DataFrame and save
    final_df = pd.DataFrame(records)
    final_df.to_csv(OUTPUT_FILE, index=False)

    # Summary
    print("\n" + "=" * 50)
    print("DATASET BUILD COMPLETE")
    print("=" * 50)
    print(f"Total text files:     {len(files)}")
    print(f"Skipped (too short):  {skipped_short}")
    print(f"Skipped (too long):   {skipped_long}")
    print(f"Skipped (unknown):    {skipped_unknown}")
    print(f"Final dataset size:   {len(final_df)}")
    print(f"Saved to:             {OUTPUT_FILE}")
    print()
    print("Outcome distribution:")
    print(final_df["outcome"].value_counts().to_string())
    print()
    print("Judgment Type distribution:")
    print(final_df["judgment_type"].value_counts().to_string())
    print()
    print("Case Type distribution:")
    print(final_df["case_type"].value_counts().to_string())


if __name__ == "__main__":
    build_dataset()
