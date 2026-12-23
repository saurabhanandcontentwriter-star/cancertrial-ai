"""Streamlit research dashboard for synthetic/demo profiles only."""
from pathlib import Path
import sys
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from src.matching_engine import TrialMatcher
DATA=ROOT/"data"/"processed"/"processed_trials.csv"
st.set_page_config(page_title="CancerTrial AI",page_icon="🧬",layout="wide")
st.title("🧬 CancerTrial AI")
st.caption("Public clinical-trial discovery research prototype")
st.warning("Research prototype only. Similarity ranking does not establish eligibility or provide medical advice. Use synthetic/demo profiles only; clinicians must verify official trial records.")
cancer=st.selectbox("Cancer type",["Breast cancer","Lung cancer","Colorectal cancer","Prostate cancer","Ovarian cancer"])
biomarker=st.text_input("Biomarker (optional)",placeholder="e.g. HER2-positive")
context=st.text_area("Additional research context (no identifiable patient information)")
if st.button("Search public trials",type="primary"):
    if not DATA.exists(): st.error("Dataset missing. Run python -m src.data_collection and python -m src.preprocessing first.")
    else:
        try:
            results=TrialMatcher(DATA).match(" ".join(x for x in (cancer,biomarker,context) if x),10)
            st.subheader("Ranked trial records")
            st.caption("Similarity score is a text-retrieval score, not a probability of eligibility.")
            st.dataframe(results.drop(columns=["eligibility"],errors="ignore"),use_container_width=True,hide_index=True)
            for _,row in results.iterrows():
                with st.expander(f"{row.get('nct_id','Study')} — {row.get('title','')}"):
                    st.write("**Status:**",row.get("status","Not available"))
                    st.write("**Eligibility text — verify the official record:**"); st.write(row.get("eligibility","Not available"))
                    url=row.get("url","")
                    if isinstance(url,str) and url.startswith("https://clinicaltrials.gov/"): st.markdown(f"[Open official trial record]({url})")
