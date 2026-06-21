import streamlit as st
from groq import Groq
import json
import requests
import streamlit.components.v1 as components

st.set_page_config(
    page_title="HomeworkAI — Learn in Your Language",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── PASTE YOUR GROQ KEY BELOW ──
GROQ_KEY = st.secrets["GROQ_KEY"]
client = Groq(api_key=GROQ_KEY)
LANGUAGES = {
    "Simple English 🇬🇧": "Simple English",
    "Urdu 🇵🇰":           "Urdu",
    "Arabic 🇸🇦":         "Arabic",
    "Portuguese 🇧🇷":     "Portuguese",
    "French 🇫🇷":         "French",
    "Japanese 🇯🇵":       "Japanese",
    "German 🇩🇪":         "German",
    "Hindi 🇮🇳":          "Hindi",
    "Spanish 🇪🇸":        "Spanish"
}

TOPIC_ANIMATIONS = {
    "photosynthesis": "https://assets2.lottiefiles.com/packages/lf20_tljjahng.json",
    "plant":          "https://assets2.lottiefiles.com/packages/lf20_tljjahng.json",
    "flower":         "https://assets2.lottiefiles.com/packages/lf20_tljjahng.json",
    "leaf":           "https://assets2.lottiefiles.com/packages/lf20_tljjahng.json",
    "tree":           "https://assets2.lottiefiles.com/packages/lf20_tljjahng.json",
    "nature":         "https://assets2.lottiefiles.com/packages/lf20_tljjahng.json",
    "water":          "https://assets5.lottiefiles.com/packages/lf20_puciaact.json",
    "rain":           "https://assets5.lottiefiles.com/packages/lf20_puciaact.json",
    "ocean":          "https://assets5.lottiefiles.com/packages/lf20_puciaact.json",
    "river":          "https://assets5.lottiefiles.com/packages/lf20_puciaact.json",
    "math":           "https://assets5.lottiefiles.com/packages/lf20_fcfjwiyb.json",
    "number":         "https://assets5.lottiefiles.com/packages/lf20_fcfjwiyb.json",
    "algebra":        "https://assets5.lottiefiles.com/packages/lf20_fcfjwiyb.json",
    "geometry":       "https://assets5.lottiefiles.com/packages/lf20_fcfjwiyb.json",
    "friction":       "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "force":          "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "science":        "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "atom":           "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "molecule":       "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "chemistry":      "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "physics":        "https://assets3.lottiefiles.com/packages/lf20_RItkEz.json",
    "space":          "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "star":           "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "planet":         "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "earth":          "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "solar":          "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "galaxy":         "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "moon":           "https://assets1.lottiefiles.com/packages/lf20_ggwq3sln.json",
    "brain":          "https://assets4.lottiefiles.com/packages/lf20_hxroxnjq.json",
    "think":          "https://assets4.lottiefiles.com/packages/lf20_hxroxnjq.json",
    "memory":         "https://assets4.lottiefiles.com/packages/lf20_hxroxnjq.json",
    "mind":           "https://assets4.lottiefiles.com/packages/lf20_hxroxnjq.json",
    "psychology":     "https://assets4.lottiefiles.com/packages/lf20_hxroxnjq.json",
    "heart":          "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "blood":          "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "body":           "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "lymph":          "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "biology":        "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "cell":           "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "dna":            "https://assets9.lottiefiles.com/packages/lf20_kxsd2ytm.json",
    "human":          "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "health":         "https://assets5.lottiefiles.com/packages/lf20_touohxv0.json",
    "money":          "https://assets8.lottiefiles.com/packages/lf20_06a6pf9o.json",
    "finance":        "https://assets8.lottiefiles.com/packages/lf20_06a6pf9o.json",
    "economy":        "https://assets8.lottiefiles.com/packages/lf20_06a6pf9o.json",
    "business":       "https://assets8.lottiefiles.com/packages/lf20_06a6pf9o.json",
    "crypto":         "https://assets8.lottiefiles.com/packages/lf20_06a6pf9o.json",
    "bank":           "https://assets8.lottiefiles.com/packages/lf20_06a6pf9o.json",
    "book":           "https://assets3.lottiefiles.com/packages/lf20_1cazwtnc.json",
    "read":           "https://assets3.lottiefiles.com/packages/lf20_1cazwtnc.json",
    "study":          "https://assets3.lottiefiles.com/packages/lf20_1cazwtnc.json",
    "history":        "https://assets3.lottiefiles.com/packages/lf20_1cazwtnc.json",
    "geography":      "https://assets3.lottiefiles.com/packages/lf20_1cazwtnc.json",
    "language":       "https://assets3.lottiefiles.com/packages/lf20_1cazwtnc.json",
    "computer":       "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json",
    "code":           "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json",
    "programming":    "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json",
    "software":       "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json",
    "internet":       "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json",
    "default":        "https://assets9.lottiefiles.com/packages/lf20_kxsd2ytm.json"
}

if "history" not in st.session_state:
    st.session_state.history = []


# ════════════════════════════
# HELPER FUNCTIONS
# ════════════════════════════

def load_lottie(url):
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def get_animation(topic):
    topic_lower = topic.lower()
    noise = [
        "explain", "what", "is", "are", "how",
        "does", "the", "a", "an", "process",
        "system", "tell", "me", "about",
        "describe", "define", "give"
    ]
    words = [
        w for w in topic_lower.split()
        if w not in noise
    ]
    for word in words:
        for keyword, url in TOPIC_ANIMATIONS.items():
            if keyword == "default":
                continue
            if keyword in word or word in keyword:
                data = load_lottie(url)
                if data:
                    return data
    return load_lottie(TOPIC_ANIMATIONS["default"])


def get_image_url(description):
    clean = description.replace(" ", "%20")
    return (
        "https://image.pollinations.ai/prompt/"
        "educational%20illustration%20of%20"
        + clean +
        "%20colorful%20simple%20for%20students"
        "%20white%20background"
        "?width=600&height=400&nologo=true"
    )


def explain_topic(topic, language):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a JSON API. "
                        "You ONLY output raw JSON. "
                        "No markdown. No backticks. "
                        "No explanation. No intro text. "
                        "ONLY the JSON object itself.\n\n"
                        "Respond in " + language + " language.\n"
                        "Language script rules:\n"
                        "Urdu = اردو script only\n"
                        "Arabic = Arabic script only\n"
                        "Hindi = Hindi script only\n"
                        "Simple English = very simple "
                        "words for a 10 year old\n\n"
                        "IMPORTANT: every text value must be "
                        "ONE single line with no line breaks. "
                        "If detailed_info needs two parts, "
                        "join them using the marker [NEWPARA] "
                        "instead of pressing enter.\n\n"
                        "Output this JSON and nothing else:\n"
                        "{"
                        '"explanation":"2-3 sentences",'
                        '"detailed_info":"first part explains '
                        'what and how, minimum 4 sentences. '
                        'then [NEWPARA] then second part '
                        'explains why and real life uses, '
                        'minimum 4 sentences. all on one line, '
                        'no real line breaks.",'
                        '"example":"one real life example",'
                        '"remember_tip":"one memory tip",'
                        '"fun_fact":"one fun fact",'
                        '"image_description":"5 english words",'
                        '"key_points":["point1","point2","point3"],'
                        '"diagram":"flowchart TD [NEWLINE]'
                        '    A[Topic] --> B[Part1] [NEWLINE]'
                        '    A --> C[Part2] [NEWLINE]'
                        '    B --> D[Result] [NEWLINE]'
                        '    C --> D",'
                        '"video_search":"5 word youtube search"'
                        "}"
                    )
                },
                {
                    "role": "user",
                    "content": "Topic: " + topic
                }
            ],
            temperature=0.1
        )

        raw = response.choices[0].message.content.strip()

        # Remove markdown wrapping if present
        raw = raw.replace("```json", "")
        raw = raw.replace("```JSON", "")
        raw = raw.replace("```", "")
        raw = raw.strip()

        # Extract only the JSON object
        start = raw.find("{")
        end   = raw.rfind("}") + 1

        if start == -1 or end == 0:
            return {"error": "No JSON found in reply."}

        raw = raw[start:end]

        # Remove invisible control characters that break JSON
        raw = raw.replace("\n", " ")
        raw = raw.replace("\r", " ")
        raw = raw.replace("\t", " ")

        return json.loads(raw)

    except json.JSONDecodeError as e:
        return {
            "error": (
                "JSON parse error: " + str(e) +
                " — Raw reply was: " + raw[:200]
            )
        }
    except Exception as e:
        return {
            "error": "Something went wrong: " + str(e)
        }


