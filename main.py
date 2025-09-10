import streamlit as st
import pdfplumber
import json
import re
import pandas as pd
import altair as alt
from langchain.chains import LLMChain, SequentialChain
from langchain.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

# -----------------------
# JSON Cleaner
# -----------------------
def clean_json(text):
    text = re.sub(r"^[^{]*", "", text)
    text = re.sub(r"[^}]*$", "", text)
    while text.endswith("}}"):
        text = text[:-1]
    return text

# -----------------------
# URL Extraction
# -----------------------
def extract_urls(text):
    url_pattern = r"(https?://[^\s]+)"
    return re.findall(url_pattern, text)

# -----------------------
# Streamlit UI
# -----------------------
st.set_page_config(page_title="HR Resume Analyzer", layout="wide")
st.title("📄 HR Resume Analyzer (with LangChain Chains)")

st.markdown("""
Upload resumes and paste the job description.
The app will:
1. Extract **skills** automatically.
2. Run **HR analysis** (strengths, weaknesses, behavioral insights, compatibility).
3. Show **JSON results + visual dashboards**.
""")

# File uploader
uploaded_files = st.file_uploader("Upload Resume(s) (PDF)", type="pdf", accept_multiple_files=True)
job_description = st.text_area("Paste Job Description")

if uploaded_files and job_description:

    # -----------------------
    # Extract text & links
    # -----------------------
    resumes_text_list = []
    for file in uploaded_files:
        with pdfplumber.open(file) as pdf:
            resume_text = ""
            for page in pdf.pages:
                resume_text += page.extract_text() or ""
        links_found = extract_urls(resume_text)
        resumes_text_list.append({"filename": file.name, "text": resume_text, "links_found": links_found})

    st.success(f"✅ Extracted {len(uploaded_files)} resume(s)")

    # -----------------------
    # Model
    # -----------------------
    model = ChatOllama(model="llama3.2", temperature=0.7, max_retries=3)

    # -----------------------
    # 1️⃣ Skill Extraction Chain
    # -----------------------
    skill_prompt = ChatPromptTemplate.from_template("""
Extract all skills (primary and supporting) from the resume as a JSON array.

Resume:
{resume_text}
""")
    skill_chain = LLMChain(llm=model, prompt=skill_prompt, output_key="extracted_skills")

    # -----------------------
    # 2️⃣ HR Analysis Chain
    # -----------------------
    hr_prompt = ChatPromptTemplate.from_template("""
You are an HR expert.

Analyze the resume using these extracted skills: {extracted_skills}.
Compare with the job description.

Return strictly valid JSON in this structure:
{{
  "candidate_name": "<Candidate Name>",
  "skills_analysis": [
    {{
      "skill": "<Skill Name>",
      "type": "<Primary/Supporting>",
      "proficiency": "<0-100>",
      "strengths": ["<strength1>", "<strength2>"],
      "weaknesses": ["<weakness1>", "<weakness2>"]
    }}
  ],
  "matched_primary_skills": ["<skill1>", "<skill2>"],
  "missing_primary_skills": ["<skill3>", "<skill4>"],
  "experience_years": "<years>",
  "education_level": "<highest degree>",
  "behavioral_insights": ["<insight1>", "<insight2>"],
  "job_compatibility": {{
    "score": "<0-100>",
    "explanation": "<reasoning>"
  }},
  "links_found": {links_found}
}}

Resume:
{resume_text}

Job Description:
{job_description}
""")
    hr_chain = LLMChain(llm=model, prompt=hr_prompt, output_key="hr_analysis")

    # -----------------------
    # Sequential Chain
    # -----------------------
    resume_analyzer_chain = SequentialChain(
        chains=[skill_chain, hr_chain],
        input_variables=["resume_text", "job_description", "links_found"],
        output_variables=["hr_analysis"],
        verbose=True
    )

    # -----------------------
    # Run Analysis
    # -----------------------
    if st.button("Analyze Resume(s)"):
        all_results = []

        for resume in resumes_text_list:
            with st.spinner(f"Analyzing {resume['filename']}..."):
                try:
                    result = resume_analyzer_chain.invoke({
                        "resume_text": resume["text"],
                        "job_description": job_description,
                        "links_found": resume["links_found"]
                    })

                    cleaned = clean_json(result["hr_analysis"])
                    parsed = json.loads(cleaned)
                    all_results.append({"filename": resume["filename"], "analysis": parsed})

                except json.JSONDecodeError as e:
                    st.error(f"❌ JSON Parse Error for {resume['filename']}: {e}")
                    st.text_area(f"Raw Output ({resume['filename']})", result["hr_analysis"], height=300)
                except Exception as e:
                    st.error(f"❌ Error analyzing {resume['filename']}: {e}")

        # -----------------------
        # Display Results
        # -----------------------
        st.subheader("📊 Resume Analysis Results")
        for result in all_results:
            st.markdown(f"### {result['filename']}")
            st.json(result['analysis'])

        # -----------------------
        # Visualization: Compatibility
        # -----------------------
        st.subheader("📈 Job Compatibility Scores")
        scores = [
            {"Candidate": r['filename'], "Compatibility Score": r['analysis']['job_compatibility']['score']}
            for r in all_results
        ]
        df_scores = pd.DataFrame(scores)
        if not df_scores.empty:
            chart = alt.Chart(df_scores).mark_bar().encode(
                x='Candidate',
                y='Compatibility Score',
                tooltip=['Candidate', 'Compatibility Score']
            )
            st.altair_chart(chart, use_container_width=True)

        # -----------------------
        # Visualization: Skills Heatmap
        # -----------------------
        st.subheader("🔥 Skill Match Heatmap")
        heatmap_data = []
        for r in all_results:
            for skill_entry in r['analysis']['skills_analysis']:
                heatmap_data.append({
                    "Candidate": r['filename'],
                    "Skill": skill_entry['skill'],
                    "Proficiency": skill_entry['proficiency']
                })

        if heatmap_data:
            df_heat = pd.DataFrame(heatmap_data)
            heatmap_chart = alt.Chart(df_heat).mark_rect().encode(
                x='Candidate',
                y='Skill',
                color='Proficiency:Q',
                tooltip=['Candidate', 'Skill', 'Proficiency']
            )
            st.altair_chart(heatmap_chart, use_container_width=True)
