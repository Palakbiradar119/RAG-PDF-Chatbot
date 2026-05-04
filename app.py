import streamlit as st
import pandas as pd
from fpdf import FPDF
import tempfile, os
from rag_engine import process_pdfs, get_answer

st.set_page_config(page_title="AI Recruitment Assistant", page_icon="🤖", layout="wide")

st.title("🤖 AI Recruitment Assistant")
st.caption("Batch process resumes · Skills gap analysis · Download reports")

with st.sidebar:
    st.header("Settings")
    st.info("Model: LLaMA 3 (Groq)\nRetriever: MMR\nChunk size: 800")

# --- File Upload ---
st.subheader("Upload Resumes")
uploaded_files = st.file_uploader(
    "Upload multiple resumes (PDF)", 
    type="pdf", 
    accept_multiple_files=True
)

jd = st.text_area("Paste Job Description (optional but recommended)", height=120)

if uploaded_files and st.button("Process All Resumes", type="primary"):
    with st.spinner(f"Processing {len(uploaded_files)} resumes..."):
        with tempfile.TemporaryDirectory() as tmpdir:
            paths = []
            for f in uploaded_files:
                p = os.path.join(tmpdir, f.name)
                with open(p, "wb") as out:
                    out.write(f.read())
                paths.append(p)
            st.session_state.rag_chain = process_pdfs(paths)
            st.session_state.file_names = [f.name for f in uploaded_files]
    st.success(f"✅ {len(uploaded_files)} resumes processed!")

# --- Quick Action Buttons ---
if "rag_chain" in st.session_state:
    st.divider()
    st.subheader("Quick Analysis")
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Score All Candidates"):
            with st.spinner("Scoring..."):
                q = "Give each resume a score out of 10 with reasons. List them clearly."
                st.session_state.last_answer = get_answer(st.session_state.rag_chain, q)

    with col2:
        if st.button("Skills Gap Analysis"):
            with st.spinner("Analyzing gaps..."):
                jd_part = f"against this job description: {jd}" if jd else "against a typical software/business role"
                q = f"For each candidate, identify the top 3 missing skills {jd_part}. Be specific."
                st.session_state.last_answer = get_answer(st.session_state.rag_chain, q)

    with col3:
        if st.button("Who to Hire?"):
            with st.spinner("Deciding..."):
                q = "Compare all candidates and give a final hiring recommendation with clear reasoning."
                st.session_state.last_answer = get_answer(st.session_state.rag_chain, q)

    # --- Custom Question ---
    st.divider()
    st.subheader("Ask a Custom Question")
    question = st.text_input("Ask anything about the resumes...")
    if st.button("Get Answer") and question:
        with st.spinner("Thinking..."):
            st.session_state.last_answer = get_answer(st.session_state.rag_chain, question)

    # --- Show Answer ---
    if "last_answer" in st.session_state:
        st.divider()
        st.subheader("Analysis Result")
        st.markdown(st.session_state.last_answer)

        # --- Download Buttons ---
        st.divider()
        st.subheader("Download Report")
        col_a, col_b = st.columns(2)

        with col_a:
            # CSV Download
            df = pd.DataFrame({
                "Question": [question if "question" in dir() else "Analysis"],
                "Answer": [st.session_state.last_answer]
            })
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV Report",
                data=csv,
                file_name="recruitment_report.csv",
                mime="text/csv"
            )

        with col_b:
            # PDF Download
            def generate_pdf(text):
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 16)
                pdf.cell(0, 10, "AI Recruitment Assistant Report", ln=True)
                pdf.set_font("Helvetica", size=11)
                pdf.ln(5)
                for line in text.split("\n"):
                    pdf.multi_cell(0, 8, line)
                return pdf.output()

            pdf_bytes = generate_pdf(st.session_state.last_answer)
            st.download_button(
                label="Download PDF Report",
                data=bytes(pdf_bytes),
                file_name="recruitment_report.pdf",
                mime="application/pdf"
            )