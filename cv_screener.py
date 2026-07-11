import streamlit as st
from groq import Groq
import json
import pdfplumber
import io
import base64
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="HireAI — Professional CV Screener",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── KEYS ──
try:
    GROQ_KEY = st.secrets["GROQ_KEY"]
except Exception:
    GROQ_KEY = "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"

client = Groq(api_key=GROQ_KEY)

# ════════════════════════════
# STYLING
# ════════════════════════════

st.markdown("""
<style>
.stApp { background-color: #F7F9FC; }

.hero-title {
    font-size: 36px;
    font-weight: 700;
    color: #1A2332;
    margin-bottom: 4px;
}
.hero-sub {
    font-size: 15px;
    color: #6B7A8D;
    line-height: 1.6;
    margin-bottom: 20px;
}
.stat-box {
    background: white;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    border: 1px solid #E2E8F0;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}
.stat-num {
    font-size: 22px;
    font-weight: 700;
    color: #1A2332;
}
.stat-label {
    font-size: 11px;
    color: #6B7A8D;
    margin-top: 3px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.score-bar-bg {
    background: #E2E8F0;
    border-radius: 8px;
    height: 10px;
    margin: 4px 0 10px;
}
.skill-tag-green {
    display: inline-block;
    background: #D1FAE5;
    color: #065F46;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    margin: 2px;
}
.skill-tag-red {
    display: inline-block;
    background: #FEE2E2;
    color: #991B1B;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    margin: 2px;
}
.evidence-box {
    background: #EFF6FF;
    border-left: 4px solid #3B82F6;
    border-radius: 0 8px 8px 0;
    padding: 8px 12px;
    margin: 4px 0;
    font-size: 12px;
    color: #1E3A8A;
    font-style: italic;
    line-height: 1.5;
}
.flag-box {
    background: #FFFBEB;
    border-left: 4px solid #F59E0B;
    border-radius: 0 8px 8px 0;
    padding: 8px 12px;
    margin: 4px 0;
    font-size: 13px;
    color: #92400E;
}
.strength-box {
    background: #F0FDF4;
    border-left: 4px solid #22C55E;
    border-radius: 0 8px 8px 0;
    padding: 8px 12px;
    margin: 4px 0;
    font-size: 13px;
    color: #14532D;
}
.note-box {
    background: #F5F3FF;
    border-left: 4px solid #7C3AED;
    border-radius: 0 8px 8px 0;
    padding: 10px 14px;
    margin: 6px 0;
    font-size: 13px;
    color: #4C1D95;
}
.override-box {
    background: #FFF7ED;
    border: 2px dashed #F97316;
    border-radius: 10px;
    padding: 12px;
    font-size: 13px;
    color: #7C2D12;
    margin: 6px 0;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════
# HELPER FUNCTIONS
# ════════════════════════════

def read_pdf_text(file_bytes):
    """Extracts text from PDF."""
    try:
        with pdfplumber.open(
            io.BytesIO(file_bytes)
        ) as pdf:
            text = ""
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
            return text.strip()
    except Exception as e:
        return f"Could not read PDF: {str(e)}"


def get_pdf_display(file_bytes):
    """Returns base64 PDF for inline display."""
    b64 = base64.b64encode(
        file_bytes
    ).decode("utf-8")
    return f"""
<object
    data="data:application/pdf;base64,{b64}"
    type="application/pdf"
    width="100%"
    height="700px"
    style="border:none;border-radius:10px;
    box-shadow:0 2px 10px rgba(0,0,0,0.1)">
    <div style="background:#F7F9FC;
    border-radius:12px;padding:30px;
    text-align:center;border:2px dashed #E2E8F0">
        <div style="font-size:40px;
        margin-bottom:12px">📄</div>
        <div style="font-size:16px;
        font-weight:600;color:#1A2332;
        margin-bottom:8px">
        PDF Preview Not Available in Chrome</div>
        <div style="font-size:13px;
        color:#6B7A8D;margin-bottom:16px">
        Chrome blocks embedded PDFs for security.
        Use the download button below to view
        the original CV.</div>
    </div>
</object>
"""


def score_bar(label, score, color="#3B82F6"):
    """Renders a score bar with label."""
    return f"""
<div style="margin-bottom:8px">
    <div style="display:flex;
    justify-content:space-between;
    margin-bottom:3px">
        <span style="font-size:12px;
        color:#4A5568;font-weight:500">
        {label}</span>
        <span style="font-size:12px;
        font-weight:700;color:{color}">
        {score}%</span>
    </div>
    <div class="score-bar-bg">
        <div style="background:{color};
        width:{score}%;height:10px;
        border-radius:8px;
        transition:width 0.3s"></div>
    </div>
</div>
"""


def get_rec_emoji(rec):
    if "Strong Hire" in str(rec):
        return "🟢"
    elif rec == "Interview":
        return "🟡"
    elif "Phone" in str(rec):
        return "🟠"
    elif "Not" in str(rec):
        return "🔴"
    return "⚪"


# ════════════════════════════
# AI ANALYSER
# ════════════════════════════

def analyse_cv(cv_text, job_desc, filename):
    """Full CV analysis with evidence and scoring breakdown."""

    prompt = f"""
You are an expert senior recruiter with 15 years
of experience screening candidates.

Analyse this CV against the job description.
Return ONLY valid JSON — no line breaks inside
string values, no markdown, nothing else.

JOB DESCRIPTION:
{job_desc}

CANDIDATE CV ({filename}):
{cv_text[:4000]}

Return this exact JSON structure:

{{
  "candidate_name": "Full name or Unknown",
  "email": "email if found or Not provided",
  "phone": "phone if found or Not provided",
  "location": "location if found or Not provided",
  "overall_score": 82,
  "recommendation": "Strong Hire OR Interview OR Phone Screen OR Not Recommended",
  "summary": "3 sentence natural language summary written like a senior recruiter",
  "score_breakdown": {{
    "skills_score": 85,
    "skills_weight": 35,
    "experience_score": 80,
    "experience_weight": 30,
    "education_score": 75,
    "education_weight": 15,
    "achievements_score": 70,
    "achievements_weight": 10,
    "cv_quality_score": 85,
    "cv_quality_weight": 10,
    "calculation_explanation": "Skills (85x0.35=29.75) + Experience (80x0.30=24) + Education (75x0.15=11.25) + Achievements (70x0.10=7) + CV Quality (85x0.10=8.5) = 80.5 rounded to 81"
  }},
  "skills_match": {{
    "matched_with_evidence": [
      {{"skill": "Python", "evidence": "Exact quote or location from CV showing this skill", "proficiency": "Expert OR Advanced OR Intermediate OR Beginner"}},
      {{"skill": "SQL", "evidence": "Quote from CV", "proficiency": "Advanced"}}
    ],
    "missing": ["skill1", "skill2"],
    "skills_score": 85
  }},
  "experience": {{
    "relevant_years": "5 years",
    "current_role": "Job title at Company",
    "current_company": "Company name",
    "industry": "Industry",
    "career_growth": "Excellent OR Strong OR Average OR Weak",
    "experience_score": 80,
    "roles_history": ["Role 1 at Company (2020-2022)", "Role 2 at Company (2018-2020)"]
  }},
  "projects": [
    {{"name": "Project name", "description": "Brief description", "relevance": "High OR Medium OR Low"}}
  ],
  "achievements": [
    {{"achievement": "Increased sales by 35%", "evidence": "From CV section or company"}}
  ],
  "education": {{
    "degree": "Degree name and field",
    "university": "University name",
    "certifications": ["cert1", "cert2"],
    "education_score": 75
  }},
  "employment_stability": {{
    "average_tenure": "2.5 years",
    "gaps": "No gaps OR Gap detected: X months between dates",
    "job_changes": "Low OR Medium OR High",
    "stability_score": 80,
    "risk_level": "Low OR Medium OR High"
  }},
  "cv_quality": {{
    "formatting": "Excellent OR Good OR Average OR Poor",
    "ats_friendly": "Yes OR No",
    "professionalism": "High OR Medium OR Low",
    "has_linkedin": "Yes OR No",
    "has_photo": "Yes OR No",
    "length_assessment": "Appropriate OR Too Long OR Too Short",
    "quality_score": 85
  }},
  "risk_flags": ["flag1 if any", "flag2 if any"],
  "strengths": ["strength1", "strength2", "strength3"],
  "concerns": ["concern1 if any", "concern2 if any"],
  "interview_questions": [
    "Specific question 1 based on this CV",
    "Specific question 2 based on this CV",
    "Specific question 3 based on this CV",
    "Specific question 4 based on this CV"
  ],
  "score_reasoning": "Explain in 2 sentences exactly why this score was given with evidence from the CV"
}}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a JSON API. "
                        "Return ONLY valid JSON. "
                        "No markdown. No explanation. "
                        "No line breaks inside strings. "
                        "No newlines inside JSON values."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_tokens=3000
        )

        raw = (
            response.choices[0]
            .message.content.strip()
        )

        raw = raw.replace("```json", "")
        raw = raw.replace("```JSON", "")
        raw = raw.replace("```", "").strip()

        start = raw.find("{")
        end   = raw.rfind("}") + 1
        if start == -1 or end == 0:
            return None

        raw = raw[start:end]
        raw = raw.replace("\n", " ")
        raw = raw.replace("\r", " ")
        raw = raw.replace("\t", " ")

        return json.loads(raw)

    except Exception as e:
        return {
            "candidate_name": filename,
            "email": "Error",
            "phone": "Error",
            "location": "Error",
            "overall_score": 0,
            "recommendation": "Error",
            "summary": f"Analysis failed: {str(e)}",
            "score_breakdown": {
                "skills_score": 0,
                "skills_weight": 35,
                "experience_score": 0,
                "experience_weight": 30,
                "education_score": 0,
                "education_weight": 15,
                "achievements_score": 0,
                "achievements_weight": 10,
                "cv_quality_score": 0,
                "cv_quality_weight": 10,
                "calculation_explanation": "Analysis failed"
            },
            "skills_match": {
                "matched_with_evidence": [],
                "missing": [],
                "skills_score": 0
            },
            "experience": {
                "relevant_years": "Unknown",
                "current_role": "Unknown",
                "current_company": "Unknown",
                "industry": "Unknown",
                "career_growth": "Unknown",
                "experience_score": 0,
                "roles_history": []
            },
            "projects": [],
            "achievements": [],
            "education": {
                "degree": "Unknown",
                "university": "Unknown",
                "certifications": [],
                "education_score": 0
            },
            "employment_stability": {
                "average_tenure": "Unknown",
                "gaps": "Unknown",
                "job_changes": "Unknown",
                "stability_score": 0,
                "risk_level": "Unknown"
            },
            "cv_quality": {
                "formatting": "Unknown",
                "ats_friendly": "Unknown",
                "professionalism": "Unknown",
                "has_linkedin": "Unknown",
                "has_photo": "Unknown",
                "length_assessment": "Unknown",
                "quality_score": 0
            },
            "risk_flags": [],
            "strengths": [],
            "concerns": [],
            "interview_questions": [],
            "score_reasoning": "Analysis failed."
        }


