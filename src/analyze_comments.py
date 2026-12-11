from collections import Counter
from pathlib import Path
import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs" / "tables"

STOPWORDS = {
    "a","about","above","after","again","against","all","am","an","and","any","are","as","at",
    "be","because","been","before","being","below","between","both","but","by",
    "can","could",
    "did","do","does","doing","down","during",
    "each",
    "few","for","from","further",
    "had","has","have","having","he","her","here","hers","herself","him","himself","his","how",
    "i","if","in","into","is","it","its","itself",
    "just",
    "me","more","most","my","myself",
    "no","nor","not","now",
    "of","off","on","once","only","or","other","our","ours","ourselves","out","over","own",
    "same","she","should","so","some","such",
    "than","that","the","their","theirs","them","themselves","then","there","these","they",
    "this","those","through","to","too",
    "under","until","up",
    "very",
    "was","we","were","what","when","where","which","while","who","whom","why","with","would",
    "you","your","yours","yourself","yourselves",
    "class","discussion","section","course","econ","economics","david","ford","ta","teacher","instructor","professor",
    "really","also","always","much","lot","made","make","got","one","would","could",
    "us","graduate","student","students","comment","comments",
    "tas","teachers","instructors","professors",
    "classes","discussions","sections","courses",
}

def clean_text(text):
    text = str(text).lower()
    text = text.replace("’", "'")
    text = re.sub(
        r"\b(david|ford|ta|teacher|instructor|professor|student)'s\b",
        r"\1",
        text,
    )
    text = re.sub(r"[^a-z\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def tokenize(text):
    return [word for word in clean_text(text).split() if len(word) >= 3 and word not in STOPWORDS]

def bigrams(tokens):
    return [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens)-1)]

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    comments = pd.read_csv(
        DATA_DIR / "comments_clean.csv",
        parse_dates=["term_date"],
        keep_default_na=False,
    )

    comments = comments[comments["institution"] == "UCR"].copy()
    comments["comment_clean"] = comments["comment"].fillna("").apply(clean_text)
    comments["tokens"] = comments["comment"].fillna("").apply(tokenize)
    comments["token_count_clean"] = comments["tokens"].apply(len)

    all_tokens = [token for row in comments["tokens"] for token in row]
    all_bigrams = [
        phrase
        for text in comments["comment_clean"]
        for phrase in bigrams(text.split())
        if all(
            word not in STOPWORDS
            for word in phrase.split()
        )
    ]

    word_counts = pd.DataFrame(
        Counter(all_tokens).most_common(),
        columns=["word", "count"]
    )

    bigram_counts = pd.DataFrame(
        Counter(all_bigrams).most_common(),
        columns=["bigram", "count"]
    )

    comments_by_term = (
        comments.groupby(["term_date", "term"], as_index=False)
        .agg(
            comments=("comment", "count"),
            avg_words=("word_count", "mean"),
        )
        .sort_values("term_date")
    )

    comments_by_course = (
        comments.groupby(["course_code", "course_title"], as_index=False)
        .agg(
            comments=("comment", "count"),
            avg_words=("word_count", "mean"),
        )
        .sort_values(["comments", "course_code"], ascending=[False, True])
    )

    comments_by_role = (
        comments.groupby(["role"], as_index=False)
        .agg(
            comments=("comment", "count"),
            avg_words=("word_count", "mean"),
        )
    )

    comments_export = comments.drop(columns=["tokens"])

    comments_export.to_csv(OUTPUT_DIR / "comments_full.csv", index=False)
    word_counts.to_csv(OUTPUT_DIR / "comment_word_counts.csv", index=False)
    bigram_counts.to_csv(OUTPUT_DIR / "comment_bigram_counts.csv", index=False)
    comments_by_term.to_csv(OUTPUT_DIR / "comments_by_term.csv", index=False)
    comments_by_course.to_csv(OUTPUT_DIR / "comments_by_course.csv", index=False)
    comments_by_role.to_csv(OUTPUT_DIR / "comments_by_role.csv", index=False)

    print(f"Comments analyzed: {len(comments)}")
    print("\nTop 25 words:")
    print(word_counts.head(25).to_string(index=False))

    print("\nTop 25 bigrams:")
    print(bigram_counts.head(25).to_string(index=False))

    print("\nComments by role:")
    print(comments_by_role.to_string(index=False))

    print("\nRole validation:")
    print(comments["role"].value_counts(dropna=False))

    print("\nMissing role observations:")
    print(comments.loc[
        comments["role"].isna(),
        ["source_file", "comment_number"]
    ].to_string(index=False))
if __name__ == "__main__":
    main()