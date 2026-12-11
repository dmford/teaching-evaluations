import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from visualize import (
    DATA_DIR,
    TABLE_DIR,
    PALETTE,
    add_heading,
    save_figure,
)

THEMES = {
    "instructional_clarity": "Instructional clarity",
    "accessibility": "Accessibility",
    "subject_expertise": "Subject expertise",
    "student_engagement": "Student engagement",
    "student_support": "Student support",
    "preparation_organization": "Preparation and organization",
    "assessment_feedback": "Assessment and feedback",
    "instructional_pacing": "Instructional pacing",
}

SENTIMENTS = {
    2: "Positive",
    1: "Mixed",
    0: "Neutral",
    -1: "Negative",
}

SENTIMENT_COLORS = {
    "Positive": PALETTE[0],
    "Mixed": PALETTE[1],
    "Neutral": "#BBBBBB",
    "Negative": "#B34D4D",
}

df = pd.read_csv(
    DATA_DIR / "thematic_coding_revised.csv"
)

df["year"] = df["term"].str.extract(r"(\d{4})$").astype(int)

substantive = df[
    df["substantive_comment"].astype(str).str.lower().isin(
        ["1", "1.0", "true", "yes"]
    )
].copy()

if substantive.empty:
    raise ValueError("No substantive comments identified")

long = substantive.melt(
    id_vars=["comment_id", "year", "role"],
    value_vars=list(THEMES),
    var_name="theme",
    value_name="sentiment_code",
)

long["sentiment_code"] = pd.to_numeric(
    long["sentiment_code"], errors="coerce"
)

long = long.dropna(subset=["sentiment_code"])

long["theme"] = long["theme"].map(THEMES)
long["sentiment"] = long["sentiment_code"].map(SENTIMENTS)

if long["sentiment"].isna().any():
    raise ValueError("Unrecognized sentiment codes")

summary = pd.crosstab(
    long["theme"], long["sentiment"]
).reindex(columns=list(SENTIMENT_COLORS), fill_value=0)

summary["Total"] = summary.sum(axis=1)

summary.to_csv(TABLE_DIR / "thematic_sentiment_summary.csv")


# Figure 17: Theme prevalence

def theme_frequency_plot():
    counts = summary["Total"].sort_values()
    percentages = 100 * counts / len(substantive)

    fig, ax = plt.subplots(figsize=(11, 6))

    bars = ax.barh(
        counts.index, percentages,
        color=PALETTE[0],
    )

    ax.bar_label(
        bars,
        labels=[
            f"{p:.1f}% (n={n})"
            for p, n in zip(percentages, counts)
        ],
        padding=5,
    )

    ax.set(
        xlabel="Share of substantive comments mentioning each theme (%)",
        xlim=(0, max(100, percentages.max() + 15)),
    )

    add_heading(ax, "Most Frequently Discussed Teaching Themes")
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)

    save_figure(
        fig, "17_theme_frequency",
        f"AI-assisted coding of {len(substantive)} substantive comments. "
        "Includes all sentiment categories.\n"
        "Comments may mention multiple themes; percentages do not sum to 100%."
    )


# Figure 18: Sentiment by theme

def theme_sentiment_plot():
    ordered = summary.sort_values("Total")

    percentages = ordered[list(SENTIMENT_COLORS)].div(
        ordered["Total"], axis=0
    ) * 100

    fig, ax = plt.subplots(figsize=(11, 7))

    left = np.zeros(len(ordered))

    for sentiment, color in SENTIMENT_COLORS.items():
        values = percentages[sentiment]

        ax.barh(
            ordered.index,
            values,
            left=left,
            color=color,
            label="Neutral / Constructive" if sentiment == "Neutral" else sentiment,
            height=0.65,
        )

        for i, value in enumerate(values):
            if value >= 8:
                ax.text(
                    left[i] + value / 2,
                    i,
                    f"{value:.0f}%",
                    ha="center",
                    va="center",
                    color="white" if sentiment in [
                        "Positive", "Negative"
                    ] else "black",
                    fontsize=9,
                )

        left += values.to_numpy()

    ax.set_yticks(range(len(ordered)))
    ax.set_yticklabels([
        f"{theme} (n={n})"
        for theme, n in zip(ordered.index, ordered["Total"])
    ])

    ax.set(
        xlabel="Percentage of comments mentioning theme",
        xlim=(0, 100),
    )

    add_heading(ax, "Student Sentiment by Teaching Theme")

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=4,
    )

    ax.grid(False)
    sns.despine(ax=ax)

    save_figure(
        fig, "18_theme_sentiment",
        "AI-assisted coding refined following a blinded 30-comment "
        "human-AI agreement exercise. Revised coding not independently validated."
    )


# Figure 19: Positive thematic sentiment over time

def theme_sentiment_heatmap():
    annual = long.groupby(
        ["theme", "year"]
    ).agg(
        mentions=("sentiment_code", "size"),
        positive=("sentiment_code", lambda x: (x == 2).sum()),
    ).reset_index()

    annual["positive_pct"] = (
        100 * annual["positive"] / annual["mentions"]
    )

    matrix = annual.pivot(
        index="theme",
        columns="year",
        values="positive_pct",
    )

    counts = annual.pivot(
        index="theme",
        columns="year",
        values="mentions",
    )

    annotations = matrix.copy().astype(object)

    for theme in matrix.index:
        for year in matrix.columns:
            value = matrix.loc[theme, year]
            n = counts.loc[theme, year]

            annotations.loc[theme, year] = (
                f"{value:.0f}%\n(n={int(n)})"
                if pd.notna(value) and n >= 3 else ""
            )

    fig, ax = plt.subplots(figsize=(11, 7))

    cmap = sns.blend_palette(
        ["#FFFFFF", PALETTE[1], PALETTE[0]],
        as_cmap=True,
    )

    sns.heatmap(
        matrix,
        annot=annotations,
        fmt="",
        mask=counts.isna() | (counts < 3),
        cmap=cmap,
        vmin=0,
        vmax=100,
        linewidths=1,
        cbar_kws={"label": "Positive sentiment (%)"},
        ax=ax,
    )

    add_heading(ax, "Positive Teaching Feedback Over Time")
    ax.set(xlabel="Year", ylabel="")

    save_figure(
        fig, "19_theme_sentiment_over_time",
        "AI-assisted coding. Cells with fewer than three "
        "theme mentions are suppressed."
    )


if __name__ == "__main__":
    theme_frequency_plot()
    theme_sentiment_plot()
    theme_sentiment_heatmap()

    print(f"Substantive comments: {len(substantive)}")
    print(f"Theme mentions: {len(long)}")
    print("\n", summary)
    print("\nGenerated figures 17-19.")
