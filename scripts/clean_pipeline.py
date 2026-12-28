from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

DATE_COLS_MAP = {
    "campaign_attribution": ["conversion_date"],
    "inventory_snapshots": ["snapshot_date"],
    "marketing_campaign_spend": ["report_date"],
    "olist_closed_deals_dataset": ["won_date"],
    "product_cost_history": ["effective_date"],
    "refunds_returns": ["return_date"],
    "synthetic_order_bridge": ["order_date"],
}

BOOL_LIKE_COLS = {
    "olist_closed_deals_dataset": ["has_company", "has_gtin"],
}


def clean_dataset(name: str, df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    # 1. Normalize column names
    out.columns = [c.strip().lower() for c in out.columns]

    # 2. Trim whitespace on string columns
    str_cols = out.select_dtypes(include=["object", "string"]).columns
    for col in str_cols:
        out[col] = out[col].apply(lambda v: v.strip() if isinstance(v, str) else v)

    # 3. Parse known dates to ISO format (YYYY-MM-DD)
    for col in DATE_COLS_MAP.get(name, []):
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce").dt.strftime("%Y-%m-%d")

    # 4. Normalize boolean-like columns without dropping nulls
    for col in BOOL_LIKE_COLS.get(name, []):
        if col in out.columns:
            out[col] = (
                out[col]
                .astype(str)
                .str.strip()
                .str.lower()
                .replace({"true": "true", "false": "false", "1": "true", "0": "false", "nan": pd.NA})
            )

    # 5. Drop exact duplicate rows only (keep partial/key duplicates for audit)
    out = out.drop_duplicates()

    return out


def run_pipeline() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw_files = sorted(RAW_DIR.glob("*.csv"))
    if not raw_files:
        raise FileNotFoundError(f"No CSV files found in {RAW_DIR}")

    for path in raw_files:
        name = path.stem
        raw_df = pd.read_csv(path)
        cleaned_df = clean_dataset(name, raw_df)

        cleaned_path = CLEAN_DIR / f"{name}_cleaned.csv"
        processed_path = PROCESSED_DIR / f"{name}_processed.csv"

        cleaned_df.to_csv(cleaned_path, index=False)
        cleaned_df.to_csv(processed_path, index=False)
        print(f"[OK] {name}: {len(cleaned_df)} rows -> cleaned & processed")


if __name__ == "__main__":
    run_pipeline()