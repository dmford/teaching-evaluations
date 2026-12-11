from pathlib import Path

import pandas as pd

from parsers.ucr import parse_stats

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "UCR"
OUTPUT_DIR = ROOT / "data" / "processed"

sections = []
ratings = []
errors = []

for path in sorted(RAW_DIR.rglob("*stats*.pdf")):

    if "all_stats" in path.parts:
        continue

    try:
        metadata, rows = parse_stats(path)
        sections.append(metadata)
        ratings.extend(rows)

    except Exception as exc:
        errors.append({
            "file": str(path.relative_to(RAW_DIR)),
            "error": str(exc),
        })

sections_df = pd.DataFrame(sections)
ratings_df = pd.DataFrame(ratings)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sections_df.to_csv(
    OUTPUT_DIR / "sections.csv", index=False
)

ratings_df.to_csv(
    OUTPUT_DIR / "ratings.csv", index=False
)

print(f"\nSections extracted: {len(sections_df)}")
print(f"Ratings extracted: {len(ratings_df)}")
print(f"Extraction errors: {len(errors)}")

if not sections_df.empty:
    print("\nSections by instrument:")
    print(sections_df["instrument"].value_counts())

if not ratings_df.empty:
    discrepancy = (
        ratings_df["course_mean"]
        - ratings_df["calculated_mean"]
    ).abs()

    mismatches = ratings_df[discrepancy > 0.00501]

    print(f"\nMean discrepancies: {len(mismatches)}")

    if not mismatches.empty:
        print(mismatches[[
            "source_file",
            "question_number",
            "course_mean",
            "calculated_mean",
        ]].to_string(index=False))

if errors:
    print("\nExtraction errors:")
    print(pd.DataFrame(errors).to_string(index=False))
