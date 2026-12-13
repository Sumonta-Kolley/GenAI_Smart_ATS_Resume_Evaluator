# app.py
# Smart ATS Resume Tracking & Evaluation app using Google Gemini (google-genai) and PyPDF2.

import html
import json
import os
import re
from pathlib import Path

import PyPDF2
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ======================================
# ENVIRONMENT & FORMAL THEME TOKENS
# ======================================
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

THEME = {
    "navy": "#1E3A8A",
    "royal": "#1E40AF",
    "cobalt": "#2563EB",
    "sky_tint": "#EFF6FF",
    "slate_dark": "#0F172A",
    "slate_body": "#334155",
    "slate_muted": "#64748B",
    "border": "#CBD5E1",
    "emerald": "#065F46",
    "emerald_accent": "#047857",
    "emerald_tint": "#ECFDF5",
    "amber": "#B45309",
    "amber_tint": "#FFFBEB",
    "crimson": "#9F1239",
    "crimson_tint": "#FFF1F2",
}


# ======================================
# PAGE CONFIGURATION
# ======================================
st.set_page_config(
    page_title="Smart ATS • Resume Evaluator",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ======================================
# CORE PDF, PROMPT & GEMINI LOGIC
# ======================================
def input_pdf_text(uploaded_file):
    """Extract readable text and page count from an uploaded PDF file."""
    uploaded_file.seek(0)
    reader = PyPDF2.PdfReader(uploaded_file)

    if reader.is_encrypted:
        raise ValueError("This PDF is password-protected. Please upload an unlocked PDF.")

    pages_text = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        if extracted.strip():
            pages_text.append(extracted.strip())

    full_text = "\n\n".join(pages_text).strip()
    if not full_text:
        raise ValueError(
            "No extractable text was found in this PDF. Please upload a text-based PDF rather than a scanned image."
        )

    return full_text, len(reader.pages)


def build_ats_prompt(resume_text, jd):
    """Build a structured ATS evaluation prompt populated with resume and JD."""
    return f"""
Act as a skilled and experienced Application Tracking System (ATS) specialist
with deep expertise across software engineering, data science, data analytics,
and big data engineering.

Evaluate the candidate's resume against the target job description in a competitive
hiring market. Calculate an accurate JD match percentage, identify specific missing
skills or keywords from the job description, and provide a concise, actionable
profile summary to improve ATS compatibility.

Resume:
\"\"\"
{resume_text}
\"\"\"

Job Description:
\"\"\"
{jd}
\"\"\"

Respond ONLY with a valid JSON object matching this exact structure:
{{
  "JD Match": "85%",
  "MissingKeywords": ["keyword1", "keyword2"],
  "Profile Summary": "Concise evaluation and concrete improvement suggestions."
}}
""".strip()


def get_gemini_response(prompt, model_name=DEFAULT_MODEL):
    """Call Google Gemini via google-genai SDK and return response text."""
    if not API_KEY:
        raise RuntimeError(
            "API key is missing. Set GOOGLE_API_KEY (or GEMINI_API_KEY) in your .env file."
        )

    client = genai.Client(api_key=API_KEY)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3,
            max_output_tokens=2048,
            response_mime_type="application/json",
        ),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")
    return response.text


