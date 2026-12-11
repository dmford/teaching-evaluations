import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import seaborn as sns

from visualize import (
    DATA_DIR,
    INSTITUTION,
    PALETTE,
    COLORS,
    COURSE_NAMES,
    DATE_MIN,
    DATE_MAX,
    load_table,
    add_heading,
    save_figure,
    format_time_axis,
)

ratings = pd.read_csv(
    DATA_DIR / "ratings_clean.csv",
    parse_dates=["term_date"],
)

ratings = ratings[ratings["institution"] == INSTITUTION]

sections = pd.read_csv(
    DATA_DIR / "sections_clean.csv",
    parse_dates=["term_date"],
)

sections = sections[sections["institution"] == INSTITUTION]


# Figure 07: Benchmark-relative performance

def benchmark_gap_plot():
    df = load_table("by_term").query("role == 'TA'")
    df = df.sort_values("term_date")

    fig, ax = plt.subplots(figsize=(11, 6))

    ax.axhline(0, color="#555555", linewidth=1)

    ax.plot(
        df["term_date"], df["department_gap"],
        color=PALETTE[0], marker="o",
        linewidth=2, label="Relative to Department",
    )

    ax.plot(
        df["term_date"], df["campus_gap"],
        color=PALETTE[1], marker="s",
        linewidth=2, label="Relative to Campus",
    )

    ax.set(
        xlim=(DATE_MIN, DATE_MAX),
        xlabel="Year",
        ylabel="Difference in normalized score",
    )

    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.legend(loc="lower left")

    add_heading(ax, "TA Evaluation Scores Relative to Benchmarks")
    sns.despine(ax=ax)

    save_figure(
        fig, "07_benchmark_gaps",
        "Positive values indicate performance above the contemporaneous benchmark."
    )


# Figure 08: Repeated courses

def repeated_courses_plot():
    df = load_table("by_course_term").query("role == 'TA'")

    counts = df.groupby("course_code")["term_date"].nunique()
    repeated = counts[counts > 1].index

    df = df[df["course_code"].isin(repeated)]

    fig, ax = plt.subplots(figsize=(11, 6))

    for i, (course, group) in enumerate(df.groupby("course_code")):
        group = group.sort_values("term_date")

        ax.plot(
            group["term_date"],
            group["effectiveness"],
            color=PALETTE[i % len(PALETTE)],
            marker="o",
            markersize=8,
            linewidth=2,
            label=f"{course} - {COURSE_NAMES.get(course, '')}",
        )

        for _, row in group.iterrows():
            ax.annotate(
                f"{row['effectiveness']:.1f} (n={int(row['valid_responses'])})",
                (row["term_date"], row["effectiveness"]),
                xytext=(0, 12),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )

    add_heading(ax, "Teaching Evaluation Scores in Repeated Courses")
    format_time_axis(ax)
    ax.legend(loc="lower left")

    save_figure(fig, "08_repeated_courses")


# Figure 09: Original Likert response distributions

def rating_distribution_plot():
    df = ratings[ratings["is_overall_effectiveness"]]

    fig, axes = plt.subplots(
        1, 2, figsize=(11, 5), sharey=True
    )

    for ax, role, scale, color in [
        (axes[0], "TA", 7, PALETTE[0]),
        (axes[1], "instructor", 5, PALETTE[1]),
    ]:
        group = df[df["role"] == role]

        counts = np.array([
            group[f"rating_{i}"].sum()
            for i in range(1, scale + 1)
        ])

        total = counts.sum()
        percentages = 100 * counts / total

        bars = ax.bar(
            range(1, scale + 1),
            percentages,
            color=color,
            width=0.7,
        )

        ax.bar_label(
            bars,
            labels=[f"{p:.1f}%" for p in percentages],
            padding=3,
            fontsize=9,
        )

        ax.set(
            title=f"{'TA' if role == 'TA' else 'Instructor'} (n={int(total)})",
            xlabel="Original rating",
            xticks=range(1, scale + 1),
            ylim=(0, 110),
        )

    axes[0].set_ylabel("Percentage of valid responses")

    fig.suptitle(
        "Distribution of Overall Teaching Evaluation Scores",
        fontsize=15, fontweight="bold",
        y=0.98,
    )

    fig.text(
        0.5, 0.89,
        INSTITUTION + " | Student Teaching Evaluations",
        ha="center",
        fontsize=10,
        color="#666666",
    )

    sns.despine()

    save_figure(
        fig, "09_rating_distributions",
        "Original evaluation scales retained: TA 1-7; instructor 1-5. N/A excluded."
    )


# Harmonize conceptually comparable questions.

QUESTION_MAP = {
    "discussion": {
        1: "Goals and objectives",
        2: "Preparation and organization",
        3: "Subject knowledge",
        6: "Student participation",
        7: "Appropriate language",
        8: "Feedback",
        10: "Student motivation",
        11: "Accessibility",
        12: "Approachability",
        13: "Respect for perspectives",
        14: "Sensitive situations",
        15: "Learning environment",
        16: "English proficiency",
        17: "Overall effectiveness",
    },
    "laboratory": {
        1: "Goals and objectives",
        2: "Preparation and organization",
        3: "Subject knowledge",
        9: "Student participation",
        10: "Appropriate language",
        11: "Feedback",
        12: "Student motivation",
        13: "Accessibility",
        14: "Approachability",
        15: "Respect for perspectives",
        16: "Sensitive situations",
        17: "Learning environment",
        18: "English proficiency",
        19: "Overall effectiveness",
    },
    "faculty": {
        5: "Preparation and organization",
        10: "Accessibility",
        12: "Overall effectiveness",
    },
}

