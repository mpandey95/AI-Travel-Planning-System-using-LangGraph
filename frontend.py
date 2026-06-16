import os
import streamlit as st
from datetime import datetime
from langchain_core.messages import HumanMessage
from main import app

st.set_page_config(
    page_title="AI Travel Booking System",
    page_icon="✈️",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, .stApp {
    font-family: 'Inter', sans-serif;
    background-color: #080d14;
}

/* ── Hero ── */
.hero-wrapper {
    position: relative;
    border-radius: 20px;
    overflow: hidden;
    margin-bottom: 2rem;
    height: 280px;
}
.hero-bg {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    filter: brightness(0.35);
    position: absolute;
    top: 0; left: 0;
}
.hero-content {
    position: relative;
    z-index: 2;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 2rem;
}
.hero-badge {
    background: rgba(58,123,213,0.25);
    border: 1px solid rgba(58,123,213,0.5);
    color: #7ab8f5 !important;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.3rem 0.9rem;
    border-radius: 20px;
    margin-bottom: 0.9rem;
    display: inline-block;
}
.hero-title {
    font-size: 2.6rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 0.6rem;
    line-height: 1.2;
}
.hero-sub {
    color: #94adc8;
    font-size: 1rem;
    max-width: 560px;
}

/* ── Input card ── */
.input-card {
    background: #0e1623;
    border: 1px solid #1e2e44;
    border-radius: 16px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.5rem;
}
.input-label {
    color: #7ab8f5;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

/* ── Quick destinations ── */
.dest-row {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin: 0.8rem 0 1.2rem;
}
.dest-chip {
    background: #111b2b;
    border: 1px solid #1e3050;
    color: #f7fdf4;
    padding: 0.35rem 0.85rem;
    border-radius: 20px;
    font-size: 0.82rem;
    cursor: pointer;
    transition: all 0.2s;
}
.dest-chip:hover { background: #1a2e47; border-color: #3a7bd5; color: #fff; }

/* ── Generate button ── */
div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #1a6bbf 0%, #0d4a8a 50%, #0a3d75 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.85rem 2.5rem !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.03em !important;
    width: 100% !important;
    box-shadow: 0 0 24px rgba(26,107,191,0.35), 0 4px 15px rgba(0,0,0,0.4) !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stButton"] > button:hover {
    box-shadow: 0 0 40px rgba(26,107,191,0.6), 0 6px 20px rgba(0,0,0,0.5) !important;
    transform: translateY(-2px) !important;
    background: linear-gradient(135deg, #2278d4 0%, #1057a0 50%, #0d4a8a 100%) !important;
}
div[data-testid="stButton"] > button:active {
    transform: translateY(0px) !important;
}

/* ── Agent status cards ── */
[data-testid="stStatusWidget"] {
    background: #0e1a2e !important;
    border: 1px solid #1e3050 !important;
    border-radius: 12px !important;
}
[data-testid="stStatusWidget"] > div:first-child {
    background: #0e1a2e !important;
    border-radius: 12px 12px 0 0 !important;
}
[data-testid="stStatusWidget"] details,
[data-testid="stStatusWidget"] details > div,
[data-testid="stStatusWidget"] [data-testid="stVerticalBlock"] {
    background: #0a1520 !important;
    color: #ffffff !important;
    padding: 0.25rem 0.5rem !important;
}
[data-testid="stStatusWidget"] * { color: #ffffff !important; }
[data-testid="stStatusWidget"] a { color: #4ea8f0 !important; }
[data-testid="stStatusWidget"] hr { border-color: #1e3050 !important; }

/* ── Section headers ── */
.sec-head {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 2rem 0 0.75rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #1e2e44;
}
.sec-head span { font-size: 1.15rem; font-weight: 600; color: #e0edf8; }

/* ── Metric bar ── */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1.5rem 0;
}
.metric-box {
    flex: 1;
    background: #0e1623;
    border: 1px solid #1e2e44;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
}
.metric-val { font-size: 1.8rem; font-weight: 700; color: #4ea8f0; }
.metric-lbl { font-size: 0.78rem; color: #5a7a96; margin-top: 0.2rem; text-transform: uppercase; letter-spacing: 0.08em; }

/* ── Final plan ── */
.final-card {
    background: linear-gradient(160deg, #0c1a2e 0%, #0a1520 100%);
    border: 1px solid #1e3a5c;
    border-left: 4px solid #3a7bd5;
    border-radius: 14px;
    padding: 1.8rem;
    line-height: 1.8;
    color: #cce0f5;
    font-size: 0.95rem;
}

/* ── Save bar ── */
.save-bar {
    background: #0e1623;
    border: 1px solid #1e2e44;
    border-radius: 10px;
    padding: 0.85rem 1.2rem;
    color: #5a8ab0;
    font-size: 0.88rem;
    margin-top: 0.5rem;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #090e18 !important;
    border-right: 1px solid #141f30 !important;
}
.sidebar-chip {
    background: #0e1a2b;
    border: 1px solid #1a2e44;
    border-radius: 8px;
    padding: 0.45rem 0.75rem;
    margin-bottom: 0.4rem;
    font-size: 0.83rem;
    color: #7aa8cc;
}
.sidebar-title { color: #e0edf8; font-size: 1rem; font-weight: 600; margin: 1rem 0 0.5rem; }

/* Hide branding */
#MainMenu, footer, header { visibility: hidden; }

/* Textarea */
.stTextArea textarea {
    background: #0a1520 !important;
    border: 1px solid #1e2e44 !important;
    border-radius: 10px !important;
    color: #e8f4ff !important;
    font-size: 0.95rem !important;
    resize: none !important;
}
.stTextArea textarea:focus {
    border-color: #3a7bd5 !important;
    box-shadow: 0 0 0 2px rgba(58,123,213,0.2) !important;
}
.stTextArea textarea::placeholder { color: #4a6a85 !important; }

/* Text input (sidebar User ID field) */
input[type="text"], .stTextInput input {
    background: #0e1a2b !important;
    border: 1px solid #1a2e44 !important;
    border-radius: 8px !important;
    color: #e0edf8 !important;
}
input[type="text"]:focus, .stTextInput input:focus {
    border-color: #3a7bd5 !important;
    box-shadow: 0 0 0 2px rgba(58,123,213,0.2) !important;
}
input[type="text"]::placeholder { color: #3a5570 !important; }

/* All Streamlit labels — dark bg → light text */
.stTextInput label, .stTextArea label,
.stSelectbox label, .stNumberInput label {
    color: #7ab8f5 !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
}

/* General markdown / paragraph text */
.stMarkdown p, .stMarkdown li, .stMarkdown td, .stMarkdown th {
    color: #cce0f5 !important;
}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 { color: #e8f4ff !important; }
.stMarkdown code {
    background: #0e1a2b !important;
    color: #7ab8f5 !important;
    padding: 0.15em 0.4em;
    border-radius: 4px;
}

/* Metric labels — was #5a7a96 (too dim on dark bg) */
.metric-lbl { color: #7aa8cc !important; }

/* Save bar — was #5a8ab0 (slightly dim) */
.save-bar { color: #8ab8d8 !important; }
.save-bar code { color: #7ab8f5 !important; background: #0a1520 !important; }

/* Streamlit warning / info / success on dark bg */
.stAlert { background: #0e1a2b !important; border-radius: 10px !important; }
.stAlert p, .stAlert div { color: #e0edf8 !important; }

/* Sidebar text & dividers */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown { color: #a0c4e0 !important; }
section[data-testid="stSidebar"] hr { border-color: #1a2e44 !important; }

/* Download button — light bg → dark text  */
div[data-testid="stDownloadButton"] > button {
    background: #1a3a5c !important;
    color: #e8f4ff !important;
    border: 1px solid #2a5080 !important;
    border-radius: 10px !important;
}

/* ── Realtime Stepper ── */
.stepper-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0f1b2d;
    border: 1px solid #1f3556;
    border-radius: 12px;
    padding: 1.2rem;
    margin-bottom: 2rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
.stepper-step {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
}
.stepper-step:not(:last-child)::after {
    content: '';
    position: absolute;
    top: 20px;
    left: calc(50% + 20px);
    right: calc(-50% + 20px);
    height: 3px;
    background: #1f3556;
    z-index: 1;
}
.stepper-step.completed:not(:last-child)::after {
    background: #4ea8f0;
}
.step-icon {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #0b1424;
    border: 2px solid #1f3556;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    color: #5a7a96;
    z-index: 2;
    transition: all 0.3s ease;
}
.stepper-step.active .step-icon {
    border-color: #4ea8f0;
    background: #1a3a5c;
    color: #4ea8f0;
    box-shadow: 0 0 15px rgba(78, 168, 240, 0.4);
    animation: pulse 1.5s infinite alternate;
}
.stepper-step.completed .step-icon {
    border-color: #4caf50;
    background: #1b3a24;
    color: #4caf50;
    box-shadow: 0 0 10px rgba(76, 175, 80, 0.3);
}
.step-label {
    font-size: 0.8rem;
    font-weight: 600;
    margin-top: 0.5rem;
    color: #5a7a96;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.stepper-step.active .step-label {
    color: #4ea8f0;
}
.stepper-step.completed .step-label {
    color: #e0edf8;
}

@keyframes pulse {
    0% { transform: scale(1); }
    100% { transform: scale(1.08); }
}

/* ── Route Visual ── */
.route-card {
    background: #0e1623;
    border: 1px solid #1e2e44;
    border-radius: 12px;
    padding: 1.5rem;
    margin: 1.5rem 0;
    text-align: center;
}
.route-path {
    display: flex;
    align-items: center;
    justify-content: space-around;
    position: relative;
    margin: 1rem 0;
}
.route-line {
    position: absolute;
    top: 50%;
    left: 10%;
    right: 10%;
    height: 2px;
    border-top: 2px dashed #3a7bd5;
    z-index: 1;
}
.route-node {
    background: #0e1623;
    padding: 0 10px;
    z-index: 2;
    font-weight: 700;
    color: #e0edf8;
}

/* ── Interactive Day Cards ── */
.day-card {
    background: #0f1b2d;
    border: 1px solid #1f3556;
    border-radius: 10px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    transition: transform 0.2s;
}
.day-card:hover {
    transform: translateY(-2px);
    border-color: #3a7bd5;
}
.day-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 1.1rem;
    font-weight: 700;
    color: #7ab8f5;
    margin-bottom: 0.8rem;
    border-bottom: 1px solid #1f3556;
    padding-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<div class='sidebar-title'>🌍 AI Travel Planner</div>", unsafe_allow_html=True)
    st.markdown("---")

    thread_id = st.text_input("👤 User ID", value="mpandey95",
                              help="Your session ID — keeps travel history across queries")

    st.markdown("<div class='sidebar-title'>Powered by</div>", unsafe_allow_html=True)
    for tech in ["🔗 LangGraph", "🧠 Groq · LLaMA 3.3 70B", "🐘 PostgreSQL", "🔍 Tavily Search", "✈️ AviationStack"]:
        st.markdown(f"<div class='sidebar-chip'>{tech}</div>", unsafe_allow_html=True)

    st.markdown("<div class='sidebar-title'>Agent Pipeline</div>", unsafe_allow_html=True)
    for step in ["① Flight Agent", "② Hotel Agent", "③ Itinerary Agent", "④ Final Agent"]:
        st.markdown(f"<div class='sidebar-chip'>{step}</div>", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrapper">
    <img class="hero-bg"
         src="https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=1400&q=80"
         alt="airplane above clouds"/>
    <div class="hero-content">
        <div class="hero-badge">✦ Multi-Agent AI System</div>
        <div class="hero-title">✈️ AI Travel Booking System</div>
        <div class="hero-sub">Four specialized agents work together — searching flights, hotels, building an itinerary, and delivering your perfect trip plan.</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Destination image strip ───────────────────────────────────────────────────
DESTINATIONS = [
    ("🇯🇵 Tokyo",     "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=300&q=70"),
    ("🇫🇷 Paris",     "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=300&q=70"),
    ("🇹🇭 Bangkok",   "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=300&q=70"),
    ("🇮🇹 Rome",      "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=300&q=70"),
    ("🇦🇪 Dubai",     "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=300&q=70"),
]

cols = st.columns(5)
for col, (name, img_url) in zip(cols, DESTINATIONS):
    with col:
        st.markdown(f"""
        <div style="border-radius:10px;overflow:hidden;position:relative;height:90px;cursor:pointer;">
            <img src="{img_url}" style="width:100%;height:100%;object-fit:cover;filter:brightness(0.55);" />
            <div style="position:absolute;bottom:8px;left:0;right:0;text-align:center;
                        color:#fff;font-size:0.8rem;font-weight:600;">{name}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("<div class='input-label'>🗺️ Describe your trip</div>", unsafe_allow_html=True)

QUICK = ["7-day Japan under ₹2L", "Paris trip for 5 days", "Dubai weekend trip", "Bali backpacking 10 days"]
qcols = st.columns(len(QUICK))
quick_fill = ""
for qc, label in zip(qcols, QUICK):
    with qc:
        if st.button(label, key=f"q_{label}"):
            quick_fill = label

user_query = st.text_area(
    "",
    value=quick_fill,
    placeholder="e.g. Plan a complete 7-day Japan trip including flights, hotels and sightseeing under ₹2 lakhs",
    height=100,
    label_visibility="collapsed",
)

generate = st.button("🚀  Generate My Travel Plan", use_container_width=True)

# ── Agent pipeline ────────────────────────────────────────────────────────────
AGENT_META = {
    "flight_agent":    ("✈️", "Flight Agent"),
    "hotel_agent":     ("🏨", "Hotel Agent"),
    "itinerary_agent": ("🗓️", "Itinerary Agent"),
    "final_agent":     ("🧠", "Final Agent"),
}

import re

def parse_itinerary_days(itinerary_text):
    if not itinerary_text:
        return None
    # Extract headers like "Day 1", "Day 2", "Day 1:", etc.
    day_headers = list(re.finditer(r'(?:^|\n)(?:#+\s*|\*\*|\*|-|)\s*(Day\s+\d+[:\s\-\*]*.*?)(?=\n(?:#+\s*|\*\*|\*|-|)\s*Day\s+\d+|\Z)', itinerary_text, re.IGNORECASE | re.DOTALL))
    
    if not day_headers:
        return None
        
    days = []
    for i in range(len(day_headers)):
        start = day_headers[i].start()
        end = day_headers[i+1].start() if i+1 < len(day_headers) else len(itinerary_text)
        day_content = itinerary_text[start:end].strip()
        
        title_match = re.match(r'(?:^|\n)(?:#+\s*|\*\*|\*|-|)\s*(Day\s+\d+[:\s\-\*]*[^\n]*)', day_content, re.IGNORECASE)
        title = title_match.group(1).strip("*#:- ") if title_match else f"Day {i+1}"
        
        body = day_content
        if title_match:
            body = day_content[title_match.end():].strip()
            
        days.append({"title": title, "body": body})
    return days

def render_stepper(current_node, status_map, placeholder):
    steps = [
        ("flight_agent", "✈️", "Flights"),
        ("hotel_agent", "🏨", "Hotels"),
        ("itinerary_agent", "🗓️", "Itinerary"),
        ("final_agent", "🧠", "Finalize")
    ]
    
    html = '<div class="stepper-container">'
    for node_id, icon, label in steps:
        status = status_map.get(node_id, "pending")
        if node_id == current_node:
            status = "active"
        
        class_name = f"stepper-step {status}"
        html += f"""
        <div class="{class_name}">
            <div class="step-icon">{icon}</div>
            <div class="step-label">{label}</div>
        </div>
        """
    html += '</div>'
    placeholder.markdown(html, unsafe_allow_html=True)


if generate:
    if not user_query.strip():
        st.warning("Please describe your trip first.")
    else:
        config = {"configurable": {"thread_id": thread_id}}
        collected = {"flight_results": "", "hotel_results": "",
                     "itinerary": "", "final_response": "", "llm_calls": 0}

        st.markdown("---")
        st.markdown("<div class='sec-head'><span>🤖 Real-Time Planning Agent Pipeline</span></div>",
                    unsafe_allow_html=True)
        
        # Initialize stepper progress
        stepper_placeholder = st.empty()
        status_map = {
            "flight_agent": "pending",
            "hotel_agent": "pending",
            "itinerary_agent": "pending",
            "final_agent": "pending"
        }
        render_stepper(None, status_map, stepper_placeholder)

        try:
            for chunk in app.stream(
                {
                    "messages": [HumanMessage(content=user_query)],
                    "user_query": user_query,
                    "flight_results": "",
                    "hotel_results": "",
                    "itinerary": "",
                    "llm_calls": 0,
                },
                config=config,
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    # Set active state
                    status_map[node_name] = "active"
                    render_stepper(node_name, status_map, stepper_placeholder)
                    
                    icon, label = AGENT_META.get(node_name, ("🔧", node_name))

                    with st.status(f"{icon}  {label} (Executing...)", state="running", expanded=True) as status_widget:
                        if node_name == "flight_agent":
                            text = state_update.get("flight_results", "")
                            collected["flight_results"] = text
                            st.markdown(text or "_No flight data returned._")

                        elif node_name == "hotel_agent":
                            text = state_update.get("hotel_results", "")
                            collected["hotel_results"] = text
                            st.markdown(text or "_No hotel data returned._")

                        elif node_name == "itinerary_agent":
                            text = state_update.get("itinerary", "")
                            collected["itinerary"] = text
                            st.markdown(text or "_No itinerary generated._")

                        elif node_name == "final_agent":
                            msgs = state_update.get("messages", [])
                            text = msgs[-1].content if msgs else ""
                            collected["final_response"] = text
                            st.markdown(text or "_No final response._")

                        collected["llm_calls"] = state_update.get("llm_calls", collected["llm_calls"])
                        
                        # Collapse step automatically when complete
                        status_widget.update(label=f"{icon}  {label} (Completed)", state="complete", expanded=False)
                        status_map[node_name] = "completed"
                        render_stepper(None, status_map, stepper_placeholder)
        except Exception as e:
            err_msg = str(e).lower()
            if "invalid_api_key" in err_msg or "authentication" in err_msg or "401" in err_msg:
                st.error("🔑 **Authentication Error:** The Groq API Key configured in your `.env` file is invalid. Please open the `.env` file, update `GROQ_API_KEY` with a valid key, and run `docker compose up -d` to restart.")
            elif "rate_limit" in err_msg or "429" in err_msg:
                st.error("⏳ **Rate Limit Exceeded:** You have hit the Groq API rate limit. Please try again in a few moments.")
            else:
                st.error(f"❌ **Execution Error:** {e}")
            st.stop()

        # Metrics
        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-box"><div class="metric-val">4</div><div class="metric-lbl">Agents Run</div></div>
            <div class="metric-box"><div class="metric-val">{collected['llm_calls']}</div><div class="metric-lbl">LLM Calls</div></div>
            <div class="metric-box"><div class="metric-val">✅</div><div class="metric-lbl">Status</div></div>
        </div>
        """, unsafe_allow_html=True)

        # Route summary and side-by-side layout
        if collected["final_response"]:
            # Route display
            st.markdown("<div class='sec-head'><span>🗺️ Route & Trip Summary</span></div>", unsafe_allow_html=True)
            
            # Extrapolate locations from query for a clean map mockup
            words = [w.strip("?,.()") for w in user_query.split()]
            city_keywords = [w for w in words if w.istitle() and len(w) > 2]
            dest_name = city_keywords[-1] if city_keywords else "Your Destination"
            origin_name = city_keywords[0] if len(city_keywords) > 1 else "Origin"
            
            st.markdown(f"""
            <div class="route-card">
                <div style="font-size:1.1rem; font-weight:600; color:#4ea8f0; margin-bottom:0.5rem;">✈️ Live Planned Route</div>
                <div class="route-path">
                    <div class="route-node">📍 {origin_name}</div>
                    <div class="route-line"></div>
                    <div class="route-node">🌍 {dest_name}</div>
                </div>
                <div style="color:#94adc8; font-size:0.85rem; margin-top:0.5rem;">Orchestrated by 4 AI Agents · Saved in PostgreSQL Checkpointer</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Accommodations & Flights side-by-side columns
            st.markdown("<div class='sec-head'><span>📋 Travel Logistics & Bookings</span></div>", unsafe_allow_html=True)
            col_left, col_right = st.columns(2)
            
            with col_left:
                with st.container(border=True):
                    st.subheader("✈️ Flight Estimates & Status")
                    st.markdown(collected["flight_results"] or "_No flight lookup results available._")
                    
            with col_right:
                with st.container(border=True):
                    st.subheader("🏨 Hotel Accommodations")
                    st.markdown(collected["hotel_results"] or "_No hotel lookup results available._")

            # Day-by-day Itinerary expandable timeline
            st.markdown("<div class='sec-head'><span>🗓️ Day-by-Day Interactive Itinerary</span></div>", unsafe_allow_html=True)
            days = parse_itinerary_days(collected["final_response"])
            if days:
                for day in days:
                    with st.expander(f"📅 {day['title']}", expanded=True):
                        st.markdown(day['body'])
            else:
                # Fallback to raw markdown if regex parsing fails
                st.markdown(f"<div class='final-card'>{collected['final_response']}</div>", unsafe_allow_html=True)

        # Save to disk
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"travel_plan_{timestamp}.md"
        save_dir = os.path.join(os.path.dirname(__file__), "travel_plans")
        os.makedirs(save_dir, exist_ok=True)

        file_content = f"""# Travel Plan
**Query:** {user_query}
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**User ID:** {thread_id}

---

## ✈️ Flight Information
{collected['flight_results'] or 'N/A'}

---

## 🏨 Hotel Information
{collected['hotel_results'] or 'N/A'}

---

## 🗓️ Itinerary
{collected['itinerary'] or 'N/A'}

---

## 🧠 Final Travel Plan
{collected['final_response'] or 'N/A'}

---
*LLM Calls: {collected['llm_calls']}*
"""
        with open(os.path.join(save_dir, filename), "w", encoding="utf-8") as f:
            f.write(file_content)

        dl_col, info_col = st.columns([1, 3])
        with dl_col:
            st.download_button("⬇️ Download Plan", data=file_content,
                               file_name=filename, mime="text/markdown",
                               use_container_width=True)
        with info_col:
            st.markdown(f"<div class='save-bar'>📁 Auto-saved → <code>travel_plans/{filename}</code></div>",
                        unsafe_allow_html=True)