def parse_ats_response(raw_text):
    """Parse Gemini's JSON response cleanly, handling optional markdown code fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    raw_match = str(data.get("JD Match", "0%")).strip()
    score_search = re.search(r"(\d+(?:\.\d+)?)", raw_match)
    score_val = int(round(float(score_search.group(1)))) if score_search else 0
    score_val = max(0, min(100, score_val))

    keywords = data.get("MissingKeywords", [])
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",") if k.strip()]
    elif isinstance(keywords, list):
        keywords = [str(k).strip() for k in keywords if str(k).strip()]
    else:
        keywords = []

    summary = str(data.get("Profile Summary", "")).strip()

    return {
        "match_pct": score_val,
        "match_label": f"{score_val}%",
        "missing_keywords": keywords,
        "profile_summary": summary,
        "raw_dict": {
            "JD Match": f"{score_val}%",
            "MissingKeywords": keywords,
            "Profile Summary": summary,
        },
    }


# ======================================
# STYLING & UI COMPONENTS
# ======================================
def inject_custom_css():
    """Inject formal executive CSS styles consistent across all UI elements."""
    st.html(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
}}

.stApp {{
    background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
}}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #EDF2F7 0%, #F8FAFC 100%);
    border-right: 1px solid {THEME['border']};
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
}}

.stButton > button, .stDownloadButton > button {{
    border-radius: 10px;
    font-weight: 600;
    transition: transform 0.14s ease, box-shadow 0.14s ease;
}}

.stButton > button:hover, .stDownloadButton > button:hover {{
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(30, 58, 138, 0.14);
}}

.hero-banner {{
    background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #1D4ED8 100%);
    border-radius: 18px;
    padding: 1.4rem 1.75rem;
    color: #FFFFFF;
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.16);
    margin-bottom: 1.25rem;
}}

.hero-top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
}}

.hero-title {{
    margin: 0;
    font-size: 1.78rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}}

.hero-subtitle {{
    margin: 0.3rem 0 0 0;
    font-size: 0.94rem;
    color: rgba(255, 255, 255, 0.88);
}}

.hero-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
}}

.hero-pill {{
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 0.4rem 0.85rem;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 700;
    color: #FFFFFF;
}}

.badge-chip {{
    display: inline-block;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}}

.score-track {{
    width: 100%;
    height: 12px;
    background: #E2E8F0;
    border-radius: 999px;
    overflow: hidden;
    margin: 0.65rem 0 0.5rem 0;
}}

.keyword-wrap {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.55rem;
}}
</style>
        """
    )


def score_palette(score):
    """Return consistent semantic colors and tier label for an ATS match score."""
    if score >= 75:
        return (
            "Strong Match",
            THEME["emerald"],
            THEME["emerald_accent"],
            THEME["emerald_tint"],
        )
    if score >= 50:
        return (
            "Moderate Match",
            THEME["amber"],
            THEME["amber"],
            THEME["amber_tint"],
        )
    return (
        "Needs Alignment",
        THEME["crimson"],
        THEME["crimson"],
        THEME["crimson_tint"],
    )


def render_hero_banner(model_name, uploaded_file):
    """Render the formal navy hero banner with API, model, and resume status."""
    api_status = "API Ready" if API_KEY else "API Key Missing"
    pdf_status = uploaded_file.name if uploaded_file is not None else "No PDF Uploaded"
    st.html(
        f"""
<div class="hero-banner">
  <div class="hero-top">
    <div>
      <h1 class="hero-title">🎯 Smart ATS • Resume Evaluator</h1>
      <p class="hero-subtitle">AI-Powered Application Tracking System • Keyword Gap & Match Analysis</p>
    </div>
    <div class="hero-pills">
      <span class="hero-pill">🔑 {html.escape(api_status)}</span>
      <span class="hero-pill">🤖 {html.escape(model_name)}</span>
      <span class="hero-pill">📄 {html.escape(pdf_status)}</span>
    </div>
  </div>
</div>
        """
    )


