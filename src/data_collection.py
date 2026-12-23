"""Download public study metadata from ClinicalTrials.gov API v2."""
from __future__ import annotations
import time
from pathlib import Path
from typing import Any
import pandas as pd
import requests
BASE_URL = "https://clinicaltrials.gov/api/v2/studies"
OUTPUT_PATH = Path("data/raw/clinical_trials.csv")

def nested(data: dict[str, Any], *keys: str, default: Any = "") -> Any:
    value: Any = data
    for key in keys:
        if not isinstance(value, dict): return default
        value = value.get(key)
    return default if value is None else value

def fetch_trials(cancer_type: str = "breast cancer", limit: int = 300) -> pd.DataFrame:
    if limit < 1: raise ValueError("limit must be at least 1")
    rows: list[dict[str, Any]] = []
    token = None
    with requests.Session() as session:
        while len(rows) < limit:
            params: dict[str, Any] = {"query.cond": cancer_type, "pageSize": min(100, limit-len(rows)), "format": "json"}
            if token: params["pageToken"] = token
            response = session.get(BASE_URL, params=params, timeout=45)
            response.raise_for_status()
            payload = response.json()
            for study in payload.get("studies", []):
                p = study.get("protocolSection", {})
                nct = nested(p, "identificationModule", "nctId")
                conditions = nested(p, "conditionsModule", "conditions", default=[])
                rows.append({"nct_id": nct, "title": nested(p,"identificationModule","briefTitle"), "status": nested(p,"statusModule","overallStatus"), "conditions": "; ".join(conditions or []), "eligibility": nested(p,"eligibilityModule","eligibilityCriteria"), "min_age": nested(p,"eligibilityModule","minimumAge"), "max_age": nested(p,"eligibilityModule","maximumAge"), "summary": nested(p,"descriptionModule","briefSummary"), "url": f"https://clinicaltrials.gov/study/{nct}"})
                if len(rows) >= limit: break
            token = payload.get("nextPageToken")
            if not token: break
            time.sleep(0.25)
    df = pd.DataFrame(rows).drop_duplicates(subset=["nct_id"])
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved {len(df)} studies to {OUTPUT_PATH}")
    return df

if __name__ == "__main__": fetch_trials()
