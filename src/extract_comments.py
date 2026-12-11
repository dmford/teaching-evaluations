from pathlib import Path

import pandas as pd

from parsers.ucr import parse_comments

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "UCR"
OUTPUT_DIR = ROOT / "data" / "processed"

sections = pd.read_csv(
    OUTPUT_DIR / "sections.csv",
    dtype={"course_number": str, "section": str},
)

records = []
errors = []
summary = []

for path in sorted(RAW_DIR.rglob("*comments*.pdf")):

    if "all_stats" in path.parts:
        continue

    try:
        stats_filename = path.name.replace(
            "_comments", "_stats"
        )

        matched = sections[
            (sections["source_file"] == stats_filename)
            & (sections["source_folder"] == path.parent.name)
        ]

        if len(matched) != 1:
            raise ValueError("Unique matching section not found")

        metadata = matched.iloc[0].to_dict()
        comments = parse_comments(path)

        for number, comment in enumerate(comments, 1):
            records.append({
                **metadata,
                "source_file": path.name,
                "comment_number": number,
                "comment": comment,
                "word_count": len(comment.split()),
            })

        summary.append({
            "file": path.name,
            "folder": path.parent.name,
            "comments": len(comments),
            "respondents": metadata["respondents"],
        })

    except Exception as exc:
        errors.append({
            "file": str(path.relative_to(RAW_DIR)),
            "error": str(exc),
        })

comments_df = pd.DataFrame(records)
summary_df = pd.DataFrame(summary)

comments_df.to_csv(
    OUTPUT_DIR / "comments.csv", index=False
)

summary_df.to_csv(
    OUTPUT_DIR / "comments_summary.csv", index=False
)

print(f"\nDocuments processed: {len(summary_df)}")
print(f"Comments extracted: {len(comments_df)}")
print(f"Extraction errors: {len(errors)}")

if not comments_df.empty:
    print("\nComments by instrument:")
    print(comments_df["instrument"].value_counts())

    print("\nAverage comment length:")
    print(comments_df.groupby("instrument")["word_count"].mean())

if not summary_df.empty:
    print("\nComments per document:")
    print(summary_df.to_string(index=False))

    excessive = summary_df[
        summary_df["comments"] > summary_df["respondents"]
    ]

    print(f"\nDocuments exceeding respondent count: {len(excessive)}")

    if not excessive.empty:
        print(excessive.to_string(index=False))

if errors:
    print("\nExtraction errors:")
    print(pd.DataFrame(errors).to_string(index=False))
