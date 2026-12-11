from pathlib import Path

import pandas as pd
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "outputs" / "tables"

# Aggregate response rates

for table, category in [
    ("by_role", "role"),
    ("by_field", "field"),
    ("by_course", "course_code"),
]:
    df = pd.read_csv(TABLE_DIR / f"{table}.csv")
    df = df[df["institution"] == "UCR"]

    if table != "by_role":
        df = df[df["role"] == "TA"]

    columns = [
        category,
        "sections",
        "enrollment",
        "respondents",
        "response_rate_pct",
        "effectiveness",
    ]

    print(f"\nRESPONSE RATES: {table}")
    print(
        df[columns]
        .sort_values("response_rate_pct", ascending=False)
        .round(2)
        .to_string(index=False)
    )

# Section-level correlations

df = pd.read_csv(TABLE_DIR / "by_section.csv")

ta = df[
    (df["institution"] == "UCR")
    & (df["role"] == "TA")
].copy()

results = []

for metric in [
    "effectiveness",
    "department_gap",
    "campus_gap",
]:
    subset = ta[
        ["response_rate_pct", metric]
    ].dropna()

    x = subset["response_rate_pct"]
    y = subset[metric]

    pearson = pearsonr(x, y)
    spearman = spearmanr(x, y)

    results.append({
        "metric": metric,
        "sections": len(subset),
        "pearson_r": pearson.statistic,
        "pearson_p": pearson.pvalue,
        "spearman_rho": spearman.statistic,
        "spearman_p": spearman.pvalue,
    })

results = pd.DataFrame(results)

results.to_csv(
    TABLE_DIR / "response_rate_correlations.csv",
    index=False,
)

print("\nSECTION-LEVEL CORRELATIONS")
print(results.round(4).to_string(index=False))