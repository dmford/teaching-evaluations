from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

df = pd.read_csv(
    DATA_DIR / "thematic_coding_template.csv",
    keep_default_na=False,
)

sample = pd.concat([
    df[df["role"] == "TA"].sample(n=25, random_state=42),
    df[df["role"] == "instructor"].sample(n=5, random_state=42),
])

sample = sample.sample(
    frac=1, random_state=42
).reset_index(drop=True)

sample.insert(0, "validation_id", range(1, len(sample) + 1))

sample.to_csv(
    DATA_DIR / "validation_sample.csv",
    index=False,
)

print(f"Validation comments: {len(sample)}")
print(sample["role"].value_counts())