# ════════════════════════════
# SIDEBAR
# ════════════════════════════
with st.sidebar:
    st.title("HomeworkAI 🎓")
    st.markdown("---")
    st.markdown("### How to use")
    st.markdown("""
1. Choose your language
2. Type any topic or question
3. Click **Explain to me!**
4. Get your complete visual lesson
""")
    st.markdown("---")
    st.markdown("### What you get")
    st.markdown(
        "- 🌍 Works for students worldwide\n"
        "- 🗣️ **"
        + str(len(LANGUAGES))
        + " languages** supported\n"
        "- 📖 Simple overview\n"
        "- 📚 Detailed explanation\n"
        "- 💡 Real-life example\n"
        "- 🖼️ AI-generated picture\n"
        "- ✅ Key points\n"
        "- ⚡ Fun fact\n"
        "- 📊 Flow diagram\n"
        "- 🎥 YouTube video\n"
        "- 🎬 Topic animation\n"
        "- 🧠 Memory tip\n"
        "- 🚫 Zero cramming\n"
    )
    st.markdown("---")
    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()


# ════════════════════════════
# MAIN PAGE
# ════════════════════════════
st.title("HomeworkAI 🎓")
st.subheader("Learn anything — in your own language")
st.caption(
    "Type any topic. Get a detailed explanation, "
    "animation, picture, diagram and video "
    "— all in one place."
)
st.divider()