# ════════════════════════════
# CANDIDATE DETAIL VIEW
# ════════════════════════════

def show_candidate_detail(result, idx):
    """Shows full candidate detail with PDF viewer."""

    name  = result.get("candidate_name", "Unknown")
    score = result.get("overall_score", 0)
    rec   = result.get("recommendation", "Unknown")
    emoji = get_rec_emoji(rec)

    # Check for manual override
    override_key = f"override_{idx}"
    note_key     = f"note_{idx}"
    override     = st.session_state.get(
        override_key, rec
    )
    note         = st.session_state.get(
        note_key, ""
    )

    score_color = (
        "#065F46" if score >= 80
        else "#92400E" if score >= 60
        else "#991B1B"
    )
    score_bg = (
        "#D1FAE5" if score >= 80
        else "#FEF3C7" if score >= 60
        else "#FEE2E2"
    )

    with st.expander(
        f"#{idx+1}  {name}  —  "
        f"{score}% Match  —  "
        f"{get_rec_emoji(override)} {override}"
        + (" ✏️ (overridden)" if override != rec else ""),
        expanded=(idx == 0)
    ):

        # ── TAB LAYOUT ──
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview",
            "🔍 Score Breakdown",
            "📄 CV Viewer",
            "🔎 Evidence",
            "✏️ Notes & Override"
        ])

        # ══════════════════════════════
        # TAB 1 — OVERVIEW
        # ══════════════════════════════
        with tab1:
            # Header
            col_score, col_info, col_contact = (
                st.columns([1, 2, 2])
            )

            with col_score:
                st.markdown(f"""
<div style="text-align:center;
background:{score_bg};
border-radius:16px;padding:24px 10px;
border:2px solid {score_color}40">
    <div style="font-size:48px;
    font-weight:800;color:{score_color}">
    {score}%</div>
    <div style="font-size:11px;
    color:{score_color};font-weight:600;
    margin-top:4px">MATCH SCORE</div>
    <br>
    <div style="font-size:13px;
    color:{score_color};font-weight:600">
    {emoji} {override}</div>
</div>""", unsafe_allow_html=True)

            with col_info:
                exp  = result.get("experience", {})
                stab = result.get(
                    "employment_stability", {}
                )
                st.markdown("**📋 Experience**")
                st.markdown(f"""
<div style="background:#F7F9FC;
border-radius:10px;padding:12px;
font-size:13px;line-height:1.9">
<b>Current Role:</b>
{exp.get('current_role','Unknown')}<br>
<b>Company:</b>
{exp.get('current_company','Unknown')}<br>
<b>Relevant Years:</b>
{exp.get('relevant_years','Unknown')}<br>
<b>Industry:</b>
{exp.get('industry','Unknown')}<br>
<b>Career Growth:</b>
{exp.get('career_growth','Unknown')}<br>
<b>Avg Tenure:</b>
{stab.get('average_tenure','Unknown')}<br>
<b>Risk Level:</b>
{stab.get('risk_level','Unknown')}
</div>""", unsafe_allow_html=True)

            with col_contact:
                edu = result.get("education", {})
                cv_q = result.get("cv_quality", {})
                st.markdown("**📬 Contact & Education**")
                st.markdown(f"""
<div style="background:#F7F9FC;
border-radius:10px;padding:12px;
font-size:13px;line-height:1.9">
<b>Email:</b>
{result.get('email','Not provided')}<br>
<b>Phone:</b>
{result.get('phone','Not provided')}<br>
<b>Location:</b>
{result.get('location','Not provided')}<br>
<b>Degree:</b> {edu.get('degree','Unknown')}<br>
<b>University:</b>
{edu.get('university','Unknown')}<br>
<b>ATS Friendly:</b>
{cv_q.get('ats_friendly','Unknown')}<br>
<b>CV Length:</b>
{cv_q.get('length_assessment','Unknown')}
</div>""", unsafe_allow_html=True)

            st.divider()

            # Skills
            skills  = result.get("skills_match", {})
            matched = skills.get(
                "matched_with_evidence", []
            )
            missing = skills.get("missing", [])

            col_m, col_x = st.columns(2)
            with col_m:
                st.markdown("**✅ Matched Skills**")
                if matched:
                    tags = " ".join([
                        f"<span class='skill-tag-green'>"
                        f"✅ {s.get('skill','')}"
                        f" ({s.get('proficiency','')})"
                        f"</span>"
                        for s in matched
                    ])
                    st.markdown(
                        tags,
                        unsafe_allow_html=True
                    )
                else:
                    st.caption("None found")

            with col_x:
                st.markdown("**❌ Missing Skills**")
                if missing:
                    tags = " ".join([
                        f"<span class='skill-tag-red'>"
                        f"❌ {s}</span>"
                        for s in missing
                    ])
                    st.markdown(
                        tags,
                        unsafe_allow_html=True
                    )
                else:
                    st.caption("No missing skills")

            st.divider()

            # Strengths Concerns Flags
            col_str, col_con, col_flag = (
                st.columns(3)
            )

            with col_str:
                st.markdown("**💪 Strengths**")
                for s in result.get(
                    "strengths", []
                )[:4]:
                    st.markdown(
                        f"<div class='strength-box'>"
                        f"✅ {s}</div>",
                        unsafe_allow_html=True
                    )

            with col_con:
                st.markdown("**⚠️ Concerns**")
                concerns = result.get(
                    "concerns", []
                )
                if concerns:
                    for c in concerns[:4]:
                        st.markdown(
                            f"<div class='flag-box'>"
                            f"⚠️ {c}</div>",
                            unsafe_allow_html=True
                        )
                else:
                    st.markdown(
                        "<div class='strength-box'>"
                        "✅ No major concerns"
                        "</div>",
                        unsafe_allow_html=True
                    )

            with col_flag:
                st.markdown("**🚩 Risk Flags**")
                flags = result.get(
                    "risk_flags", []
                )
                if flags:
                    for f in flags[:4]:
                
                        st.markdown(
                            f"<div class='flag-box'>"
                            f"🚩 {f}</div>",
                            unsafe_allow_html=True
                        )
                else:
                    st.markdown(
                        "<div class='strength-box'>"
                        "✅ No risk flags"
                        "</div>",
                        unsafe_allow_html=True
                    )

            st.divider()

            # Achievements + Projects
            col_ach, col_proj = st.columns(2)

            with col_ach:
                st.markdown("**🏆 Achievements**")
                achievements = result.get(
                    "achievements", []
                )
                if achievements:
                    for a in achievements[:4]:
                        if isinstance(a, dict):
                            st.markdown(
                                f"• {a.get('achievement','')}"
                            )
                        else:
                            st.markdown(f"• {a}")
                else:
                    st.caption(
                        "No quantified achievements"
                    )

            with col_proj:
                st.markdown("**🔧 Projects**")
                projects = result.get(
                    "projects", []
                )
                if projects:
                    for p in projects[:3]:
                        if isinstance(p, dict):
                            rel = p.get(
                                'relevance', ''
                            )
                            rel_color = (
                                "#065F46"
                                if rel == "High"
                                else "#92400E"
                                if rel == "Medium"
                                else "#6B7A8D"
                            )
                            st.markdown(f"""
<div style="background:#F7F9FC;
border-radius:8px;padding:8px 10px;
margin-bottom:6px;font-size:13px;
border-left:3px solid {rel_color}">
<b>{p.get('name','')}</b>
<span style="color:{rel_color};
font-size:11px;float:right">
{rel} relevance</span><br>
<span style="color:#6B7A8D">
{p.get('description','')}</span>
</div>""", unsafe_allow_html=True)
                else:
                    st.caption("No projects listed")

            st.divider()

            # Interview questions + Summary
            col_iq, col_sum = st.columns(2)

            with col_iq:
                st.markdown(
                    "**❓ Interview Questions**"
                )
                for i, q in enumerate(
                    result.get(
                        "interview_questions", []
                    )[:4], 1
                ):
                    st.markdown(f"{i}. {q}")

            with col_sum:
                st.markdown(
                    "**🤖 AI Recruiter Summary**"
                )
                st.markdown(f"""
<div style="background:#F0F9FF;
border-radius:12px;padding:14px;
font-size:13px;line-height:1.8;
color:#1A2332;
border-left:4px solid #3B82F6;
font-style:italic">
"{result.get('summary','')}"
</div>""", unsafe_allow_html=True)

            # Show recruiter note if exists
            if note:
                st.markdown(f"""
<div class="note-box">
    📝 <b>Recruiter Note:</b> {note}
</div>""", unsafe_allow_html=True)

            if override != rec:
                st.markdown(f"""
<div class="override-box">
    ✏️ <b>Manual Override:</b>
    AI recommended "{rec}" but recruiter
    changed to "{override}"
</div>""", unsafe_allow_html=True)

        # ══════════════════════════════
        # TAB 2 — SCORE BREAKDOWN
        # ══════════════════════════════
        with tab2:
            st.markdown(
                "### 📊 How the Score is Calculated"
            )
            st.caption(
                "Every point is calculated from "
                "evidence found in the CV. "
                "Weights reflect hiring priorities."
            )

            breakdown = result.get(
                "score_breakdown", {}
            )

            # Score bars
            bars = [
                (
                    "🎯 Skills Match",
                    breakdown.get(
                        "skills_score", 0
                    ),
                    breakdown.get(
                        "skills_weight", 35
                    ),
                    "#3B82F6"
                ),
                (
                    "💼 Experience",
                    breakdown.get(
                        "experience_score", 0
                    ),
                    breakdown.get(
                        "experience_weight", 30
                    ),
                    "#8B5CF6"
                ),
                (
                    "🎓 Education",
                    breakdown.get(
                        "education_score", 0
                    ),
                    breakdown.get(
                        "education_weight", 15
                    ),
                    "#10B981"
                ),
                (
                    "🏆 Achievements",
                    breakdown.get(
                        "achievements_score", 0
                    ),
                    breakdown.get(
                        "achievements_weight", 10
                    ),
                    "#F59E0B"
                ),
                (
                    "📄 CV Quality",
                    breakdown.get(
                        "cv_quality_score", 0
                    ),
                    breakdown.get(
                        "cv_quality_weight", 10
                    ),
                    "#EC4899"
                )
            ]

            for label, score_val, weight, color in bars:
                contribution = round(
                    score_val * weight / 100, 1
                )
                st.markdown(
                    score_bar(
                        f"{label} "
                        f"(weight: {weight}% → "
                        f"contributes {contribution} pts)",
                        score_val,
                        color
                    ),
                    unsafe_allow_html=True
                )

            st.divider()

            # Calculation formula
            st.markdown("### 🧮 Exact Calculation")
            calc = breakdown.get(
                "calculation_explanation",
                "Not available"
            )
            st.markdown(f"""
<div style="background:#1A2332;
border-radius:12px;padding:18px;
font-family:monospace;font-size:13px;
color:#A3E635;line-height:2">
{calc}
</div>""", unsafe_allow_html=True)

            st.divider()

            # Score reasoning
            st.markdown("### 📝 Score Justification")
            st.markdown(f"""
<div style="background:#F7F9FC;
border-radius:10px;padding:14px;
font-size:13px;color:#4A5568;
line-height:1.7;
border-left:4px solid #6366F1">
{result.get('score_reasoning','')}
</div>""", unsafe_allow_html=True)

            st.divider()

            # Career history
            st.markdown("### 📅 Career History")
            roles = result.get(
                "experience", {}
            ).get("roles_history", [])
            if roles:
                for role in roles:
                    st.markdown(f"""
<div style="background:#F7F9FC;
border-radius:8px;padding:10px 14px;
margin-bottom:6px;font-size:13px;
border-left:3px solid #8B5CF6">
📌 {role}
</div>""", unsafe_allow_html=True)
            else:
                st.caption(
                    "Career history not extracted"
                )

            # Certifications
            certs = result.get(
                "education", {}
            ).get("certifications", [])
            if certs:
                st.markdown(
                    "### 🏅 Certifications"
                )
                for cert in certs:
                    st.markdown(f"""
<div style="background:#ECFDF5;
border-radius:8px;padding:8px 14px;
margin-bottom:4px;font-size:13px;
border-left:3px solid #10B981">
🏅 {cert}
</div>""", unsafe_allow_html=True)

        # ══════════════════════════════
        # TAB 3 — PDF VIEWER
        # ══════════════════════════════
        with tab3:
            
            st.markdown("### 📄 CV Content Viewer")
            st.caption(
                "Download the original CV or "
                "read the extracted text below. "
                "All AI analysis is based on "
                "this exact content."
            )

            pdf_bytes = st.session_state.get(
                f"pdf_{idx}"
            )
            cv_text = st.session_state.get(
                f"text_{idx}", ""
            )

            if pdf_bytes:
                # Download button — works everywhere
                st.download_button(
                    label=(
                        "📥 Download Original CV PDF"
                    ),
                    data=pdf_bytes,
                    file_name=(
                        f"{name.replace(' ','_')}"
                        f"_CV.pdf"
                    ),
                    mime="application/pdf",
                    use_container_width=True
                )

                st.markdown(
                    "<br>",
                    unsafe_allow_html=True
                )

            # Show extracted text
            if cv_text:
                st.markdown(
                    "### 📝 Extracted CV Text"
                )
                st.caption(
                    "This is the exact text the "
                    "AI read from the CV. "
                    "Use this to verify every "
                    "AI claim and score."
                )

                # Split into sections
                lines = cv_text.split("\n")

                # Show in a clean readable box
                st.markdown(f"""
<div style="background:white;
border-radius:14px;padding:24px;
border:1px solid #E2E8F0;
font-family:monospace;
font-size:13px;
line-height:1.9;
color:#1A2332;
max-height:600px;
overflow-y:auto;
white-space:pre-wrap;
box-shadow:0 2px 8px rgba(0,0,0,0.06)">
{cv_text[:5000]}
{"..." if len(cv_text) > 5000 else ""}
</div>""", unsafe_allow_html=True)

            else:
                st.info(
                    "CV text not available. "
                    "Please re-upload the file."
                )

            st.markdown(f"""
<div style="background:#EFF6FF;
border-radius:10px;padding:14px;
margin-top:16px;font-size:13px;
color:#1E3A8A;
border-left:4px solid #3B82F6">
    💡 <b>How to use this tab:</b><br><br>
    1. Download the PDF to open in your
    PDF reader for full viewing<br>
    2. Use the extracted text above to
    verify any AI claim<br>
    3. Cross-reference skills and
    achievements with the Evidence tab
</div>""", unsafe_allow_html=True)
            

                
        # ══════════════════════════════
        # TAB 4 — EVIDENCE
        # ══════════════════════════════
        with tab4:
            st.markdown(
                "### 🔍 Skill Evidence — "
                "Where Each Skill Was Found"
            )
            st.caption(
                "Every matched skill is backed by "
                "exact evidence from the CV. "
                "This makes every score defensible."
            )

            matched_skills = result.get(
                "skills_match", {}
            ).get("matched_with_evidence", [])

            if matched_skills:
                for s in matched_skills:
                    skill    = s.get("skill", "")
                    evidence = s.get("evidence", "")
                    prof     = s.get(
                        "proficiency", ""
                    )

                    prof_color = {
                        "Expert":       "#065F46",
                        "Advanced":     "#1D4ED8",
                        "Intermediate": "#92400E",
                        "Beginner":     "#6B7A8D"
                    }.get(prof, "#6B7A8D")

                    st.markdown(f"""
<div style="background:white;
border-radius:12px;padding:14px;
margin-bottom:10px;
border:1px solid #E2E8F0">
    <div style="display:flex;
    justify-content:space-between;
    margin-bottom:8px">
        <span style="font-size:14px;
        font-weight:600;color:#1A2332">
        ✅ {skill}</span>
        <span style="background:{prof_color}20;
        color:{prof_color};padding:2px 10px;
        border-radius:20px;font-size:11px;
        font-weight:600">{prof}</span>
    </div>
    <div class="evidence-box">
        📍 Evidence: "{evidence}"
    </div>
</div>""", unsafe_allow_html=True)
            else:
                st.info(
                    "No skill evidence extracted. "
                    "The CV may not contain "
                    "clear skill mentions."
                )

            st.divider()

            # Achievement evidence
            achievements = result.get(
                "achievements", []
            )
            if achievements:
                st.markdown(
                    "### 🏆 Achievement Evidence"
                )
                for a in achievements:
                    if isinstance(a, dict):
                        st.markdown(f"""
<div style="background:white;
border-radius:10px;padding:12px;
margin-bottom:8px;
border:1px solid #E2E8F0">
    <b>🏆 {a.get('achievement','')}</b>
    <div class="evidence-box"
    style="margin-top:6px">
    📍 Source: {a.get('evidence','')}
    </div>
</div>""", unsafe_allow_html=True)

        # ══════════════════════════════
        # TAB 5 — NOTES & OVERRIDE
        # ══════════════════════════════
        with tab5:
            st.markdown(
                "### ✏️ Recruiter Notes & Override"
            )
            st.caption(
                "The final hiring decision always "
                "belongs to the recruiter. "
                "Add your notes and override the "
                "AI recommendation if needed."
            )

            # Notes
            st.markdown("#### 📝 Add Recruiter Notes")
            new_note = st.text_area(
                "Your notes about this candidate:",
                value=note,
                placeholder=(
                    "e.g. Good communication skills "
                    "in phone call. Call back next "
                    "Tuesday. Strong cultural fit."
                ),
                key=f"note_input_{idx}",
                height=100
            )

            if st.button(
                "💾 Save Note",
                key=f"save_note_{idx}"
            ):
                st.session_state[note_key] = (
                    new_note
                )
                st.success(
                    "✅ Note saved successfully!"
                )
                st.rerun()

            st.divider()

            # Override
            st.markdown(
                "#### 🔄 Override AI Recommendation"
            )
            st.info(
                f"AI recommended: "
                f"**{rec}** — "
                f"You can change this below."
            )

            options = [
                "Strong Hire",
                "Interview",
                "Phone Screen",
                "Not Recommended",
                "On Hold"
            ]

            current_idx = (
                options.index(override)
                if override in options
                else 0
            )

            new_override = st.selectbox(
                "Set your recommendation:",
                options,
                index=current_idx,
                key=f"override_select_{idx}"
            )

            if st.button(
                "✅ Apply Override",
                key=f"apply_override_{idx}"
            ):
                st.session_state[override_key] = (
                    new_override
                )
                st.success(
                    f"Recommendation updated to: "
                    f"**{new_override}**"
                )
                st.rerun()

            if override != rec:
                st.markdown(f"""
<div class="override-box">
    ✏️ <b>Current Override Active:</b><br>
    AI said: "{rec}"<br>
    You changed to: "{override}"<br>
    <small>Note saved and visible in reports.</small>
</div>""", unsafe_allow_html=True)

            st.divider()

            # Quick action buttons
            st.markdown("#### ⚡ Quick Actions")
            col_a, col_b, col_c = st.columns(3)

            with col_a:
                if st.button(
                    "🟢 Strong Hire",
                    key=f"quick_hire_{idx}",
                    use_container_width=True
                ):
                    st.session_state[
                        override_key
                    ] = "Strong Hire"
                    st.rerun()

            with col_b:
                if st.button(
                    "🟡 Interview",
                    key=f"quick_int_{idx}",
                    use_container_width=True
                ):
                    st.session_state[
                        override_key
                    ] = "Interview"
                    st.rerun()

            with col_c:
                if st.button(
                    "🔴 Reject",
                    key=f"quick_rej_{idx}",
                    use_container_width=True
                ):
                    st.session_state[
                        override_key
                    ] = "Not Recommended"
                    st.rerun()


# ════════════════════════════
# BATCH INSIGHTS
# ════════════════════════════

def show_batch_insights(results):
    """Batch stats and comparison table."""

    total  = len(results)
    scores = [
        r.get("overall_score", 0)
        for r in results
    ]
    avg    = (
        round(sum(scores)/total)
        if total > 0 else 0
    )

    strong = sum(
        1 for i, r in enumerate(results)
        if "Strong Hire" in str(
            st.session_state.get(
                f"override_{i}",
                r.get("recommendation","")
            )
        )
    )

    recs = {
        "Strong Hire":     0,
        "Interview":       0,
        "Phone Screen":    0,
        "Not Recommended": 0,
        "Error":           0
    }
    for i, r in enumerate(results):
        override = st.session_state.get(
            f"override_{i}",
            r.get("recommendation","Error")
        )
        for key in recs:
            if key in str(override):
                recs[key] += 1
                break

    st.markdown("## 📊 Batch Analysis")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    for col, num, label in [
        (c1, total, "Total CVs"),
        (c2, recs["Strong Hire"], "Strong Hire 🟢"),
        (c3, recs["Interview"], "Interview 🟡"),
        (c4, recs["Phone Screen"], "Phone Screen 🟠"),
        (c5, recs["Not Recommended"], "Not Rec 🔴"),
        (c6, f"{avg}%", "Avg Score")
    ]:
        with col:
            st.markdown(f"""
<div class="stat-box">
    <div class="stat-num">{num}</div>
    <div class="stat-label">{label}</div>
</div>""", unsafe_allow_html=True)

    st.markdown(
        "<br>", unsafe_allow_html=True
    )

    # Most common missing skills
    all_missing = []
    for r in results:
        all_missing.extend(
            r.get("skills_match",{})
            .get("missing",[])
        )
    if all_missing:
        from collections import Counter
        top = Counter(all_missing).most_common(5)
        st.markdown(
            "### 🔍 Most Common Missing Skills"
        )
        cols = st.columns(len(top))
        for i, (skill, count) in enumerate(top):
            with cols[i]:
                st.markdown(f"""
<div class="stat-box">
    <div class="stat-num">{count}</div>
    <div class="stat-label">
    Missing: {skill}</div>
</div>""", unsafe_allow_html=True)

    st.divider()

    # Comparison table
    st.markdown("### 📋 Comparison Table")

    table_data = []
    for i, r in enumerate(results):
        override = st.session_state.get(
            f"override_{i}",
            r.get("recommendation","")
        )
        note = st.session_state.get(
            f"note_{i}", ""
        )
        exp   = r.get("experience", {})
        stab  = r.get(
            "employment_stability", {}
        )
        skills = r.get("skills_match", {})
        edu    = r.get("education", {})

        table_data.append({
            "Rank":           f"#{i+1}",
            "Candidate":      r.get(
                "candidate_name","Unknown"
            ),
            "Score":          f"{r.get('overall_score',0)}%",
            "Recommendation": override,
            "AI Rec":         r.get(
                "recommendation",""
            ),
            "Overridden":     "Yes" if override != r.get("recommendation","") else "No",
            "Experience":     exp.get(
                "relevant_years","?"
            ),
            "Industry":       exp.get(
                "industry","?"
            ),
            "Skills Match":   f"{skills.get('skills_score',0)}%",
            "Risk":           stab.get(
                "risk_level","?"
            ),
            "Career Growth":  exp.get(
                "career_growth","?"
            ),
            "Education":      edu.get(
                "degree","?"
            ),
            "Recruiter Note": note
        })

    df = pd.DataFrame(table_data)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(index=False)
    st.download_button(
        "📥 Download Full Report as CSV",
        data=csv,
        file_name=(
            f"hireai_report_"
            f"{datetime.now().strftime('%Y%m%d_%H%M')}"
            f".csv"
        ),
        mime="text/csv",
        use_container_width=True
    )


