import streamlit as st
from groq import Groq
from tavily import TavilyClient
import json

st.set_page_config(
    page_title="ScholarAI — Find Your Scholarship",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── YOUR KEYS ──
GROQ_KEY   = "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"
TAVILY_KEY = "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"

client = Groq(api_key=GROQ_KEY)
tavily = TavilyClient(api_key=TAVILY_KEY)

# ════════════════════════════
# CUSTOM STYLING
# ════════════════════════════

st.markdown("""
<style>
/* Page background — warm cream */
.stApp {
    background-color: #F8F6F0;
}

/* Main title */
.main-title {
    font-size: 42px;
    font-weight: 700;
    color: #2C3E50;
    text-align: center;
    margin-bottom: 6px;
    letter-spacing: -1px;
}

/* Subtitle */
.main-subtitle {
    font-size: 17px;
    color: #7F8C8D;
    text-align: center;
    margin-bottom: 30px;
    line-height: 1.6;
}

/* Step label */
.step-label {
    font-size: 13px;
    font-weight: 600;
    color: #5D6D7E;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

/* Scholarship card */
.scholar-card {
    background: white;
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 16px;
    border: 1px solid #E8E4DC;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    transition: all 0.2s;
}

/* Benefit tag */
.benefit-tag {
    display: inline-block;
    background: #EAF5EA;
    color: #27AE60;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    margin: 3px;
}

/* Info box */
.info-box {
    background: #F0F4F8;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
    border-left: 4px solid #5D9CEC;
}

/* Success box */
.success-box {
    background: #F0FBF0;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
    border-left: 4px solid #27AE60;
}

/* Warning box */
.warning-box {
    background: #FEF9E7;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
    border-left: 4px solid #F39C12;
}

/* Metric card */
.metric-box {
    background: white;
    border-radius: 14px;
    padding: 18px;
    text-align: center;
    border: 1px solid #E8E4DC;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.metric-num {
    font-size: 28px;
    font-weight: 700;
    color: #2C3E50;
}

.metric-label {
    font-size: 12px;
    color: #95A5A6;
    margin-top: 4px;
}

/* Hide streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Button styling */
.stButton > button {
    border-radius: 10px;
    font-weight: 500;
    transition: all 0.2s;
}

/* Divider */
.soft-divider {
    border: none;
    border-top: 1px solid #E8E4DC;
    margin: 24px 0;
}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════
# COUNTRIES LIST
# ════════════════════════════

ALL_COUNTRIES = [
    "Select a country...",
    "Australia", "Austria", "Belgium",
    "Canada", "China", "Czech Republic",
    "Denmark", "Egypt", "Finland",
    "France", "Germany", "Hungary",
    "India", "Indonesia", "Ireland",
    "Italy", "Japan", "Jordan",
    "Malaysia", "Morocco", "Netherlands",
    "New Zealand", "Norway", "Pakistan",
    "Poland", "Portugal", "Qatar",
    "Romania", "Russia", "Saudi Arabia",
    "Singapore", "South Korea", "Spain",
    "Sweden", "Switzerland", "Taiwan",
    "Thailand", "Turkey", "UAE",
    "UK", "USA"
]

DEGREE_OPTIONS = ["Bachelor", "Master", "PhD"]


# ════════════════════════════
# AI SEARCH FUNCTION
# ════════════════════════════

def search_scholarships(degree, country):
    """
    Uses Tavily + Groq to find real
    scholarships for any country and degree.
    """

    # Step 1 — Search web for scholarships
    queries = [
        f"fully funded {degree} scholarships "
        f"in {country} for international students "
        f"2024 2025 currently open",

        f"{country} government scholarship "
        f"{degree} program international students "
        f"application open",

        f"fully funded scholarship {country} "
        f"{degree} no application fee stipend "
        f"accommodation included"
    ]

    all_results = ""
    for query in queries:
        try:
            results = tavily.search(
                query=query,
                max_results=4
            )
            for r in results["results"]:
                all_results += (
                    f"Title: {r['title']}\n"
                    f"Content: {r['content']}\n\n"
                )
        except Exception:
            pass

    if not all_results:
        return []

    # Step 2 — AI extracts structured data
    prompt = f"""
You are a scholarship research expert.
Based on the search results below, extract
ALL fully funded scholarships for
{degree} students in {country}.

For each scholarship found, return a JSON
array with this exact structure. Return ONLY
the JSON array, nothing else:

[
  {{
    "name": "Official scholarship name",
    "country": "{country}",
    "flag": "country flag emoji",
    "status": "Currently Open OR Opening Soon OR Check Website",
    "deadline": "Specific deadline or month/year",
    "benefits": ["benefit 1", "benefit 2", "benefit 3"],
    "monthly_stipend": "Amount or Not specified",
    "tuition": "Fully covered or Partial or Not specified",
    "eligibility": "Who can apply",
    "grades_required": "Minimum grades or GPA",
    "language_requirement": "IELTS/TOEFL score or Not required",
    "english_taught": "Yes or No or Some programs",
    "courses": "Available fields of study",
    "application_fee": "Free or Amount",
    "how_to_apply": "Step by step process",
    "where_to_apply": "Website URL or portal name",
    "official_link": "https://official website",
    "university_ranking": "Ranking info or Top universities",
    "residency_pathway": "Yes or No or Possible",
    "processing_time": "How long application takes",
    "tips": "One specific important tip for applicants"
  }}
]

Search results:
{all_results[:6000]}

Return ONLY the JSON array.
If no scholarships found, return [].
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a JSON API. "
                        "Return ONLY valid JSON arrays. "
                        "No explanation. No markdown. "
                        "Just the JSON array."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_tokens=4000
        )

        raw = response.choices[0].message.content.strip()

        # Clean response
        raw = raw.replace("```json", "")
        raw = raw.replace("```JSON", "")
        raw = raw.replace("```", "")
        raw = raw.strip()

        # Find JSON array
        start = raw.find("[")
        end   = raw.rfind("]") + 1

        if start == -1 or end == 0:
            return []

        raw = raw[start:end]
        raw = raw.replace("\n", " ")
        raw = raw.replace("\r", " ")

        scholarships = json.loads(raw)
        return scholarships if isinstance(
            scholarships, list
        ) else []

    except Exception:
        return []


# ════════════════════════════
# DISPLAY FUNCTIONS
# ════════════════════════════

def show_scholarship_card(s, index):
    """Shows a scholarship summary card."""

    status_color = {
        "Currently Open": "#27AE60",
        "Opening Soon":   "#F39C12",
        "Check Website":  "#5D9CEC"
    }.get(s.get("status", ""), "#95A5A6")

    st.markdown(f"""
<div class="scholar-card">
    <div style="display:flex;justify-content:space-between;
    align-items:flex-start;margin-bottom:12px">
        <div>
            <span style="font-size:22px">
                {s.get('flag','🌍')}
            </span>
            <span style="font-size:18px;font-weight:600;
            color:#2C3E50;margin-left:8px">
                {s.get('name','Scholarship')}
            </span>
        </div>
        <span style="background:{status_color}20;
        color:{status_color};padding:4px 12px;
        border-radius:20px;font-size:12px;
        font-weight:600">
            {s.get('status','Check Website')}
        </span>
    </div>
    <div style="color:#7F8C8D;font-size:13px;
    margin-bottom:12px">
        📍 {s.get('country','')} &nbsp;·&nbsp;
        ⏰ Deadline: <b>{s.get('deadline','Check website')}</b>
        &nbsp;·&nbsp;
        💰 Stipend: <b>{s.get('monthly_stipend','Check website')}</b>
    </div>
</div>
""", unsafe_allow_html=True)

    if st.button(
        f"View Full Details →",
        key=f"view_{index}",
        use_container_width=True
    ):
        st.session_state["selected"] = index
        st.rerun()


def show_full_details(s):
    """Shows complete scholarship details."""

    # Header
    st.markdown(f"""
<div style="background:white;border-radius:20px;
padding:28px;margin-bottom:20px;
border:1px solid #E8E4DC;
box-shadow:0 4px 20px rgba(0,0,0,0.08)">
    <div style="font-size:32px;margin-bottom:8px">
        {s.get('flag','🌍')} {s.get('name','')}
    </div>
    <div style="color:#7F8C8D;font-size:14px">
        📍 {s.get('country','')} &nbsp;·&nbsp;
        🏛️ {s.get('university_ranking','')}
    </div>
</div>
""", unsafe_allow_html=True)

    # Status + Deadline row
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
<div class="metric-box">
    <div class="metric-num" style="color:#27AE60;
    font-size:18px">{s.get('status','')}</div>
    <div class="metric-label">Current Status</div>
</div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
<div class="metric-box">
    <div class="metric-num" style="font-size:16px">
    {s.get('deadline','Check website')}</div>
    <div class="metric-label">Application Deadline</div>
</div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
<div class="metric-box">
    <div class="metric-num" style="color:#E67E22;
    font-size:18px">
    {s.get('application_fee','Free')}</div>
    <div class="metric-label">Application Fee</div>
</div>""", unsafe_allow_html=True)

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True
    )

    # Benefits
    st.markdown(
        "### 💰 What You Get (Benefits)"
    )
    benefits = s.get("benefits", [])
    if benefits:
        cols = st.columns(2)
        for i, b in enumerate(benefits):
            with cols[i % 2]:
                st.markdown(f"""
<div class="success-box" style="margin-bottom:8px">
✅ {b}
</div>""", unsafe_allow_html=True)

    # Tuition + Stipend highlight
    col_t, col_s = st.columns(2)
    with col_t:
        st.markdown(f"""
<div style="background:#EAF5EA;border-radius:12px;
padding:16px;text-align:center;margin-top:10px">
    <div style="font-size:13px;color:#27AE60;
    font-weight:600;margin-bottom:4px">
    TUITION COVERAGE</div>
    <div style="font-size:16px;color:#2C3E50;
    font-weight:500">
    {s.get('tuition','Fully covered')}</div>
</div>""", unsafe_allow_html=True)
    with col_s:
        st.markdown(f"""
<div style="background:#EBF5FB;border-radius:12px;
padding:16px;text-align:center;margin-top:10px">
    <div style="font-size:13px;color:#2980B9;
    font-weight:600;margin-bottom:4px">
    MONTHLY STIPEND</div>
    <div style="font-size:16px;color:#2C3E50;
    font-weight:500">
    {s.get('monthly_stipend','Check website')}</div>
</div>""", unsafe_allow_html=True)

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True
    )

    # Eligibility section
    st.markdown("### 📋 Eligibility and Requirements")
    col_e1, col_e2 = st.columns(2)

    with col_e1:
        st.markdown(f"""
<div class="info-box">
    <b>👤 Who Can Apply</b><br><br>
    {s.get('eligibility','Check official website')}
</div>
<div class="info-box">
    <b>📊 Grades Required</b><br><br>
    {s.get('grades_required','Check official website')}
</div>""", unsafe_allow_html=True)

    with col_e2:
        st.markdown(f"""
<div class="info-box">
    <b>🗣️ Language Requirement</b><br><br>
    {s.get('language_requirement','Check official website')}
</div>
<div class="info-box">
    <b>🏫 English Taught Programs</b><br><br>
    {s.get('english_taught','Check website')}
</div>""", unsafe_allow_html=True)

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True
    )

    # Courses + Residency
    st.markdown("### 📚 Courses and Opportunities")
    col_c1, col_c2 = st.columns(2)

    with col_c1:
        st.markdown(f"""
<div class="warning-box">
    <b>📖 Available Courses and Fields</b><br><br>
    {s.get('courses','Check official website')}
</div>""", unsafe_allow_html=True)

    with col_c2:
        residency = s.get(
            "residency_pathway", "No"
        )
        res_color = (
            "#27AE60"
            if "Yes" in str(residency)
            else "#E74C3C"
            if "No" in str(residency)
            else "#F39C12"
        )
        st.markdown(f"""
<div style="background:#F9F9F9;
border-radius:12px;padding:16px;
border-left:4px solid {res_color}">
    <b>🏠 Residency Pathway</b><br><br>
    <span style="color:{res_color};
    font-weight:500">{residency}</span>
</div>""", unsafe_allow_html=True)

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True
    )

    # How to apply
    st.markdown("### 📝 How to Apply")
    st.markdown(f"""
<div style="background:white;border-radius:14px;
padding:20px;border:1px solid #E8E4DC;
line-height:1.8;font-size:14px;color:#2C3E50">
    {s.get('how_to_apply','Visit the official website for application instructions.')}
</div>""", unsafe_allow_html=True)

    # Processing time
    proc = s.get("processing_time", "")
    if proc:
        st.markdown(f"""
<div style="background:#FEF9E7;border-radius:10px;
padding:12px 16px;margin-top:12px;
border-left:4px solid #F39C12;font-size:13px">
    ⏱️ <b>Processing Time:</b> {proc}
</div>""", unsafe_allow_html=True)

    st.markdown(
        "<div class='soft-divider'></div>",
        unsafe_allow_html=True
    )

    # Official website button
    st.markdown("### 🌐 Apply Now")
    official_link = s.get(
        "official_link", "#"
    )
    where = s.get(
        "where_to_apply", "Official Website"
    )

    st.markdown(f"""
<a href="{official_link}" target="_blank"
style="text-decoration:none">
<div style="background:linear-gradient(
135deg,#2C3E50,#3498DB);
color:white;padding:16px 24px;
border-radius:14px;text-align:center;
font-size:16px;font-weight:600;
cursor:pointer;margin-bottom:12px;
box-shadow:0 4px 15px rgba(52,152,219,0.3)">
    🌐 Go to Official Website
    — {where}
</div>
</a>""", unsafe_allow_html=True)

    # AI tip
    tips = s.get("tips", "")
    if tips:
        st.markdown(f"""
<div style="background:linear-gradient(
135deg,#667eea20,#764ba220);
border-radius:14px;padding:18px;
border-left:4px solid #667eea;
margin-top:16px">
    <b>💡 Expert Tip</b><br><br>
    <span style="font-size:14px;
    color:#2C3E50;line-height:1.7">
    {tips}</span>
</div>""", unsafe_allow_html=True)

    # Back button
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(
        "← Back to Results",
        use_container_width=True
    ):
        st.session_state["selected"] = None
        st.rerun()


# ════════════════════════════
# INITIALIZE SESSION STATE
# ════════════════════════════

if "degree"       not in st.session_state:
    st.session_state["degree"] = None
if "country"      not in st.session_state:
    st.session_state["country"] = None
if "results"      not in st.session_state:
    st.session_state["results"] = []
if "searched"     not in st.session_state:
    st.session_state["searched"] = False
if "selected"     not in st.session_state:
    st.session_state["selected"] = None


# ════════════════════════════
# HEADER
# ════════════════════════════

st.markdown("""
<div style="text-align:center;
padding:40px 20px 20px">
    <div style="font-size:48px;
    margin-bottom:12px">🎓</div>
    <div class="main-title">ScholarAI</div>
    <div class="main-subtitle">
        Find fully funded international scholarships
        — matched to your degree and destination.<br>
        No more visiting 20 websites.
        Everything in one place.
    </div>
</div>
""", unsafe_allow_html=True)

# Stats row
s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown("""
<div class="metric-box">
    <div class="metric-num">40+</div>
    <div class="metric-label">Countries</div>
</div>""", unsafe_allow_html=True)
with s2:
    st.markdown("""
<div class="metric-box">
    <div class="metric-num">500+</div>
    <div class="metric-label">Scholarships</div>
</div>""", unsafe_allow_html=True)
with s3:
    st.markdown("""
<div class="metric-box">
    <div class="metric-num">100%</div>
    <div class="metric-label">Fully Funded</div>
</div>""", unsafe_allow_html=True)
with s4:
    st.markdown("""
<div class="metric-box">
    <div class="metric-num">Live</div>
    <div class="metric-label">Real-Time Data</div>
</div>""", unsafe_allow_html=True)

st.markdown(
    "<div class='soft-divider'></div>",
    unsafe_allow_html=True
)


# ════════════════════════════
# SEARCH FORM
# ════════════════════════════

if st.session_state.get("selected") is None:

    st.markdown(
        "<div class='step-label'>"
        "Step 1 — Choose your degree level"
        "</div>",
        unsafe_allow_html=True
    )

    d1, d2, d3 = st.columns(3)
    with d1:
        if st.button(
            "🎓  Bachelor's Degree",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state["degree"]
                == "Bachelor"
                else "secondary"
            )
        ):
            st.session_state["degree"]   = "Bachelor"
            st.session_state["results"]  = []
            st.session_state["searched"] = False
    with d2:
        if st.button(
            "📚  Master's Degree",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state["degree"]
                == "Master"
                else "secondary"
            )
        ):
            st.session_state["degree"]   = "Master"
            st.session_state["results"]  = []
            st.session_state["searched"] = False
    with d3:
        if st.button(
            "🔬  PhD / Doctorate",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state["degree"]
                == "PhD"
                else "secondary"
            )
        ):
            st.session_state["degree"]   = "PhD"
            st.session_state["results"]  = []
            st.session_state["searched"] = False

    if st.session_state["degree"]:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            "<div class='step-label'>"
            "Step 2 — Choose destination country"
            "</div>",
            unsafe_allow_html=True
        )

        selected_country = st.selectbox(
            "Search any country in the world:",
            ALL_COUNTRIES,
            index=0
        )

        st.markdown("<br>", unsafe_allow_html=True)

        if selected_country != "Select a country...":
            if st.button(
                f"🔍  Find Scholarships in "
                f"{selected_country}",
                use_container_width=True,
                type="primary"
            ):
                st.session_state[
                    "country"
                ] = selected_country
                st.session_state["results"]  = []
                st.session_state["searched"] = False
                st.rerun()


# ════════════════════════════
# SEARCH + RESULTS
# ════════════════════════════

    if (
        st.session_state["degree"] and
        st.session_state["country"] and
        not st.session_state["searched"]
    ):
        degree  = st.session_state["degree"]
        country = st.session_state["country"]

        st.markdown(
            "<div class='soft-divider'></div>",
            unsafe_allow_html=True
        )

        with st.spinner(
            f"🔍 Searching for {degree} "
            f"scholarships in {country}... "
            f"This takes 20-30 seconds."
        ):
            results = search_scholarships(
                degree, country
            )
            st.session_state["results"]  = results
            st.session_state["searched"] = True

    if (
        st.session_state["searched"] and
        st.session_state["selected"] is None
    ):
        degree  = st.session_state["degree"]
        country = st.session_state["country"]
        results = st.session_state["results"]

        st.markdown(
            "<div class='soft-divider'></div>",
            unsafe_allow_html=True
        )

        if not results:
            st.markdown(f"""
<div style="text-align:center;
background:white;border-radius:16px;
padding:40px;border:1px solid #E8E4DC">
    <div style="font-size:40px;
    margin-bottom:12px">🔍</div>
    <div style="font-size:18px;
    font-weight:600;color:#2C3E50;
    margin-bottom:8px">
    No results found</div>
    <div style="color:#7F8C8D;font-size:14px">
    Try a different country or check
    your internet connection.
    </div>
</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
<div style="margin-bottom:20px">
    <span style="font-size:22px;
    font-weight:700;color:#2C3E50">
    {degree} Scholarships in {country}
    </span>
    <br>
    <span style="color:#7F8C8D;font-size:14px">
    Found {len(results)} fully funded
    scholarship(s). Click any card
    for complete details.
    </span>
</div>""", unsafe_allow_html=True)

            for i, s in enumerate(results):
                show_scholarship_card(s, i)

        # New search button
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(
            "🔄 Search a Different Country",
            use_container_width=True
        ):
            st.session_state["country"]  = None
            st.session_state["results"]  = []
            st.session_state["searched"] = False
            st.rerun()


# ════════════════════════════
# FULL DETAIL VIEW
# ════════════════════════════

elif st.session_state.get("selected") is not None:
    idx = st.session_state["selected"]
    results = st.session_state["results"]

    if results and idx < len(results):
        show_full_details(results[idx])


# ════════════════════════════
# FOOTER
# ════════════════════════════

st.markdown(
    "<div class='soft-divider'></div>",
    unsafe_allow_html=True
)
st.markdown("""
<div style="text-align:center;
color:#95A5A6;font-size:12px;
padding-bottom:20px;line-height:1.8">
    ScholarAI &nbsp;·&nbsp;
    Powered by AI + Real-Time Web Search
    &nbsp;·&nbsp;
    Helping students worldwide find
    fully funded scholarships 🌍<br>
    <span style="font-size:11px">
    Always verify deadlines and requirements
    on official scholarship websites before applying.
    </span>
</div>
""", unsafe_allow_html=True)