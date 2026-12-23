"""Vercel Python ASGI entrypoint for CancerTrial AI demo API."""
from __future__ import annotations

from typing import Literal
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="CancerTrial AI API", version="0.1.0")
API_URL = "https://clinicaltrials.gov/api/v2/studies"

class MatchRequest(BaseModel):
    cancer_type: Literal["Breast cancer", "Lung cancer", "Colorectal cancer", "Prostate cancer", "Ovarian cancer"]
    biomarker: str = Field(default="", max_length=120)
    research_context: str = Field(default="", max_length=1200)
    limit: int = Field(default=40, ge=10, le=60)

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
        rows.append({"nct_id": nct, "title": title, "status": status.get("overallStatus", "Not reported"), "text": text, "eligibility_excerpt": criteria[:1200], "url": f"https://clinicaltrials.gov/study/{nct}"})

    if not rows:
        return {"results": [], "notice": "No study records were returned for this query."}
    try:
        corpus = [r["text"] for r in rows]
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=12000)
        matrix = vectorizer.fit_transform(corpus + [profile])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    except ValueError:
        scores = [0.0] * len(rows)
    for row, score in zip(rows, scores):
        row["similarity_score"] = round(float(score), 4)
        row.pop("text", None)
    ranked = sorted(rows, key=lambda item: item["similarity_score"], reverse=True)[:10]
    return {"results": ranked, "notice": "Text similarity is for research discovery only; it does not establish eligibility or provide medical advice. Verify every record with a qualified clinician and the official trial page."}