ratings["theme"] = [
    QUESTION_MAP.get(instrument, {}).get(number)
    for instrument, number in zip(
        ratings["instrument"],
        ratings["question_number"],
    )
]

themed = ratings.dropna(subset=["theme"]).copy()
themed = themed[themed["valid_responses"] > 0]


def weighted_average(group, column):
    valid = group.dropna(subset=[column])

    if valid.empty:
        return np.nan

    return np.average(
        valid[column],
        weights=valid["valid_responses"],
    )


# Figure 10: Question-level benchmark gaps

def question_benchmark_plot():
    df = themed[themed["role"] == "TA"]

    records = []

    for theme, group in df.groupby("theme"):
        records.append({
            "theme": theme,
            "department_gap": weighted_average(
                group, "department_gap"
            ),
            "campus_gap": weighted_average(
                group, "campus_gap"
            ),
        })

    summary = pd.DataFrame(records)
    summary = summary.sort_values("department_gap")

    fig, ax = plt.subplots(figsize=(11, 8))

    y = np.arange(len(summary))

    ax.axvline(
        0, color="#555555",
        linewidth=1, zorder=1,
    )

    for i, (_, row) in enumerate(summary.iterrows()):
        scores = row[
            ["department_gap", "campus_gap"]
        ].dropna()

        if len(scores) == 2:
            ax.hlines(
                y=i,
                xmin=scores.min(),
                xmax=scores.max(),
                color="#CCCCCC",
                linewidth=1.8,
                zorder=2,
            )

    ax.scatter(
        summary["campus_gap"], y,
        color=PALETTE[1], marker="s",
        s=85, label="My score minus campus average",
        edgecolor="white", linewidth=0.6,
        zorder=3,
    )

    ax.scatter(
        summary["department_gap"], y,
        color=PALETTE[0], marker="o",
        s=50, label="My score minus department average",
        edgecolor="white", linewidth=0.6,
        zorder=4,
    )

    ax.set_yticks(y)
    ax.set_yticklabels(summary["theme"])

    ax.set_xlabel(
        "Difference in normalized evaluation score"
    )

    ax.grid(axis="y", visible=False)

    add_heading(
        ax, "My TA Evaluation Scores Relative to Benchmarks"
    )

    handles, labels = ax.get_legend_handles_labels()

    ax.legend(
        handles[::-1], labels[::-1],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=2,
    )

    sns.despine(ax=ax)

    save_figure(
        fig, "10_question_benchmarks",
        "Positive values indicate above-benchmark ratings; "
        "negative values indicate below-benchmark ratings.\n"
        "Comparable TA questions pooled across discussion "
        "and laboratory instruments."
    )


# Figure 11: Question-level longitudinal performance

def question_heatmap():
    df = themed[themed["role"] == "TA"]

    records = []

    for (theme, year), group in df.groupby(
        ["theme", "year"]
    ):
        records.append({
            "theme": theme,
            "year": year,
            "score": weighted_average(
                group, "calculated_mean_normalized"
            ),
        })

    matrix = pd.DataFrame(records).pivot(
        index="theme",
        columns="year",
        values="score",
    )

    fig, ax = plt.subplots(figsize=(11, 8))

    cmap = sns.blend_palette(
        ["#FFFFFF", PALETTE[1], PALETTE[0]],
        as_cmap=True,
    )

    sns.heatmap(
        matrix,
        annot=True,
        fmt=".1f",
        cmap=cmap,
        vmin=75,
        vmax=97,
        linewidths=1,
        cbar_kws={"label": "Normalized score"},
        ax=ax,
    )

    add_heading(ax, "TA Evaluation Scores by Question and Year")
    ax.set(xlabel="Year", ylabel="")

    save_figure(
        fig, "11_question_heatmap",
        "Annual respondent-weighted scores. Blank cells indicate unavailable observations."
    )


# Figure 12: Evaluation response rates

def response_rate_plot():
    df = sections.groupby(
        ["role", "term_date"], as_index=False
    ).agg(
        enrollment=("enrollment", "sum"),
        respondents=("respondents", "sum"),
    )

    df["response_rate"] = (
        100 * df["respondents"] / df["enrollment"]
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    for role, group in df.groupby("role"):
        group = group.sort_values("term_date")

        ax.plot(
            group["term_date"],
            group["response_rate"],
            color=COLORS[role],
            marker="o" if role == "TA" else "D",
            linestyle="-" if role == "TA" else "None",
            linewidth=2,
            markersize=7,
            label="TA" if role == "TA" else "Instructor",
        )

    ax.set(
        xlabel="Year",
        ylabel="Evaluation response rate (%)",
        ylim=(0, 100),
        xlim=(DATE_MIN, DATE_MAX),
    )

    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    add_heading(ax, "Student Evaluation Response Rates")
    ax.legend()

    sns.despine(ax=ax)

    save_figure(
        fig, "12_response_rates",
        "Response rates calculated as total respondents divided by total enrollment."
    )


if __name__ == "__main__":
    benchmark_gap_plot()
    repeated_courses_plot()
    rating_distribution_plot()
    question_benchmark_plot()
    question_heatmap()
    response_rate_plot()

    print("Generated figures 07-12 in PNG and SVG formats.")
