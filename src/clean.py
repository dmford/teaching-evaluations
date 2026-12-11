from pathlib import Path

import pandas as pd

from classifications import COURSE_CLASSIFICATIONS

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

TERM_MONTHS = {
    "Winter": 1,
    "Spring": 4,
    "Summer Session A": 6,
    "Summer Session B": 8,
    "Summer": 6,
    "Fall": 9,
}


def term_date(term):
    period, year = term.rsplit(" ", 1)
    return pd.Timestamp(
        year=int(year),
        month=TERM_MONTHS[period],
        day=1,
    )


def classify_course(df):
    classifications = [
        COURSE_CLASSIFICATIONS.get(
            (institution, subject, number),
            ("Unclassified", "Unclassified"),
        )
        for institution, subject, number in zip(
            df["institution"],
            df["subject"],
            df["course_number"],
        )
    ]

    df["field"] = [item[0] for item in classifications]
    df["course_level"] = [item[1] for item in classifications]

    df["course_code"] = (
        df["subject"] + " " + df["course_number"]
    )

    df["term_date"] = df["term"].apply(term_date)
    df["year"] = df["term_date"].dt.year

    return df


def normalize_scores(df):
    scale_range = df["scale_max"] - df["scale_min"]

    for column in [
        "course_mean",
        "calculated_mean",
        "department_mean",
        "campus_mean",
    ]:
        df[f"{column}_normalized"] = (
            100 * (df[column] - df["scale_min"])
            / scale_range
        )

    df["department_gap"] = (
        df["calculated_mean_normalized"]
        - df["department_mean_normalized"]
    )

    df["campus_gap"] = (
        df["calculated_mean_normalized"]
        - df["campus_mean_normalized"]
    )

    df["is_overall_effectiveness"] = (
        (
            (df["instrument"] == "discussion")
            & (df["question_number"] == 17)
        )
        | (
            (df["instrument"] == "laboratory")
            & (df["question_number"] == 19)
        )
        | (
            (df["instrument"] == "faculty")
            & (df["question_number"] == 12)
        )
    )

    return df

def main():
    for dataset in ["sections", "ratings", "comments"]:
        df = pd.read_csv(
            DATA_DIR / f"{dataset}.csv",
            dtype={"course_number": str, "section": str},
        )

        df = classify_course(df)

        if dataset == "ratings":
            df = normalize_scores(df)

        df = df.sort_values(["term_date", "course_code", "section"])

        df.to_csv(
            DATA_DIR / f"{dataset}_clean.csv",
            index=False,
        )

        print(f"{dataset}: {len(df)} observations")

        if dataset == "sections":
            print("\nSections by field:")
            print(df["field"].value_counts())

            print("\nSections by role:")
            print(df["role"].value_counts())

        if dataset == "ratings":
            overall = df[df["is_overall_effectiveness"]]

            print(f"\nOverall effectiveness observations: {len(overall)}")

            print("\nOverall effectiveness by role:")
            print(overall.groupby("role")[
                "calculated_mean_normalized"
            ].mean())
if __name__ == "__main__":
    main()