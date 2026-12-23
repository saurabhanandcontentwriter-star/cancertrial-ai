"""Metrics for expert-labelled information-retrieval tests, not clinical validation."""
from collections.abc import Sequence

def precision_at_k(ranked_ids: Sequence[str],relevant_ids: set[str],k: int=5)->float:
    if k<1: raise ValueError("k must be positive")
    top=list(ranked_ids[:k])
    return sum(x in relevant_ids for x in top)/len(top) if top else 0.0

def recall_at_k(ranked_ids: Sequence[str],relevant_ids: set[str],k: int=10)->float:
    if k<1: raise ValueError("k must be positive")
    return sum(x in relevant_ids for x in ranked_ids[:k])/len(relevant_ids) if relevant_ids else 0.0

if __name__=="__main__":
    ranked=["NCT0001","NCT0002","NCT0003"]; relevant={"NCT0001","NCT0003"}
    print(f"Precision@3: {precision_at_k(ranked,relevant,3):.3f}")
    print(f"Recall@3: {recall_at_k(ranked,relevant,3):.3f}")
