from pathlib import Path
import re

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "Supply chain & Logistics Analytics cleaned datasets"
AUDIT_FILE = ROOT_DIR / "dataset_cleaning_audit.csv"
SOURCE_WORKBOOK = ROOT_DIR / "Supply chain & Logistics Analytics.xlsx"

NUMERIC_COLUMNS = {
    "rating",
    "lead_time_days",
    "quantity",
    "discount",
    "capacity_units",
    "stock_on_hand",
    "reorder_point",
    "safety_stock",
    "distance_km",
    "delay_days",
    "freight_cost",
    "unit_price",
    "weight_kg",
    "on_time_pct",
    "cost_per_km",
    "resolution_days",
}

NON_NEGATIVE_COLUMNS = NUMERIC_COLUMNS - {"rating"}


def normalize_column_name(column):
    name = str(column).replace("\ufeff", "").strip()
    name = re.sub(r"\W+", "_", name).strip("_").lower()
    return name


def clean_dataset(path, source_frame=None):
    if source_frame is not None:
        raw = source_frame.copy()
    else:
        raw = pd.read_csv(path, encoding="utf-8-sig")
    original_column_count = len(raw.columns)

    raw.columns = [normalize_column_name(column) for column in raw.columns]
    usable_columns = [
        column
        for column in raw.columns
        if column
        and not column.startswith("unnamed")
    ]
    raw = raw.loc[:, usable_columns]

    # Make normalized names unique if a malformed CSV contains duplicate headers.
    normalized = {}
    unique_columns = []
    for column in raw.columns:
        count = normalized.get(column, 0)
        unique_columns.append(column if count == 0 else f"{column}_{count + 1}")
        normalized[column] = count + 1
    raw.columns = unique_columns

    blank_rows = int(raw.isna().all(axis=1).sum())
    raw = raw.dropna(how="all")

    for column in raw.select_dtypes(include=["object", "string"]).columns:
        raw[column] = raw[column].astype("string").str.strip()
        raw[column] = raw[column].replace(
            {"": pd.NA, "NA": pd.NA, "N/A": pd.NA, "NULL": pd.NA},
            regex=False,
        )

    invalid_dates = 0
    for column in raw.columns:
        if "date" in column:
            original = raw[column]
            parsed = pd.to_datetime(original, errors="coerce")
            invalid_dates += int((parsed.isna() & original.notna()).sum())
            raw[column] = parsed.dt.normalize()

    for column in raw.columns:
        if column in NUMERIC_COLUMNS:
            numeric = pd.to_numeric(raw[column], errors="coerce")
            if column in NON_NEGATIVE_COLUMNS:
                numeric = numeric.mask(numeric < 0)
            raw[column] = numeric

    duplicate_rows = int(raw.duplicated().sum())
    raw = raw.drop_duplicates().reset_index(drop=True)

    raw.to_csv(path, index=False, encoding="utf-8-sig")

    audit = {
        "Dataset": path.name,
        "Rows": len(raw),
        "Columns": len(raw.columns),
        "Extra columns removed": original_column_count - len(raw.columns),
        "Blank rows removed": blank_rows,
        "Duplicate rows removed": duplicate_rows,
        "Invalid dates": invalid_dates,
        "Missing cells retained": int(raw.isna().sum().sum()),
    }
    return audit


def clean_all_datasets():
    if not DATA_DIR.is_dir():
        raise FileNotFoundError(f"Dataset folder not found: {DATA_DIR}")

    csv_files = sorted(DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in: {DATA_DIR}")

    audit_rows = []
    for path in csv_files:
        source_frame = None
        if path.name == "suppliers.csv" and SOURCE_WORKBOOK.is_file():
            source_frame = pd.read_excel(
                SOURCE_WORKBOOK,
                sheet_name="suppliers",
            )
        audit_rows.append(clean_dataset(path, source_frame=source_frame))
    audit = pd.DataFrame(audit_rows)
    audit.to_csv(AUDIT_FILE, index=False)
    print(audit.to_string(index=False))
    print(f"\nCleaned {len(csv_files)} CSV files.")
    print(f"Audit saved to: {AUDIT_FILE}")


if __name__ == "__main__":
    clean_all_datasets()
