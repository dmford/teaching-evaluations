from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed"


def build_inventory():
    records = []

    for path in sorted(RAW_DIR.rglob("*.pdf")):
        relative = path.relative_to(RAW_DIR)

        if "all_stats" in relative.parts:
            continue

        filename = path.stem.lower()

        if "stats" in filename:
            document_type = "stats"
        elif "comments" in filename:
            document_type = "comments"
        else:
            document_type = "unknown"

        records.append({
            "institution": relative.parts[0],
            "folder": path.parent.name,
            "filename": path.name,
            "document_type": document_type,
            "relative_path": relative.as_posix(),
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    inventory = build_inventory()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    inventory.to_csv(OUTPUT_DIR / "inventory.csv", index=False)

    print("\nPDF inventory:")
    print(inventory.groupby(
        ["institution", "document_type"]
    ).size())

    print("\nPDFs by folder:")
    print(inventory.groupby("folder").size())

    print(f"\nTotal PDFs: {len(inventory)}")

    unknown = inventory[inventory["document_type"] == "unknown"]

    if not unknown.empty:
        print("\nUnclassified files:")
        print(unknown["relative_path"].to_string(index=False))