m1, m2, m3, m4 = st.columns(4)
m1.metric("🌍 Countries",  "50+")
m2.metric("🗣️ Languages",  str(len(LANGUAGES)))
m3.metric("👩‍🎓 Age Group", "10-25")
m4.metric("🧠 Method",     "Zero Cramming")
st.divider()

c1, c2 = st.columns([1, 2])
with c1:
    lang_display = st.selectbox(
        "Your language:",
        list(LANGUAGES.keys())
    )
    language = LANGUAGES[lang_display]

with c2:
    topic = st.text_input(
        "Your topic or question:",
        placeholder="e.g. What is photosynthesis?"
    )

explain_clicked = st.button(
    "✨ Explain to me!",
    use_container_width=True
)


# ════════════════════════════
# RESULTS
# ════════════════════════════
if explain_clicked:
    if not topic.strip():
        st.warning("Please type a topic first!")
    else:
        with st.spinner(
            "Building your complete visual lesson..."
        ):
            result    = explain_topic(topic, language)
            anim_data = get_animation(topic)

        if "error" in result:
            st.error(result["error"])

        else:
            st.success(
                "Your complete visual lesson "
                "is ready! 🎓"
            )
            st.divider()

            # ── ROW 1 — Simple Overview ──
            st.markdown("### 📖 Simple Overview")
            st.write(result.get("explanation", ""))
            st.divider()

            # ── ROW 2 — Detailed Information ──
            st.markdown("### 📚 Detailed Information")
            detailed = result.get("detailed_info", "")
            if detailed:
                paras = [
                    p.strip()
                    for p in detailed.split("[NEWPARA]")
                    if p.strip()
                ]
                for para in paras:
                    st.markdown(
                        "<p style='font-size:15px;"
                        "line-height:1.9;"
                        "color:#1a1a1a;"
                        "margin-bottom:18px;"
                        "text-align:justify'>"
                        + para + "</p>",
                        unsafe_allow_html=True
                    )
            st.divider()

            # ── ROW 3 — Real life example ──
            st.markdown("### 💡 Real-life Example")
            st.write(result.get("example", ""))
            st.divider()

            # ── ROW 4 — Picture + Key Points ──
            col_c, col_d = st.columns(2)

            with col_c:
                st.markdown("### 🖼️ AI Generated Picture")
                st.image(
                    get_image_url(
                        result.get(
                            "image_description", topic
                        )
                    ),
                    caption="Visual: " + topic,
                    use_container_width=True
                )

            with col_d:
                st.markdown("### ✅ Key Points")
                for pt in result.get("key_points", []):
                    st.markdown(
                        "<div style='background:#f0f7ff;"
                        "padding:10px 14px;"
                        "border-radius:8px;"
                        "border-left:4px solid #4A90E2;"
                        "margin-bottom:8px;"
                        "font-size:14px'>"
                        "• " + pt + "</div>",
                        unsafe_allow_html=True
                    )
                fun = result.get("fun_fact", "")
                if fun:
                    st.info("⚡ Fun Fact: " + fun)

            st.divider()

            # ── ROW 5 — Diagram + Video ──
            col_e, col_f = st.columns(2)

            with col_e:
                st.markdown("### 📊 Flow Diagram")
                diagram = result.get("diagram", "")
                if diagram:
                    safe = diagram.replace(
                        "[NEWLINE]", "\n"
                    )
                    safe = safe.replace("`", "")
                    components.html(
                        "<!DOCTYPE html><html><head>"
                        "<script src='https://cdn.jsdelivr"
                        ".net/npm/mermaid@10/dist/"
                        "mermaid.min.js'></script>"
                        "<style>body{margin:0;"
                        "background:white;padding:10px}"
                        ".mermaid{font-size:14px}"
                        "</style></head><body>"
                        "<div class='mermaid'>"
                        + safe +
                        "</div><script>"
                        "mermaid.initialize({"
                        "startOnLoad:true,"
                        "theme:'default'"
                        "});</script>"
                        "</body></html>",
                        height=320
                    )
                else:
                    st.info("Diagram not available.")

            with col_f:
                st.markdown("### 🎥 Watch on YouTube")
                vsearch = result.get(
                    "video_search", topic
                )
                vplus  = vsearch.replace(" ", "+")
                vspace = vsearch.replace(" ", "%20")
                yt_link = (
                    "https://www.youtube.com/results"
                    "?search_query=" + vplus
                )
                st.markdown(
                    "<a href='"
                    + yt_link
                    + "' target='_blank'>"
                    "<button style='background:#FF0000;"
                    "color:white;padding:12px 20px;"
                    "border:none;border-radius:8px;"
                    "font-size:14px;cursor:pointer;"
                    "width:100%;margin-bottom:12px'>"
                    "▶️ Open YouTube: "
                    + vsearch
                    + "</button></a>",
                    unsafe_allow_html=True
                )
                components.html(
                    "<iframe width='100%' height='260'"
                    " src='https://www.youtube.com"
                    "/embed?listType=search&list="
                    + vspace
                    + "+for+students'"
                    " frameborder='0'"
                    " allow='accelerometer;autoplay;"
                    "clipboard-write;encrypted-media;"
                    "gyroscope;picture-in-picture'"
                    " allowfullscreen></iframe>",
                    height=270
                )

            st.divider()

            # ── ROW 6 — Animation + Memory tip ──
            col_g, col_h = st.columns(2)

            with col_g:
                st.markdown("### 🎬 Topic Animation")
                if anim_data:
                    try:
                        from streamlit_lottie import (
                            st_lottie
                        )
                        st_lottie(
                            anim_data,
                            height=300,
                            key="anim"
                        )
                    except Exception:
                        st.info(
                            "Run: "
                            "pip install streamlit-lottie"
                        )
                else:
                    st.info(
                        "No animation found "
                        "for this topic."
                    )

            with col_h:
                st.markdown(
                    "### 🧠 Remember it like this"
                )
                st.write(result.get("remember_tip", ""))
                st.markdown(
                    "<br>", unsafe_allow_html=True
                )
                st.markdown(
                    "<div style='background:#f0fff4;"
                    "padding:16px;"
                    "border-radius:10px;"
                    "border-left:4px solid #38a169'>"
                    "<b>💪 You have got this!</b>"
                    "<br><br>"
                    "Understanding is always better "
                    "than memorizing. Read it once, "
                    "think about it, then explain it "
                    "to someone else — that is how you "
                    "truly learn and never forget."
                    "</div>",
                    unsafe_allow_html=True
                )

            # Save to history
            st.session_state.history.append({
                "topic":       topic,
                "language":    language,
                "explanation": result.get(
                    "explanation", ""
                )
            })


# ════════════════════════════
# STUDY HISTORY
# ════════════════════════════
if st.session_state.history:
    st.divider()
    st.markdown("### 📚 Your Study History")
    count = len(st.session_state.history)
    st.write(
        "You have studied **"
        + str(count)
        + "** topic(s) this session."
    )
    for item in reversed(st.session_state.history):
        with st.expander(
            "📖 "
            + item["topic"]
            + " ("
            + item["language"]
            + ")"
        ):
            st.write(item["explanation"])


# ════════════════════════════
# FOOTER
# ════════════════════════════
st.divider()
st.markdown(
    "<div style='text-align:center;"
    "color:gray;font-size:12px'>"
    "HomeworkAI &nbsp;·&nbsp; "
    "Built with Python and Groq API"
    "&nbsp;·&nbsp; "
    "Helping students worldwide learn "
    "in their own language 🌍"
    "</div>",
    unsafe_allow_html=True
)