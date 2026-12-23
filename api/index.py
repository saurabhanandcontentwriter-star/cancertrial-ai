"""Lightweight Vercel ASGI endpoint for public trial discovery."""
from __future__ import annotations
from collections import Counter
import math
import re
from typing import Literal
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="CancerTrial AI API", version="0.2.0")
API_URL = "https://clinicaltrials.gov/api/v2/studies"

class MatchRequest(BaseModel):
    cancer_type: Literal["Breast cancer", "Lung cancer", "Colorectal cancer", "Prostate cancer", "Ovarian cancer"]
    biomarker: str = Field(default="", max_length=120)
    research_context: str = Field(default="", max_length=1200)
    limit: int = Field(default=40, ge=10, le=60)

def tokens(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))

def cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    dot = sum(value * b.get(term, 0) for term, value in a.items())
    norm_a = math.sqrt(sum(value * value for value in a.values()))
    norm_b = math.sqrt(sum(value * value for value in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "CancerTrial AI", "mode": "research-demo"}

@app.post("/api/match")
def match_trials(request: MatchRequest):
    profile = " ".join(x.strip() for x in (request.cancer_type, request.biomarker, request.research_context) if x.strip())
    try:
        response = requests.get(
            API_URL,
            params={"query.cond": request.cancer_type, "pageSize": request.limit, "format": "json"},
            timeout=8,
        )
        response.raise_for_status()
        studies = response.json().get("studies", [])
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail="ClinicalTrials.gov could not be reached. Please retry.") from exc

    query = tokens(profile)
    rows = []
    for study in studies:
        p = study.get("protocolSection", {})
        ident = p.get("identificationModule", {})
        status = p.get("statusModule", {})
        cond = p.get("conditionsModule", {})
        desc = p.get("descriptionModule", {})
        eligibility = p.get("eligibilityModule", {})
        nct = ident.get("nctId", "")
        title = ident.get("briefTitle", "")
        summary = desc.get("briefSummary", "")
        criteria = eligibility.get("eligibilityCriteria", "")
        text = " ".join([title, " ".join(cond.get("conditions", [])), summary, criteria])
        rows.append({
            "nct_id": nct,
            "title": title,
            "status": status.get("overallStatus", "Not reported"),
            "similarity_score": round(cosine(query, tokens(text)), 4),
            "eligibility_excerpt": criteria[:1200],
            "url": f"https://clinicaltrials.gov/study/{nct}",
        })
    rows.sort(key=lambda item: item["similarity_score"], reverse=True)
    return {
        "results": rows[:10],
        "notice": "Keyword-overlap ranking is for research discovery only; it does not establish eligibility or provide medical advice. Verify every record with a qualified clinician and the official trial page.",
    }
