import streamlit as st
import pdfplumber
from groq import Groq
from dotenv import load_dotenv
import os

# ==========================
# Load Environment Variables
# ==========================
load_dotenv()

# ==========================
# Groq Client
# ==========================
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# ==========================
# Page Config
# ==========================
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# ==========================
# Custom CSS
# ==========================
st.markdown("""
<style>

/* Background */
.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
}
/* Main Title */
.main-title {
    text-align: center;
    font-size: 45px;
    font-weight: bold;
    color: white;
    margin-top: 10px;
}

/* Subtitle */
.subtitle {
    text-align: center;
    font-size: 18px;
    color: white;
    margin-bottom: 30px;
}

/* Upload Box */
[data-testid="stFileUploader"] {
    background-color: black;
    padding: 15px;
    border-radius: 12px;
    border: 2px dashed #4CAF50;
}

/* Text Input */
.stTextInput > div > div > input {
    border-radius: 10px;
    border: 2px solid #4CAF50;
}

/* Button */
.stButton > button {
    background-color: #4CAF50;
    color: white;
    font-size: 18px;
    border-radius: 10px;
    border: none;
    width: 100%;
    padding: 12px;
}

.stButton > button:hover {
    background-color: #45a049;
}

/* Analysis Box */
.analysis-box {
    background: transparent;

    padding: 25px;
    border-radius: 15px;

    margin-top: 20px;

    box-shadow: none;
}
</style>
""", unsafe_allow_html=True)

# ==========================
# Header
# ==========================
st.markdown("""
<div class="main-title">
📄 AI Resume Analyzer
</div>

<div class="subtitle">
Upload your resume and get ATS score, strengths, weaknesses, skill analysis, and improvement suggestions.
</div>
""", unsafe_allow_html=True)

# ==========================
# PDF Extraction Function
# ==========================
def extract_text_from_pdf(uploaded_file):
    text = ""

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text

# ==========================
# Resume Analysis Function
# ==========================
def analyze_resume(resume_text, job_role):

    prompt = f"""
You are a professional HR recruiter and ATS scanner.

Analyze the following resume for the role of:
{job_role}

Resume:
{resume_text}

Provide:

# ATS Score (0-100)

# Resume Summary

# Technical Skills

# Soft Skills

# Strengths

# Weaknesses

# Missing Skills

# Improvement Suggestions

# Interview Preparation Tips

Format the output properly with headings and bullet points.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=2000
    )

    return response.choices[0].message.content

# ==========================
# Job Role Input
# ==========================
job_role = st.text_input(
    "🎯 Target Job Role",
    placeholder="Example: Data Scientist"
)

# ==========================
# Resume Upload
# ==========================
uploaded_file = st.file_uploader(
    "📂 Upload Resume (PDF)",
    type=["pdf"]
)

# ==========================
# Process Resume
# ==========================
if uploaded_file is not None:

    with st.spinner("Extracting resume text..."):
        resume_text = extract_text_from_pdf(uploaded_file)

    st.success("✅ Resume uploaded successfully!")

    with st.expander("📄 View Extracted Resume"):
        st.text_area(
            "Resume Content",
            resume_text,
            height=300
        )

    if st.button("🚀 Analyze Resume"):

        if not job_role:
            st.warning("Please enter a target job role.")
        else:

            with st.spinner("Analyzing Resume..."):

                analysis = analyze_resume(
                    resume_text,
                    job_role
                )

            st.success("Analysis Complete!")

            # Dashboard Metrics
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Resume Uploaded", "✅")

            with col2:
                st.metric("Job Role", job_role)

            with col3:
                st.metric("Status", "Analyzed")

            # Analysis Report
            st.markdown(
                f"""
                <div class="analysis-box">
                    {analysis}
                </div>
                """,
                unsafe_allow_html=True
            )

# ==========================
# Footer
# ==========================
st.markdown("---")
st.markdown(
    "<center>🚀 Built with Streamlit + Groq AI</center>",
    unsafe_allow_html=True
)
