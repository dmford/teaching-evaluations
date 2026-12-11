from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "outputs" / "tables"
DATA_DIR = ROOT / "data" / "processed"
FIGURE_DIR = ROOT / "outputs" / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

INSTITUTION = "UCR"

PALETTES = {
    "UCR": ["#003DA5", "#FFB81C", "#009CDE", "#78BE20"],
    "BU": ["#752936", "#808080", "#4D4D4D", "#B3B3B3"],
}

PALETTE = PALETTES[INSTITUTION]

COLORS = {
    "Microeconomics": PALETTE[0],
    "Macroeconomics": PALETTE[1],
    "Econometrics/Statistics": PALETTE[2],
    "Other": PALETTE[3],
    "TA": PALETTE[0],
    "instructor": PALETTE[1],
    "Introductory": PALETTE[2],
    "Intermediate": PALETTE[0],
    "Advanced": PALETTE[1],
    "Graduate": PALETTE[3],
}

MARKERS = {
    "Microeconomics": "o",
    "Macroeconomics": "s",
    "Econometrics/Statistics": "^",
    "Other": "D",
    "TA": "o",
    "instructor": "D",
    "Introductory": "^",
    "Intermediate": "o",
    "Advanced": "s",
    "Graduate": "D",
}

COURSE_NAMES = {
    "ECON 002": "Introductory Macro",
    "ECON 003": "Introductory Micro",
    "ECON 101": "Statistics",
    "ECON 102": "Intermediate Micro",
    "ECON 104B": "Intermediate Micro Theory",
    "ECON 105A": "Intermediate Macro I",
    "ECON 105B": "Intermediate Macro II",
    "ECON 107": "Econometrics I",
    "ECON 108": "Econometrics II",
    "ECON 135": "Stock Market",
    "ECON 201B": "Graduate Macro",
    "BUS 153": "Labor Economics",
    "BUS 162": "Managerial Economics",
}

sns.set_theme(style="whitegrid", context="notebook")

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.7,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

SCORE_MIN = 60
SCORE_MAX = 100

FOOTNOTE = (
    "Scores rescaled to 0-100 and weighted by valid responses. "
    "Displayed score range: 60-100."
)


def load_table(name):
    df = pd.read_csv(TABLE_DIR / f"{name}.csv")
    df = df[df["institution"] == INSTITUTION].copy()

    if "term_date" in df.columns:
        df["term_date"] = pd.to_datetime(df["term_date"])

    return df


terms = load_table("by_term")

DATE_MIN = pd.Timestamp(
    year=terms["term_date"].min().year,
    month=1,
    day=1,
)
DATE_MAX = terms["term_date"].max() + pd.Timedelta(days=60)

sections = pd.read_csv(DATA_DIR / "sections_clean.csv")
sections = sections[sections["institution"] == INSTITUTION]

COURSE_FIELDS = (
    sections.drop_duplicates("course_code")
    .set_index("course_code")["field"]
    .to_dict()
)


def add_heading(ax, title):
    ax.set_title(title, loc="left", pad=26)

    ax.text(
        0, 1.015,
        INSTITUTION + " | Student Teaching Evaluations",
        transform=ax.transAxes,
        fontsize=10,
        color="#666666",
    )


def save_figure(fig, filename, footnote=FOOTNOTE):
    fig.text(
        0.02, 0.025,
        footnote,
        fontsize=8,
        color="#666666",
    )

    fig.tight_layout(rect=[0, 0.065, 1, 0.95])

    for extension in ["png", "svg"]:
        fig.savefig(
            FIGURE_DIR / f"{filename}.{extension}",
            dpi=300,
        )

    plt.close(fig)


def format_time_axis(ax):
    ax.set(
        xlabel="Year",
        ylabel="Normalized evaluation score",
        ylim=(SCORE_MIN, SCORE_MAX + 2),
        xlim=(DATE_MIN, DATE_MAX),
    )

    ax.set_yticks(np.arange(SCORE_MIN, SCORE_MAX + 1, 10))
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)


def overall_plot():
    df = load_table("by_term")
    ta = df[df["role"] == "TA"].sort_values("term_date")
    faculty = df[df["role"] == "instructor"]

    fig, ax = plt.subplots(figsize=(11, 6))

    ax.plot(
        ta["term_date"], ta["effectiveness"],
        color=PALETTE[0], marker="o",
        linewidth=2.2, label="TA",
    )

    ax.scatter(
        faculty["term_date"], faculty["effectiveness"],
        color=PALETTE[1], marker="D",
        edgecolor="#555555", linewidth=0.6,
        s=85, label="Instructor", zorder=5,
    )

    ax.plot(
        ta["term_date"], ta["department"],
        color="#777777", linestyle="--",
        linewidth=1.5, label="Department (TA)",
    )

    ax.plot(
        ta["term_date"], ta["campus"],
        color="#999999", linestyle=":",
        linewidth=1.8, label="Campus (TA)",
    )

    add_heading(ax, "Teaching Evaluation Scores Over Time")
    format_time_axis(ax)
    ax.legend(loc="lower left", ncol=2)

    save_figure(fig, "01_effectiveness_over_time")


