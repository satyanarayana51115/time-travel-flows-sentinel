import streamlit as st
from src.workflows import run_subscription_time_travel

st.set_page_config(
    page_title="Time Travel Flows Sentinel",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #0b0f14; color: #f0f6fc; }
    .block-container {
        padding-top: 3.2rem !important;
        padding-bottom: 1rem !important;
    }
    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        color: #f5c542;
        letter-spacing: 0.5px;
        margin-bottom: 0.1rem;
        line-height: 1.1;
    }
    .hero-sub {
        font-size: 1.05rem;
        color: #ffffff;
        margin-bottom: 0.7rem;
    }
    hr {
        margin-top: 0.3rem !important;
        margin-bottom: 0.7rem !important;
        border-color: #30363d !important;
    }
    .snap-card {
        background: #121821;
        border: 2px solid #2ea043;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }
    .snap-card-warn {
        background: #121821;
        border: 2px solid #f5c542;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }
    .snap-card-stop {
        background: #1a1215;
        border: 2px solid #f85149;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }
    .snap-title { font-size: 1.25rem; font-weight: 700; color: #ffffff; }
    .snap-meta { font-size: 1.02rem; color: #c9d1d9; margin-top: 3px; line-height: 1.35; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="hero-title">TIME TRAVEL FLOWS SENTINEL</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Zero-LLM Deterministic Workflow Replay & State-Snapshot Auditor</div>',
    unsafe_allow_html=True,
)

col1, col2 = st.columns([2, 1])
with col1:
    scenario = st.radio(
        "Select Time-Travel Scenario",
        options=[
            "Unpaid Cutoff (Day 18 -> SUSPENDED)",
            "Payment in Grace Window (Day 16 -> ACTIVE_PAID)",
        ],
        index=None,  # Idi pedithe default ga edi select avvadu
        horizontal=True,
    )
with col2:
    run_btn = st.button("RUN TIME-TRAVEL SIMULATION", use_container_width=True, type="primary")

if scenario is None:
    st.info("Select a scenario above and click **RUN TIME-TRAVEL SIMULATION** to start.")
    st.stop()

simulate_paid = "Payment in Grace Window" in scenario

if run_btn:
    st.session_state["timeline"] = run_subscription_time_travel(simulate_paid)
    st.session_state["last_mode"] = simulate_paid

if "timeline" not in st.session_state:
    st.info("Click **RUN TIME-TRAVEL SIMULATION** to run the selected scenario.")
    st.stop()

timeline = st.session_state["timeline"]

m1, m2, m3 = st.columns(3)
m1.metric("TOTAL SNAPSHOTS", len(timeline))
m2.metric("FINAL STATUS", timeline[-1]["status"])
m3.metric("ACCESS ENABLED", "YES" if timeline[-1]["state"]["access_enabled"] else "NO")

st.markdown("---")
for snap in timeline:
    status = snap["status"]
    css_class = "snap-card"
    if status == "GRACE_PERIOD":
        css_class = "snap-card-warn"
    elif status == "SUSPENDED":
        css_class = "snap-card-stop"

    st.markdown(
        f"""
        <div class="{css_class}">
            <div class="snap-title">{snap['step_name']} &nbsp;|&nbsp; <span style="color:#f5c542;">{status}</span></div>
            <div class="snap-meta">
                <b>UTC Timestamp:</b> {snap['timestamp_utc']}<br>
                <b>Notes:</b> {snap['notes']}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )