# CancerTrial AI

AI-powered cancer clinical-trial discovery and matching research prototype.

## Purpose
Discover public cancer clinical-trial records and rank them against a research profile. This is a retrieval prototype, not a medical device, diagnostic tool, treatment recommender, or eligibility decision system. Similarity scores do not establish eligibility. Clinicians must verify every result against the current official record.

## Stack
Python, Pandas, Requests, scikit-learn, Streamlit.

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-local.txt
```

## Download and prepare public trial data
```bash
python -m src.data_collection
python -m src.preprocessing
```

## Run dashboard
```bash
streamlit run app/dashboard.py
```

Initial development query: breast cancer. Raw and processed datasets are excluded from Git because they can be regenerated from the public API.

## Data source
[ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api)

## Safety and privacy
Use synthetic/demo profiles only. Do not enter identifiable patient information. Future patient-data work requires appropriate institutional authorization, privacy safeguards, ethics review where applicable, and clinical oversight. Text similarity is not a clinical eligibility assessment.

## Project structure
```text
app/dashboard.py
src/data_collection.py
src/preprocessing.py
src/matching_engine.py
src/evaluation.py
data/raw/.gitkeep
data/processed/.gitkeep
models/.gitkeep
requirements.txt
```

No license has been selected. All rights reserved by default until one is added.