def time_series(df, group, title, filename):
    fig, ax = plt.subplots(figsize=(11, 6))

    for label, subset in df.groupby(group):
        subset = subset.sort_values("term_date")

        ax.plot(
            subset["term_date"],
            subset["effectiveness"],
            marker=MARKERS.get(label, "o"),
            linewidth=1.8,
            markersize=7,
            label=label,
            color=COLORS.get(label),
            linestyle="-" if len(subset) > 1 else "None",
        )

    add_heading(ax, title)
    format_time_axis(ax)
    ax.legend(loc="lower left", ncol=2)

    save_figure(
        fig, filename,
        FOOTNOTE + " Lines connect observed terms only."
    )


def course_plot():
    df = load_table("by_course_term").query("role == 'TA'")

    fig, ax = plt.subplots(figsize=(11, 6))
    used_fields = set()

    for course, subset in df.groupby("course_code"):
        subset = subset.sort_values("term_date")
        field = COURSE_FIELDS.get(course, "Other")

        ax.plot(
            subset["term_date"],
            subset["effectiveness"],
            color=COLORS[field],
            marker=MARKERS[field],
            markersize=7,
            linewidth=1.6,
            linestyle="-" if len(subset) > 1 else "None",
            label=field if field not in used_fields else None,
        )

        used_fields.add(field)

        for _, row in subset.iterrows():
            offset = -14 if row["effectiveness"] > 95 else 8

            ax.annotate(
                course,
                (row["term_date"], row["effectiveness"]),
                xytext=(0, offset),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )

    add_heading(ax, "TA Evaluation Scores by Course Over Time")
    format_time_axis(ax)
    ax.legend(loc="lower left", ncol=2)

    save_figure(fig, "03_course_over_time")


def benchmark_plot(df, category, title, filename):
    df = df.sort_values("effectiveness").reset_index(drop=True)

    y = np.arange(len(df))

    fig, ax = plt.subplots(
        figsize=(11, max(5, len(df) * 0.45 + 2))
    )

    labels = []

    for i, row in df.iterrows():
        name = row[category]

        if category == "course_code":
            name += " - " + COURSE_NAMES.get(name, "")

        labels.append(
            f"{name} (n={int(row['valid_responses'])})"
        )

        scores = row[
            ["effectiveness", "department", "campus"]
        ].dropna()

        ax.hlines(
            y=i,
            xmin=scores.min(),
            xmax=scores.max(),
            color="#CCCCCC",
            linewidth=1.8,
            zorder=2,
        )

    for column, label, marker, color, size, layer in [
        ("department", "Department", "s", PALETTE[1], 85, 3),
        ("campus", "Campus", "D", "#666666", 65, 4),
        ("effectiveness", "Personal", "o", PALETTE[0], 45, 5),
    ]:
        ax.scatter(
            df[column],
            y,
            label=label,
            marker=marker,
            color=color,
            edgecolor="white",
            linewidth=0.6,
            s=size,
            zorder=layer,
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels)

    ax.set(
        xlabel="Normalized evaluation score",
        xlim=(SCORE_MIN, SCORE_MAX + 2),
        ylim=(-0.6, len(df) - 0.4),
    )

    ax.set_xticks(np.arange(SCORE_MIN, SCORE_MAX + 1, 10))
    ax.grid(axis="y", visible=False)

    add_heading(ax, title)

    handles, legend_labels = ax.get_legend_handles_labels()

    ax.legend(
        [handles[i] for i in [2, 0, 1]],
        [legend_labels[i] for i in [2, 0, 1]],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=3,
    )

    sns.despine(ax=ax)
    save_figure(
        fig, filename,
        FOOTNOTE + " n = number of valid evaluation responses."
    )


def main():
    overall_plot()

    time_series(
        load_table("by_field_term").query("role == 'TA'"),
        "field",
        "TA Evaluation Scores by Field Over Time",
        "02_field_over_time",
    )

    course_plot()

    time_series(
        load_table("by_level_term").query("role == 'TA'"),
        "course_level",
        "TA Evaluation Scores by Course Level Over Time",
        "04_level_over_time",
    )

    benchmark_plot(
        load_table("by_field").query("role == 'TA'"),
        "field",
        "TA Evaluation Scores by Field",
        "05_field_benchmarks",
    )

    benchmark_plot(
        load_table("by_course").query("role == 'TA'"),
        "course_code",
        "TA Evaluation Scores by Course",
        "06_course_benchmarks",
    )

    print("Updated figures 1-6 in PNG and SVG formats.")


if __name__ == "__main__":
    main()