# ════════════════════════════
# SESSION STATE
# ════════════════════════════

defaults = {
    "results":  [],
    "job_desc": "",
    "screened": False,
    "filtered_results": []
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ════════════════════════════
# SIDEBAR
# ════════════════════════════

with st.sidebar:
    st.markdown("## 🎯 HireAI")
    st.markdown("**Professional CV Screener**")
    st.markdown("---")

    if st.session_state["screened"]:
        results = st.session_state["results"]

        # Quick stats
        if results:
            st.markdown("### 📈 Session Stats")
            st.metric("CVs Screened", len(results))
            scores = [
                r.get("overall_score",0)
                for r in results
            ]
            st.metric(
                "Average Score",
                f"{round(sum(scores)/len(scores))}%"
            )
            top = max(
                results,
                key=lambda x: x.get(
                    "overall_score",0
                )
            )
            st.metric(
                "Best Match",
                top.get("candidate_name","?")
            )
            st.markdown("---")

        # ── SEARCH AND FILTERS ──
        st.markdown("### 🔍 Search & Filter")

        search_name = st.text_input(
            "Search by name:",
            placeholder="Type candidate name..."
        )

        filter_rec = st.multiselect(
            "Filter by recommendation:",
            [
                "Strong Hire",
                "Interview",
                "Phone Screen",
                "Not Recommended"
            ]
        )

        min_score = st.slider(
            "Minimum score:",
            0, 100, 0
        )

        sort_by = st.selectbox(
            "Sort by:",
            [
                "Score (High to Low)",
                "Score (Low to High)",
                "Name (A-Z)",
                "Recommendation"
            ]
        )

        # Apply filters
        filtered = list(enumerate(
            st.session_state["results"]
        ))

        if search_name:
            filtered = [
                (i, r) for i, r in filtered
                if search_name.lower()
                in r.get(
                    "candidate_name", ""
                ).lower()
            ]

        if filter_rec:
            filtered = [
                (i, r) for i, r in filtered
                if any(
                    f in str(
                        st.session_state.get(
                            f"override_{i}",
                            r.get(
                                "recommendation",""
                            )
                        )
                    )
                    for f in filter_rec
                )
            ]

        filtered = [
            (i, r) for i, r in filtered
            if r.get("overall_score", 0)
            >= min_score
        ]

        # Sort
        if sort_by == "Score (High to Low)":
            filtered.sort(
                key=lambda x: x[1].get(
                    "overall_score", 0
                ),
                reverse=True
            )
        elif sort_by == "Score (Low to High)":
            filtered.sort(
                key=lambda x: x[1].get(
                    "overall_score", 0
                )
            )
        elif sort_by == "Name (A-Z)":
            filtered.sort(
                key=lambda x: x[1].get(
                    "candidate_name", ""
                )
            )

        st.session_state[
            "filtered_results"
        ] = filtered

        st.caption(
            f"Showing {len(filtered)} "
            f"of {len(results)} candidates"
        )

        st.markdown("---")

    st.markdown("### What you get")
    st.markdown("""
- 🎯 Match score + breakdown
- 🔍 Evidence for every skill
- 📄 Side-by-side PDF viewer
- 🔎 Search and filter
- ✏️ Recruiter notes
- 🔄 Manual override
- 📊 Comparison table
- 📥 CSV export
""")
    st.markdown("---")

    if st.button(
        "🔄 New Screening Session",
        use_container_width=True
    ):
        for key in list(
            st.session_state.keys()
        ):
            del st.session_state[key]
        st.rerun()


# ════════════════════════════
# MAIN PAGE
# ════════════════════════════

st.markdown("""
<div style="padding:24px 0 16px">
    <div class="hero-title">
        🎯 HireAI — Professional CV Screener
    </div>
    <div class="hero-sub">
        Upload CVs and get ranked candidates
        with transparent scores, skill evidence,
        PDF viewer, recruiter notes,
        and manual override.
        Faster, fairer, more defensible hiring.
    </div>
</div>
""", unsafe_allow_html=True)

m1, m2, m3, m4, m5 = st.columns(5)
for col, num, label in [
    (m1, "⚡ Minutes", "Not Days"),
    (m2, "🔍 Evidence", "Every Score"),
    (m3, "📄 PDF", "Side by Side"),
    (m4, "✏️ Notes", "& Override"),
    (m5, "📥 Export", "CSV Report")
]:
    with col:
        st.markdown(f"""
<div class="stat-box">
    <div class="stat-num"
    style="font-size:16px">{num}</div>
    <div class="stat-label">{label}</div>
</div>""", unsafe_allow_html=True)

st.divider()


# ════════════════════════════
# INPUT FORM
# ════════════════════════════

if not st.session_state["screened"]:

    st.markdown("### Step 1 — Job Description")
    st.caption(
        "Paste the complete job description "
        "with required skills, experience, "
        "and qualifications."
    )

    job_desc = st.text_area(
        "Job Description",
        placeholder=(
            "We are looking for a Senior "
            "Data Analyst with:\n"
            "- 5+ years Python and SQL\n"
            "- Power BI or Tableau\n"
            "- FinTech background preferred\n"
            "- Leadership experience\n"
            "- Bachelor's degree"
        ),
        height=180,
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("### Step 2 — Upload CVs")
    st.caption(
        "Upload multiple PDF files. "
        "Drag and drop or browse."
    )

    uploaded = st.file_uploader(
        "Upload CVs",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded:
        st.success(
            f"✅ {len(uploaded)} CV(s) ready"
        )
        for f in uploaded:
            st.caption(f"📄 {f.name}")

    st.divider()

    if st.button(
        "🚀 Screen All CVs Now",
        use_container_width=True,
        type="primary",
        disabled=(
            not uploaded or
            not job_desc.strip()
        )
    ):
        results  = []
        progress = st.progress(0)
        status   = st.empty()

        for i, file in enumerate(uploaded):
            status.markdown(
                f"🔍 Analysing **{file.name}** "
                f"({i+1}/{len(uploaded)})"
            )

            file_bytes = file.read()

            # Store PDF for viewer
            st.session_state[f"pdf_{i}"] = (
                file_bytes
            )

            cv_text = read_pdf_text(file_bytes)
            result  = analyse_cv(
                cv_text, job_desc, file.name
            )

            if result:
                results.append(result)

            progress.progress(
                (i+1) / len(uploaded)
            )

        results.sort(
            key=lambda x: x.get(
                "overall_score", 0
            ),
            reverse=True
        )

        st.session_state["results"]  = results
        st.session_state["job_desc"] = job_desc
        st.session_state["screened"] = True
        st.session_state[
            "filtered_results"
        ] = list(enumerate(results))

        status.empty()
        progress.empty()
        st.rerun()


# ════════════════════════════
# RESULTS
# ════════════════════════════

else:
    results  = st.session_state["results"]
    filtered = st.session_state.get(
        "filtered_results",
        list(enumerate(results))
    )

    if not results:
        st.error(
            "No results. Please try again."
        )
    else:
        st.success(
            f"✅ Screening complete — "
            f"{len(results)} candidates analysed"
        )

        show_batch_insights(results)

        st.divider()

        st.markdown("## 👥 Ranked Candidates")
        st.caption(
            "Use the sidebar to search, "
            "filter, and sort candidates. "
            "Click any card to expand details."
        )

        if not filtered:
            st.info(
                "No candidates match your "
                "current filters. "
                "Adjust the filters in the sidebar."
            )
        else:
            for orig_idx, result in filtered:
                show_candidate_detail(
                    result, orig_idx
                )

        st.divider()

        if st.button(
            "🔄 Screen New CVs",
            use_container_width=True
        ):
            for key in list(
                st.session_state.keys()
            ):
                del st.session_state[key]
            st.rerun()


# ════════════════════════════
# FOOTER
# ════════════════════════════

st.markdown("---")
st.markdown("""
<div style="text-align:center;
color:#6B7A8D;font-size:12px;
padding-bottom:20px">
    HireAI Professional CV Screener
    &nbsp;·&nbsp;
    Powered by AI
    &nbsp;·&nbsp;
    Faster, fairer, more defensible hiring
    decisions 🎯
</div>
""", unsafe_allow_html=True)