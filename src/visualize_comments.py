import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import seaborn as sns

from wordcloud import WordCloud
from matplotlib.colors import ListedColormap

from visualize import (
    DATA_DIR,
    TABLE_DIR,
    INSTITUTION,
    PALETTE,
    DATE_MIN,
    DATE_MAX,
    add_heading,
    save_figure,
)


def frequency_plot(table, column, title, filename):
    df = pd.read_csv(TABLE_DIR / f"{table}.csv")
    df = df.head(20).sort_values("count")

    fig, ax = plt.subplots(figsize=(11, 8))

    bars = ax.barh(
        df[column],
        df["count"],
        color=PALETTE[0],
    )

    ax.bar_label(bars, padding=4)
    ax.set_xlabel("Frequency")
    ax.set_xlim(0, df["count"].max() * 1.15)
    ax.grid(axis="y", visible=False)

    add_heading(ax, title)
    sns.despine(ax=ax)

    save_figure(
        fig, filename,
        "Common stopwords and teaching-role identifiers excluded."
    )


def word_cloud_plot():
    df = pd.read_csv(TABLE_DIR / "comment_word_counts.csv")
    frequencies = dict(zip(df["word"], df["count"]))

    cloud = WordCloud(
        width=1800,
        height=1000,
        background_color="white",
        colormap=ListedColormap(PALETTE[:3]),
        max_words=100,
        prefer_horizontal=0.9,
        random_state=42,
    ).generate_from_frequencies(frequencies)

    fig, ax = plt.subplots(figsize=(11, 6))

    ax.imshow(cloud, interpolation="bilinear")
    ax.axis("off")

    add_heading(ax, "Student Feedback: Recurring Words")

    save_figure(
        fig, "15_comment_wordcloud",
        "Word size reflects frequency, not sentiment."
    )


def comment_participation_plot():
    comments = pd.read_csv(
        DATA_DIR / "comments_clean.csv",
        keep_default_na=False,
        parse_dates=["term_date"],
    )

    sections = pd.read_csv(
        DATA_DIR / "sections_clean.csv",
        parse_dates=["term_date"],
    )

    comments = comments[comments["institution"] == INSTITUTION]
    sections = sections[sections["institution"] == INSTITUTION]

    counts = comments.groupby(
        ["role", "term_date"]
    ).size().rename("comments").reset_index()

    totals = sections.groupby(
        ["role", "term_date"], as_index=False
    )["respondents"].sum()

    df = totals.merge(
        counts, on=["role", "term_date"], how="left"
    )

    df["comments"] = df["comments"].fillna(0)
    df["participation"] = (
        100 * df["comments"] / df["respondents"]
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    for role, group in df.groupby("role"):
        group = group.sort_values("term_date")
        is_ta = role == "TA"

        ax.plot(
            group["term_date"],
            group["participation"],
            color=PALETTE[0] if is_ta else PALETTE[1],
            marker="o" if is_ta else "D",
            linestyle="-" if is_ta else "None",
            label="TA" if is_ta else "Instructor",
        )

    ax.set(
        xlabel="Year",
        ylabel="Written responses per 100 respondents",
        ylim=(0, 100),
        xlim=(DATE_MIN, DATE_MAX),
    )

    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    add_heading(ax, "Written Feedback Participation")
    ax.legend()
    sns.despine(ax=ax)

    save_figure(
        fig, "16_comment_participation",
        "Extracted written responses divided by evaluation respondents."
    )


if __name__ == "__main__":
    frequency_plot(
        "comment_word_counts", "word",
        "Most Frequent Words in Student Feedback",
        "13_word_frequencies",
    )

    frequency_plot(
        "comment_bigram_counts", "bigram",
        "Most Frequent Phrases in Student Feedback",
        "14_phrase_frequencies",
    )

    word_cloud_plot()
    comment_participation_plot()

    print("Generated figures 13-16 in PNG and SVG formats.")
