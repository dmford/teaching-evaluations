from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
TABLE_DIR = ROOT / "outputs" / "tables"

TABLE_DIR.mkdir(parents=True, exist_ok=True)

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

ai = pd.read_csv(
    DATA_DIR / "thematic_coding_completed.csv"
)

human = pd.read_csv(
    DATA_DIR / "validation_human_completed.csv"
)

merged = human.merge(
    ai,
    on="comment_id",
    suffixes=("_human", "_ai"),
    validate="one_to_one",
)

if len(merged) != len(human):
    raise ValueError("Unmatched validation comments")


def substantive_flag(series):
    return series.astype(str).str.lower().isin(
        ["1", "1.0", "true", "yes"]
    )


results = []


def agreement(metric, human_labels, ai_labels):
    h = pd.Series(human_labels).reset_index(drop=True)
    a = pd.Series(ai_labels).reset_index(drop=True)

    if len(h) != len(a) or h.empty:
        raise ValueError(f"Invalid comparison: {metric}")

    results.append({
        "metric": metric,
        "observations": len(h),
        "agreement_pct": 100 * (h == a).mean(),
        "cohen_kappa": cohen_kappa_score(h, a),
    })


human_sub = substantive_flag(
    merged["substantive_comment_human"]
)

ai_sub = substantive_flag(
    merged["substantive_comment_ai"]
)

agreement(
    "Substantive comment identification",
    human_sub,
    ai_sub,
)

substantive = merged[human_sub & ai_sub].copy()

human_themes = substantive[
    [f"{theme}_human" for theme in THEMES]
].apply(pd.to_numeric, errors="raise")

ai_themes = substantive[
    [f"{theme}_ai" for theme in THEMES]
].apply(pd.to_numeric, errors="raise")

h = pd.Series(human_themes.to_numpy().ravel())
a = pd.Series(ai_themes.to_numpy().ravel())

agreement(
    "Theme identification",
    h.notna(),
    a.notna(),
)

both_identified = h.notna() & a.notna()

agreement(
    "Sentiment within mutually identified themes",
    h[both_identified].astype(int),
    a[both_identified].astype(int),
)

agreement(
    "Overall sentiment",
    substantive["overall_sentiment_human"].astype(int),
    substantive["overall_sentiment_ai"].astype(int),
)

agreement(
    "Combined theme and sentiment classification",
    h.fillna(-99).astype(int),
    a.fillna(-99).astype(int),
)

results_df = pd.DataFrame(results)

results_df.to_csv(
    TABLE_DIR / "validation_agreement.csv",
    index=False,
)

print(f"Validation comments: {len(merged)}")
print(f"Mutually substantive: {len(substantive)}")
print()
print(results_df.round(3).to_string(index=False))