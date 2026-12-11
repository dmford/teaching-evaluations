from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

THEMES = [
    "instructional_clarity",
    "accessibility",
    "subject_expertise",
    "student_engagement",
    "student_support",
    "preparation_organization",
    "assessment_feedback",
    "instructional_pacing",
]

comments = pd.read_csv(
    DATA_DIR / "comments_clean.csv",
    keep_default_na=False,
    dtype={"course_number": str, "section": str},
)

coding = comments[[
    "section_id",
    "comment_number",
    "term",
    "course_code",
    "role",
    "comment",
]].copy()

coding["comment_id"] = (
    coding["section_id"] + "_" +
    coding["comment_number"].astype(str)
)

for theme in THEMES:
    coding[theme] = ""

coding["overall_sentiment"] = ""
coding["substantive_comment"] = ""
coding["coding_notes"] = ""

output = DATA_DIR / "thematic_coding_template.csv"

coding.to_csv(output, index=False)

print(f"Comments awaiting classification: {len(coding)}")
print(f"Teaching themes: {len(THEMES)}")
print(f"Template saved to: {output}")
