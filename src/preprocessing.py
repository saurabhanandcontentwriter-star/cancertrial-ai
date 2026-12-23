"""Clean public study text for baseline retrieval."""
from __future__ import annotations
import re
from pathlib import Path
import pandas as pd
INPUT_PATH=Path("data/raw/clinical_trials.csv")
OUTPUT_PATH=Path("data/processed/processed_trials.csv")

def clean_text(value: object) -> str:
    if pd.isna(value): return ""
    text=str(value).lower()
    text=re.sub(r"<[^>]+>"," ",text)
    return re.sub(r"\s+"," ",text).strip()

def preprocess() -> pd.DataFrame:
    if not INPUT_PATH.exists(): raise FileNotFoundError(f"{INPUT_PATH} not found; run python -m src.data_collection first")
    df=pd.read_csv(INPUT_PATH).fillna("")
    for col in ("title","summary","eligibility","conditions"):
        if col not in df.columns: df[col]=""
        df[col]=df[col].map(clean_text)
    df=df.drop_duplicates(subset=["nct_id"])
    df["search_text"]=(df["title"]+" "+df["conditions"]+" "+df["summary"]+" "+df["eligibility"]).str.strip()
    OUTPUT_PATH.parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(OUTPUT_PATH,index=False)
    print(f"Processed {len(df)} studies into {OUTPUT_PATH}")
    return df

if __name__ == "__main__": preprocess()
