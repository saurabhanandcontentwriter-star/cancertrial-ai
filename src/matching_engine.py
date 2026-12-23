"""TF-IDF retrieval; similarity scores are not eligibility probabilities."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
class TrialMatcher:
    REQUIRED={"nct_id","title","search_text"}
    def __init__(self,data_path: str|Path="data/processed/processed_trials.csv") -> None:
        self.df=pd.read_csv(data_path).fillna("")
        missing=self.REQUIRED.difference(self.df.columns)
        if missing: raise ValueError(f"Missing required columns: {sorted(missing)}")
        self.df["search_text"]=self.df["search_text"].astype(str)
        self.vectorizer=TfidfVectorizer(stop_words="english",ngram_range=(1,2),max_features=20000,sublinear_tf=True)
        self.matrix=self.vectorizer.fit_transform(self.df["search_text"])
    def match(self,profile: str,top_n: int=10)->pd.DataFrame:
        if not profile or not profile.strip(): raise ValueError("profile must not be empty")
        if top_n<1: raise ValueError("top_n must be at least 1")
        scores=cosine_similarity(self.vectorizer.transform([profile]),self.matrix).ravel()
        result=self.df.copy(); result["similarity_score"]=scores
        result=result.sort_values("similarity_score",ascending=False).head(top_n)
        cols=[c for c in ("nct_id","title","status","min_age","max_age","similarity_score","url","eligibility") if c in result]
        return result[cols].reset_index(drop=True)