def render_sidebar():
    """Render model input and scoring guide in sidebar."""
    with st.sidebar:
        st.html(
            f"""
<div style="background:linear-gradient(135deg, {THEME['slate_dark']}, {THEME['navy']}); padding:0.95rem 1rem; border-radius:14px; color:#FFFFFF; margin-bottom:0.85rem;">
  <div style="font-size:1.02rem; font-weight:800;">Smart ATS Settings</div>
  <div style="font-size:0.79rem; opacity:0.88;">Configuration & Scoring Guide</div>
</div>
            """
        )

        model_name = st.text_input(
            "Gemini Model",
            value=DEFAULT_MODEL,
            help="Defaults to GEMINI_MODEL in .env or gemini-3.5-flash.",
        ).strip() or DEFAULT_MODEL

        st.divider()
        st.html(
            f"""
<div style="background:#FFFFFF; border:1px solid {THEME['border']}; border-radius:12px; padding:0.85rem 0.95rem;">
  <div style="font-size:0.78rem; font-weight:800; color:{THEME['slate_dark']}; margin-bottom:0.45rem;">ATS Match Tiers</div>
  <div style="font-size:0.8rem; color:{THEME['emerald']}; margin-bottom:0.25rem;">● <b>75% – 100%</b>: Strong Match</div>
  <div style="font-size:0.8rem; color:{THEME['amber']}; margin-bottom:0.25rem;">● <b>50% – 74%</b>: Moderate Match</div>
  <div style="font-size:0.8rem; color:{THEME['crimson']};">● <b>0% – 49%</b>: Needs Alignment</div>
</div>
            """
        )
        return model_name


def render_evaluation_results(result):
    """Render structured ATS match score, missing keywords, and profile summary."""
    parsed = result["parsed"]
    raw_text = result["raw"]

    if parsed is None:
        st.warning("Could not parse structured JSON from Gemini; showing raw output below.")
        st.markdown(raw_text)
        return

    score = parsed["match_pct"]
    tier_label, fg_color, bar_color, tint_bg = score_palette(score)
    keywords = parsed["missing_keywords"]
    summary = parsed["profile_summary"] or "No summary returned."

    st.html(
        f"""
<div style="display:flex; align-items:center; gap:0.6rem; margin:0.4rem 0 0.85rem 0;">
  <h2 style="margin:0; font-size:1.3rem; font-weight:800; color:{THEME['slate_dark']};">ATS Evaluation Report</h2>
  <span class="badge-chip" style="background:{THEME['sky_tint']}; color:{THEME['royal']};">Structured Analysis</span>
</div>
        """
    )

    col1, col2 = st.columns([1, 1.35])
    with col1:
        with st.container(border=True):
            st.html(
                f"""
<div style="border-left:5px solid {bar_color}; background:{tint_bg}; border-radius:10px; padding:0.9rem 1rem;">
  <div style="font-size:0.76rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; color:{THEME['slate_muted']};">JD Match Score</div>
  <div style="display:flex; justify-content:space-between; align-items:baseline; margin-top:0.2rem;">
    <span style="font-size:2.2rem; font-weight:800; color:{THEME['slate_dark']};">{score}%</span>
    <span class="badge-chip" style="background:#FFFFFF; color:{fg_color}; border:1px solid {bar_color}44;">{tier_label}</span>
  </div>
  <div class="score-track">
    <div style="width:{score}%; height:100%; background:{bar_color}; border-radius:999px;"></div>
  </div>
</div>
                """
            )

    with col2:
        with st.container(border=True):
            if keywords:
                chips = "".join(
                    f'<span class="badge-chip" style="background:{THEME["sky_tint"]}; color:{THEME["navy"]}; border:1px solid {THEME["border"]};">{html.escape(kw)}</span>'
                    for kw in keywords
                )
            else:
                chips = f'<span class="badge-chip" style="background:{THEME["emerald_tint"]}; color:{THEME["emerald"]};">✓ No critical missing keywords detected</span>'

            st.html(
                f"""
<div>
  <div style="display:flex; justify-content:space-between; align-items:center;">
    <span style="font-size:0.95rem; font-weight:800; color:{THEME['slate_dark']};">Missing Keywords</span>
    <span class="badge-chip" style="background:{THEME['amber_tint']}; color:{THEME['amber']};">{len(keywords)} Found</span>
  </div>
  <div class="keyword-wrap">{chips}</div>
</div>
                """
            )

    with st.container(border=True):
        st.html(
            f"""
<div style="border-left:4px solid {THEME['royal']}; background:{THEME['sky_tint']}; border-radius:10px; padding:0.9rem 1.05rem;">
  <div style="font-size:0.84rem; font-weight:800; text-transform:uppercase; letter-spacing:0.04em; color:{THEME['navy']}; margin-bottom:0.35rem;">Profile Summary & Recommendations</div>
  <div style="font-size:0.95rem; line-height:1.6; color:{THEME['slate_body']};">{html.escape(summary)}</div>
</div>
            """
        )

    report_json = json.dumps(parsed["raw_dict"], indent=2)
    c1, c2 = st.columns([1, 3])
    c1.download_button(
        "⬇️ Download Report (.json)",
        data=report_json,
        file_name="ats_evaluation_report.json",
        mime="application/json",
        width="stretch",
    )
    with c2.expander("🔍 View Structured JSON Output", expanded=False):
        st.json(parsed["raw_dict"])


# ======================================
# MAIN APPLICATION FLOW
# ======================================
def init_session_state():
    """Initialize persistent ATS session state keys."""
    if "ats_result" not in st.session_state:
        st.session_state.ats_result = None
    if "jd_input" not in st.session_state:
        st.session_state.jd_input = ""


def clear_results():
    """Reset job description and previous ATS analysis."""
    st.session_state.ats_result = None
    st.session_state.jd_input = ""


def main():
    init_session_state()
    inject_custom_css()
    model_name = render_sidebar()
    hero_slot = st.empty()

    left, right = st.columns([1.15, 1])
    with left:
        with st.container(border=True):
            st.markdown("#### 📋 Job Description")
            jd = st.text_area(
                "Paste the target Job Description",
                key="jd_input",
                height=220,
                placeholder="Paste the role requirements, skills, and qualifications here...",
                label_visibility="collapsed",
            )
            st.caption(f"Characters entered: {len(jd.strip())}")

    with right:
        with st.container(border=True):
            st.markdown("#### 📄 Upload Resume (PDF)")
            uploaded_file = st.file_uploader(
                "Upload your resume in PDF format",
                type=["pdf"],
                help="Upload a text-based PDF resume for ATS keyword evaluation.",
                label_visibility="collapsed",
            )

            extracted_text = ""
            pdf_error = None
            if uploaded_file is not None:
                try:
                    extracted_text, page_count = input_pdf_text(uploaded_file)
                    st.html(
                        f"""
<div style="background:{THEME['emerald_tint']}; border-left:4px solid {THEME['emerald_accent']}; border-radius:10px; padding:0.65rem 0.85rem; margin-top:0.5rem;">
  <div style="font-size:0.84rem; font-weight:700; color:{THEME['emerald']};">
    ✓ Parsed {page_count} page(s) • {len(extracted_text):,} characters
  </div>
</div>
                        """
                    )
                    with st.expander("Preview Extracted Resume Text", expanded=False):
                        st.text(extracted_text[:2500])
                except Exception as err:
                    pdf_error = str(err)
                    st.error(pdf_error)

    with hero_slot:
        render_hero_banner(model_name, uploaded_file)

    b1, b2, _ = st.columns([1.4, 0.8, 1.8])
    submit = b1.button("🚀 Analyze Resume Match", type="primary", width="stretch")
    b2.button("🗑️ Reset", width="stretch", on_click=clear_results)

    if submit:
        if not jd.strip():
            st.warning("Please paste a Job Description before analyzing.")
        elif uploaded_file is None:
            st.warning("Please upload your resume PDF first.")
        elif pdf_error:
            st.error(pdf_error)
        else:
            prompt = build_ats_prompt(extracted_text, jd.strip())
            with st.spinner("Evaluating resume against job description..."):
                try:
                    raw_response = get_gemini_response(prompt, model_name=model_name)
                    st.session_state.ats_result = {
                        "parsed": parse_ats_response(raw_response),
                        "raw": raw_response,
                    }
                except Exception as err:
                    st.error(f"Gemini error: {err}")

    if st.session_state.ats_result is not None:
        st.divider()
        render_evaluation_results(st.session_state.ats_result)


if __name__ == "__main__":
    main()
