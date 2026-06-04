"""
app.py — Travel Planning Agent
Modern, clean Streamlit UI. All text always visible.
Run: uv run streamlit run app.py
"""

import os
import time
from datetime import datetime, date, timedelta
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Travel Planning Agent",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  html, body, [class*="css"] { font-family: 'Inter','Segoe UI',sans-serif; }
  .stApp { background: #F0F4F8 !important; }

  p,span,div,label,li,td,th,h1,h2,h3,h4,small { color: #1A202C !important; }

  [data-testid="stSidebar"] { background: #1E293B !important; border-right:1px solid #334155; }
  [data-testid="stSidebar"] p,
  [data-testid="stSidebar"] span,
  [data-testid="stSidebar"] div,
  [data-testid="stSidebar"] label,
  [data-testid="stSidebar"] li,
  [data-testid="stSidebar"] small,
  [data-testid="stSidebar"] h1,
  [data-testid="stSidebar"] h2,
  [data-testid="stSidebar"] h3 { color: #E2E8F0 !important; }
  [data-testid="stSidebar"] .stMarkdown p { color: #CBD5E1 !important; }
  [data-testid="stSidebar"] input,[data-testid="stSidebar"] select {
    background: #334155 !important; color: #F1F5F9 !important; border:1px solid #475569 !important;
  }

  .section-title {
    font-size:18px; font-weight:700; color:#0F172A !important;
    margin:24px 0 12px; padding-bottom:8px;
    border-bottom:2px solid #3B82F6; display:block;
  }

  .badge { display:inline-block; padding:2px 10px; border-radius:99px; font-size:12px; font-weight:600; }
  .badge-blue   { background:#DBEAFE; color:#1E40AF !important; }
  .badge-green  { background:#DCFCE7; color:#166534 !important; }
  .badge-orange { background:#FEF3C7; color:#92400E !important; }
  .badge-red    { background:#FEE2E2; color:#991B1B !important; }

  .option-card {
    background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px;
    padding:16px 18px; margin-bottom:10px;
  }
  .option-card:first-of-type { border-left:4px solid #3B82F6; }
  .option-title { font-size:15px; font-weight:700; color:#0F172A !important; margin:0 0 4px; }
  .option-sub   { font-size:13px; color:#475569 !important; margin:0 0 6px; }
  .option-price { font-size:20px; font-weight:800; color:#2563EB !important; margin:4px 0 2px; }
  .option-note  { font-size:11px; color:#94A3B8 !important; }
  .link-text    { font-size:13px; color:#3B82F6 !important; font-weight:500; }

  .step-done    { color:#22C55E !important; font-size:14px; font-weight:500; padding:4px 0; }
  .step-running { color:#F59E0B !important; font-size:14px; font-weight:600; padding:4px 0; }
  .step-pending { color:#94A3B8 !important; font-size:14px; padding:4px 0; }

  .api-ok  { color:#22C55E !important; font-weight:600; font-size:13px; }
  .api-err { color:#EF4444 !important; font-weight:600; font-size:13px; }

  [data-testid="stMetricValue"] { color:#0F172A !important; font-weight:700; }
  [data-testid="stMetricLabel"] { color:#64748B !important; font-size:13px; }

  .stTabs [data-baseweb="tab"] { color:#64748B !important; font-weight:500; font-size:14px; }
  .stTabs [aria-selected="true"] { color:#2563EB !important; font-weight:700; }

  .streamlit-expanderHeader { background:#F8FAFC !important; border:1px solid #E2E8F0 !important;
    border-radius:8px !important; color:#1E293B !important; font-weight:600 !important; }
  .streamlit-expanderHeader p { color:#1E293B !important; font-weight:600; }

  .stTextArea textarea {
    background:#FFFFFF !important; color:#1A202C !important;
    border:1.5px solid #CBD5E1 !important; border-radius:8px !important; font-size:14px !important;
  }
  .stTextArea label { color:#374151 !important; font-weight:600 !important; }
  .stSelectbox > div > div { background:#FFFFFF !important; color:#1A202C !important; border:1.5px solid #CBD5E1 !important; }

  .stButton > button[kind="primary"] {
    background:linear-gradient(135deg,#2563EB,#1D4ED8) !important;
    color:white !important; border:none !important; border-radius:8px !important;
    font-weight:600 !important; font-size:15px !important; padding:10px 24px !important;
    box-shadow:0 2px 8px rgba(37,99,235,0.3) !important;
  }
  .stButton > button[kind="primary"]:hover {
    background:linear-gradient(135deg,#1D4ED8,#1E40AF) !important; transform:translateY(-1px) !important;
  }
  .stDownloadButton > button {
    background:#FFFFFF !important; color:#2563EB !important;
    border:2px solid #2563EB !important; border-radius:8px !important; font-weight:600 !important;
  }

  #MainMenu, footer, .stDeployButton { visibility:hidden; }
  pre { background:#1E293B !important; color:#E2E8F0 !important; }
</style>
""", unsafe_allow_html=True)

for k,v in {"result":None,"running":False,"pdf_path":None}.items():
    if k not in st.session_state: st.session_state[k]=v

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✈️ Travel Agent")
    st.markdown("<small style='color:#94A3B8'>Groq + LangGraph</small>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**🔑 API Status**")
    checks = {
        "Groq LLM":      ("GROQ_API_KEY",         "your_groq_api_key_here"),
        "Tavily Search": ("TAVILY_API_KEY",        "your_tavily_api_key_here"),
        "OpenWeather":   ("OPENWEATHER_API_KEY",   "your_openweather_key_here"),
        "ExchangeRate":  ("EXCHANGERATE_API_KEY",  "your_exchangerate_key_here"),
    }
    api_status = {}
    for name,(env_key,placeholder) in checks.items():
        val = os.getenv(env_key,"")
        ok  = bool(val and val!=placeholder)
        api_status[env_key] = ok
        cls = "api-ok" if ok else "api-err"
        st.markdown(f"<p class='{cls}'>{'🟢' if ok else '🔴'} {name}</p>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**⚙️ Trip Settings**")
    num_travelers = st.number_input("👥 Travelers", min_value=1, max_value=20, value=2)
    budget        = st.number_input("💵 Budget (USD)", min_value=500, max_value=100000, value=4000, step=500)
    duration      = st.number_input("📅 Days", min_value=1, max_value=60, value=7)
    start_date    = st.date_input("🗓 Start Date", value=date.today()+timedelta(days=30), min_value=date.today())
    extra_prefs   = st.multiselect("🎯 Preferences",
        ["Love food","Love nature","Hate crowds","Budget traveler","Luxury",
         "Adventure","Culture & history","Beaches","Vegetarian","Family-friendly",
         "Solo traveler","Photography","Nightlife","Shopping"],
        default=["Love food","Hate crowds"])

    st.markdown("---")
    st.markdown("**📊 Agent Flow**")
    st.markdown("""<div style='background:#0F172A;border-radius:8px;padding:12px 14px;font-size:12px;line-height:2;'>
<span style='color:#94A3B8'>START</span><br>
<span style='color:#60A5FA'>↓ parse_intent</span><br>
<span style='color:#94A3B8'>↓ parallel fan-out</span><br>
<span style='color:#34D399'>✦ flight_agent</span><br>
<span style='color:#34D399'>✦ hotel_agent</span><br>
<span style='color:#34D399'>✦ activity_agent</span><br>
<span style='color:#34D399'>✦ logistics_agent</span><br>
<span style='color:#94A3B8'>↓ merge</span><br>
<span style='color:#F472B6'>↓ budget_tracker</span><br>
<span style='color:#FB923C'>↓ conflict_checker</span><br>
<span style='color:#A78BFA'>↓ itinerary_builder</span><br>
<span style='color:#94A3B8'>END</span>
</div>""", unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────
st.markdown("""<div style='background:linear-gradient(135deg,#1E40AF,#3B82F6);
border-radius:16px;padding:28px 32px;margin-bottom:24px;'>
<h1 style='color:white!important;margin:0;font-size:28px;font-weight:800;'>✈️ Autonomous Travel Planning Agent</h1>
<p style='color:#BFDBFE!important;margin:6px 0 0;font-size:15px;'>
Describe your trip → AI researches, plans, detects conflicts, and generates your full itinerary</p>
</div>""", unsafe_allow_html=True)

# ── Input ──────────────────────────────────────────────────────────────────
examples = ["Choose an example...",
    "10-day Japan trip in April, 2 people, $4000. Love food and nature, hate crowds.",
    "5-day Paris solo trip, $2500. Vegetarian, love museums and walking.",
    "7-night Bali family trip, 4 people, 2 kids. $6000. Beaches and culture.",
    "2-week Europe backpacking, 1 person, $3000. Budget traveler, love history."]
selected   = st.selectbox("💡 Quick examples", examples, index=0)
user_input = st.text_area("📝 Describe your trip in plain English",
    value="" if selected==examples[0] else selected,
    placeholder="e.g. Plan a 10-day trip to Japan for 2 people, $4000. Love food, hate crowds.",
    height=90)

c1,c2 = st.columns([2,8])
with c1: go = st.button("🚀 Plan My Trip", type="primary", use_container_width=True)
with c2: st.markdown(f"<p style='color:#64748B;font-size:13px;margin-top:10px;'>"
    f"<b>{num_travelers}</b> traveler(s) · <b>${budget:,}</b> · <b>{duration}</b> days · from <b>{start_date}</b></p>",
    unsafe_allow_html=True)

# ── Run ────────────────────────────────────────────────────────────────────
if go:
    if not api_status.get("GROQ_API_KEY"):   st.error("❌ GROQ_API_KEY missing"); st.stop()
    if not api_status.get("TAVILY_API_KEY"): st.error("❌ TAVILY_API_KEY missing"); st.stop()
    if not user_input.strip():               st.warning("Please describe your trip."); st.stop()

    prefs_str = ", ".join(extra_prefs) if extra_prefs else "general travel"
    enriched  = (f"{user_input.strip()} "
                 f"[{num_travelers} traveler(s), ${budget} budget, {duration} days, "
                 f"starting {start_date}, preferences: {prefs_str}]")

    st.session_state.result = st.session_state.pdf_path = None
    st.markdown("---")
    st.markdown("<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;padding:20px 24px;'>"
                "<h3 style='color:#1E293B!important;margin:0 0 16px;font-size:16px;font-weight:700;'>🤖 Agent Running</h3>",
                unsafe_allow_html=True)
    prog = st.progress(0, text="Initializing...")
    steps_ph = st.empty()

    nodes = [
        ("parse_intent",      "🔍 Parsing travel request"),
        ("flight_agent",      "✈️  Searching flights"),
        ("hotel_agent",       "🏨 Searching hotels"),
        ("activity_agent",    "🎭 Finding activities & weather"),
        ("logistics_agent",   "🗺️  Gathering logistics"),
        ("budget_tracker",    "💰 Calculating budget"),
        ("conflict_checker",  "⚠️  Detecting conflicts"),
        ("itinerary_builder", "📅 Building itinerary"),
        ("pdf_generator",     "📄 Generating PDF"),
    ]

    def render_steps(done, current=None):
        lines = []
        for i,(nid,label) in enumerate(nodes):
            if i < done:           lines.append(f"<p class='step-done'>✅ {label}</p>")
            elif nid == current:   lines.append(f"<p class='step-running'>⏳ {label} ...</p>")
            else:                  lines.append(f"<p class='step-pending'>○ {label}</p>")
        steps_ph.markdown("".join(lines), unsafe_allow_html=True)

    render_steps(0,"parse_intent")

    from main import make_initial_state
    from graph import travel_graph
    from utils.pdf_generator import generate_pdf

    try:
        state  = make_initial_state(enriched)
        result = travel_graph.invoke(state)

        render_steps(8,"pdf_generator")
        prog.progress(90, text="📄 Generating PDF...")
        pdf_path = generate_pdf(result)
        result["itinerary_pdf_path"] = pdf_path

        prog.progress(100, text="✅ Done!")
        render_steps(9)
        st.session_state.result   = result
        st.session_state.pdf_path = pdf_path

    except Exception as e:
        st.error(f"❌ {e}")
        import traceback
        with st.expander("Full traceback"): st.code(traceback.format_exc())
        st.stop()

    st.markdown("</div>", unsafe_allow_html=True)
    time.sleep(0.3)
    st.rerun()

# ── Results ────────────────────────────────────────────────────────────────
if st.session_state.result:
    result   = st.session_state.result
    pdf_path = st.session_state.pdf_path
    bd       = result.get("budget_breakdown", {})
    remaining = bd.get("remaining", 0)

    # Success banner
    st.markdown(f"""<div style='background:#F0FDF4;border:1px solid #86EFAC;border-radius:12px;
padding:16px 20px;margin-bottom:20px;'>
<p style='margin:0;font-weight:700;color:#166534!important;font-size:15px;'>
  ✅ Trip to {result.get("destination","—")} planned!</p>
<p style='margin:4px 0 0;color:#15803D!important;font-size:13px;'>
  {result.get("duration_days","?")} days · {result.get("num_travelers",1)} traveler(s) ·
  ${bd.get("total_estimated",0):,.0f} estimated · {len(result.get("itinerary",[]))} days planned
</p></div>""", unsafe_allow_html=True)

    # Metrics
    m1,m2,m3,m4,m5 = st.columns(5)
    m1.metric("🌏 Destination",  result.get("destination","—"))
    m2.metric("📅 Duration",     f"{result.get('duration_days',0)} days")
    m3.metric("👥 Travelers",    result.get("num_travelers",1))
    m4.metric("💸 Est. Cost",    f"${bd.get('total_estimated',0):,.0f}")
    m5.metric("💰 Remaining",    f"${remaining:,.0f}",
              delta="✅ ok" if remaining>=0 else "⚠️ over",
              delta_color="normal" if remaining>=0 else "inverse")

    if pdf_path and os.path.exists(pdf_path):
        with open(pdf_path,"rb") as f: pdf_bytes=f.read()
        st.download_button("📥 Download PDF Itinerary", data=pdf_bytes,
            file_name=f"itinerary_{result.get('destination','trip').replace(' ','_')}.pdf",
            mime="application/pdf")

    st.markdown("---")
    tab1,tab2,tab3,tab4,tab5,tab6 = st.tabs(
        ["📅 Itinerary","✈️ Flights","🏨 Hotels","🎭 Activities","💰 Budget","🗺️ Logistics"])

    # ── ITINERARY ───────────────────────────────────────────────────────────
    with tab1:
        st.markdown('<span class="section-title">📅 Your Day-by-Day Plan</span>', unsafe_allow_html=True)
        conflicts = result.get("conflicts",[])
        if conflicts:
            with st.expander(f"⚠️ {len(conflicts)} conflict(s) detected & resolved"):
                for c in conflicts:
                    st.markdown(f"""<div style='background:#FFF7ED;border:1px solid #FED7AA;border-radius:10px;
padding:14px 16px;margin-bottom:10px;'>
<p style='font-weight:700;color:#92400E!important;margin:0 0 4px;'>{c.conflict_type.replace("_"," ").title()}</p>
<p style='color:#78350F!important;margin:0 0 6px;font-size:13px;'>🔴 {c.description}</p>
<p style='color:#166534!important;margin:0;font-size:13px;'>💡 Resolution: {c.resolution}</p>
</div>""", unsafe_allow_html=True)

        for day in result.get("itinerary",[]):
            with st.expander(f"Day {day.day_number}  ·  {day.date}  ·  {day.city}", expanded=(day.day_number==1)):
                if day.travel_note:
                    st.markdown(f"""<div style='background:#EFF6FF;border-left:4px solid #3B82F6;
border-radius:0 8px 8px 0;padding:10px 14px;margin-bottom:12px;'>
<p style='margin:0;color:#1E40AF!important;font-size:13px;font-weight:500;'>{day.travel_note}</p>
</div>""", unsafe_allow_html=True)
                c1,c2,c3 = st.columns(3)
                for col,tlabel,emoji,acts in [(c1,"Morning","🌅",day.morning),(c2,"Afternoon","☀️",day.afternoon),(c3,"Evening","🌙",day.evening)]:
                    with col:
                        st.markdown(f"""<div style='background:#F1F5F9;border-radius:8px 8px 0 0;
padding:8px 12px;border-bottom:2px solid #3B82F6;'>
<p style='margin:0;font-size:12px;font-weight:700;color:#1E40AF!important;text-transform:uppercase;letter-spacing:.05em;'>{emoji} {tlabel}</p>
</div>""", unsafe_allow_html=True)
                        for a in acts:
                            cost = "Free" if a.cost_usd==0 else f"${a.cost_usd:.0f}"
                            wtag = " 🌤️" if a.weather_dependent else ""
                            note = f'<p style="margin:4px 0 0;font-size:11px;color:#94A3B8!important;">{a.notes}</p>' if a.notes else ""
                            st.markdown(f"""<div style='background:#FFFFFF;border:1px solid #E2E8F0;
border-radius:0 0 8px 8px;padding:12px;margin-bottom:2px;'>
<p style='margin:0 0 4px;font-size:14px;font-weight:600;color:#0F172A!important;'>{a.name}{wtag}</p>
<p style='margin:0;font-size:12px;color:#64748B!important;'>⏱ {a.duration_hours}h &nbsp;·&nbsp; 💵 {cost}</p>{note}
</div>""", unsafe_allow_html=True)

    # ── FLIGHTS ─────────────────────────────────────────────────────────────
    with tab2:
        st.markdown('<span class="section-title">✈️ Flight Options</span>', unsafe_allow_html=True)
        st.markdown("<p style='font-size:13px;color:#64748B!important;margin-bottom:16px;'>Prices from web search — verify on Skyscanner / Google Flights before booking.</p>", unsafe_allow_html=True)
        flights = result.get("flights",[])
        if not flights:
            st.info("No flights found. Try specifying your origin city more clearly.")
        else:
            for i,f in enumerate(flights):
                badge = '<span class="badge badge-green">Best Price</span>' if i==0 else '<span class="badge badge-blue">Option</span>'
                st.markdown(f"""<div class='option-card'>
<div style='display:flex;justify-content:space-between;align-items:flex-start;'>
  <div>{badge}
    <p class='option-title' style='margin-top:8px;'>✈️ {f.airline}</p>
    <p class='option-sub'>{f.origin} → {f.destination} &nbsp;·&nbsp; 🗓 {f.departure_date} &nbsp;·&nbsp; ⏱ {f.duration_hours}h</p>
    <p class='option-note'>{f.notes}</p>
  </div>
  <div style='text-align:right;'>
    <p class='option-price'>${f.price_usd:,.0f}</p>
    <p style='font-size:12px;color:#94A3B8!important;'>per person</p>
  </div>
</div>
<a href='{f.booking_url}' target='_blank' class='link-text'>🔗 Search on Skyscanner →</a>
</div>""", unsafe_allow_html=True)

    # ── HOTELS ──────────────────────────────────────────────────────────────
    with tab3:
        st.markdown('<span class="section-title">🏨 Hotel Options</span>', unsafe_allow_html=True)
        nights = result.get("duration_days",7)
        st.markdown(f"<p style='font-size:13px;color:#64748B!important;margin-bottom:16px;'>For {nights} nights. Verify on Booking.com.</p>", unsafe_allow_html=True)
        hotels = result.get("hotels",[])
        if not hotels:
            st.info("No hotels found.")
        else:
            for i,h in enumerate(hotels):
                total = h.price_per_night_usd * nights
                badge = '<span class="badge badge-green">Best Value</span>' if i==0 else '<span class="badge badge-blue">Option</span>'
                st.markdown(f"""<div class='option-card'>
<div style='display:flex;justify-content:space-between;align-items:flex-start;'>
  <div>{badge}
    <p class='option-title' style='margin-top:8px;'>🏨 {h.name}</p>
    <p class='option-sub'>{h.city} &nbsp;·&nbsp; ⭐ {h.rating}/5</p>
    <p class='option-note'>{h.notes}</p>
  </div>
  <div style='text-align:right;'>
    <p class='option-price'>${h.price_per_night_usd:,.0f}<span style='font-size:13px;color:#94A3B8!important;font-weight:400;'>/night</span></p>
    <p style='font-size:13px;color:#475569!important;font-weight:600;'>${total:,.0f} total</p>
  </div>
</div>
<a href='{h.booking_url}' target='_blank' class='link-text'>🔗 Book on Booking.com →</a>
</div>""", unsafe_allow_html=True)

    # ── ACTIVITIES ──────────────────────────────────────────────────────────
    with tab4:
        st.markdown('<span class="section-title">🎭 Activities & Experiences</span>', unsafe_allow_html=True)
        activities = result.get("activities",[])
        if not activities:
            st.info("No activities found.")
        else:
            groups = {"morning":[],"afternoon":[],"evening":[]}
            for a in activities: groups.get(a.time_of_day,groups["morning"]).append(a)
            for label,emoji,acts in [("Morning","🌅",groups["morning"]),("Afternoon","☀️",groups["afternoon"]),("Evening","🌙",groups["evening"])]:
                if not acts: continue
                st.markdown(f"<p style='font-weight:700;font-size:15px;color:#1E293B!important;margin:16px 0 8px;'>{emoji} {label}</p>", unsafe_allow_html=True)
                cols = st.columns(min(len(acts),3))
                for i,a in enumerate(acts):
                    with cols[i%3]:
                        cost = "Free" if a.cost_usd==0 else f"${a.cost_usd:.0f}"
                        wtag = "<span style='color:#F59E0B!important;font-size:11px;'>🌤️ Weather-dependent</span>" if a.weather_dependent else ""
                        st.markdown(f"""<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:10px;
padding:14px 16px;margin-bottom:8px;border-top:3px solid #3B82F6;'>
<p style='font-size:14px;font-weight:600;color:#0F172A!important;margin:0 0 6px;'>{a.name}</p>
<p style='font-size:12px;color:#64748B!important;margin:0 0 4px;'>⏱ {a.duration_hours}h &nbsp;·&nbsp; 💵 {cost}</p>
{wtag}</div>""", unsafe_allow_html=True)

    # ── BUDGET ──────────────────────────────────────────────────────────────
    with tab5:
        st.markdown('<span class="section-title">💰 Budget Breakdown</span>', unsafe_allow_html=True)
        total_budget = bd.get("total_budget",0)
        total_est    = bd.get("total_estimated",0)
        if remaining>=0:
            st.markdown(f"""<div style='background:#F0FDF4;border:1px solid #86EFAC;border-radius:10px;padding:14px 18px;margin-bottom:16px;'>
<p style='font-weight:700;color:#166534!important;margin:0;font-size:15px;'>✅ Within budget — <b>${remaining:,.0f}</b> remaining of <b>${total_budget:,.0f}</b></p>
</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div style='background:#FEF2F2;border:1px solid #FECACA;border-radius:10px;padding:14px 18px;margin-bottom:16px;'>
<p style='font-weight:700;color:#991B1B!important;margin:0;font-size:15px;'>⚠️ Over budget by <b>${abs(remaining):,.0f}</b> — consider cheaper options</p>
</div>""", unsafe_allow_html=True)

        categories = [
            ("✈️ Flights",    bd.get("flights",0),          "#3B82F6"),
            ("🏨 Hotels",     bd.get("hotels",0),           "#8B5CF6"),
            ("🎭 Activities", bd.get("activities",0),       "#F59E0B"),
            ("🍜 Food",       bd.get("food",0),             "#10B981"),
            ("🚇 Transport",  bd.get("local_transport",0),  "#06B6D4"),
            ("🎒 Misc",       bd.get("misc",0),             "#94A3B8"),
        ]
        cl,cr = st.columns(2)
        with cl:
            st.markdown("<p style='font-weight:700;color:#1E293B!important;margin-bottom:12px;'>Cost Breakdown</p>", unsafe_allow_html=True)
            for cat,amt,color in categories:
                pct = (amt/total_est*100) if total_est>0 else 0
                st.markdown(f"""<div style='display:flex;justify-content:space-between;align-items:center;
background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;padding:10px 14px;margin-bottom:6px;border-left:4px solid {color};'>
<span style='font-size:14px;color:#374151!important;font-weight:500;'>{cat}</span>
<span><b style='font-size:14px;color:#0F172A!important;'>${amt:,.0f}</b>
<span style='font-size:12px;color:#94A3B8!important;margin-left:6px;'>({pct:.0f}%)</span></span>
</div>""", unsafe_allow_html=True)
            st.markdown(f"""<div style='display:flex;justify-content:space-between;align-items:center;
background:#1E40AF;border-radius:8px;padding:12px 14px;margin-top:8px;'>
<span style='color:white!important;font-weight:700;font-size:14px;'>TOTAL ESTIMATED</span>
<span style='color:white!important;font-weight:800;font-size:16px;'>${total_est:,.0f}</span>
</div>""", unsafe_allow_html=True)
        with cr:
            st.markdown("<p style='font-weight:700;color:#1E293B!important;margin-bottom:12px;'>% of Budget</p>", unsafe_allow_html=True)
            for cat,amt,color in categories:
                pct = min((amt/total_budget) if total_budget>0 else 0, 1.0)
                st.markdown(f"<p style='font-size:13px;color:#374151!important;margin:8px 0 4px;font-weight:500;'>{cat}</p>", unsafe_allow_html=True)
                st.progress(pct)

    # ── LOGISTICS ───────────────────────────────────────────────────────────
    with tab6:
        st.markdown('<span class="section-title">🗺️ Logistics & Practical Info</span>', unsafe_allow_html=True)
        logistics = result.get("logistics_brief","")
        if not logistics:
            st.info("Logistics info unavailable.")
        else:
            current = []
            for line in logistics.split("\n"):
                line = line.strip()
                if not line: continue
                if any(e in line for e in ["💱","🛂","🚇","📋"]):
                    if current:
                        st.markdown("<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:10px;"
                            "padding:16px 18px;margin-bottom:12px;'>"+"".join(current)+"</div>", unsafe_allow_html=True)
                        current=[]
                    current.append(f"<p style='font-weight:700;font-size:15px;color:#1E293B!important;margin:0 0 10px;'>{line}</p>")
                elif line.startswith("•"):
                    current.append(f"<p style='font-size:13px;color:#374151!important;margin:0 0 6px;padding-left:4px;'>{line}</p>")
                else:
                    current.append(f"<p style='font-size:13px;color:#374151!important;margin:0 0 6px;'>{line}</p>")
            if current:
                st.markdown("<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:10px;"
                    "padding:16px 18px;margin-bottom:12px;'>"+"".join(current)+"</div>", unsafe_allow_html=True)

        if result.get("error_log"):
            with st.expander("🔧 Debug Log"):
                for e in result["error_log"]: st.code(e)

    prefs = result.get("preferences",[])
    if prefs:
        st.markdown("---")
        st.markdown("<p style='font-size:13px;color:#64748B!important;font-weight:600;'>Preferences used:</p>", unsafe_allow_html=True)
        st.markdown(" ".join([f"<span class='badge badge-blue'>{p}</span>" for p in prefs]), unsafe_allow_html=True)

# ── Empty state ────────────────────────────────────────────────────────────
if not st.session_state.result:
    st.markdown("---")
    st.markdown("<p style='font-size:16px;font-weight:700;color:#1E293B!important;margin-bottom:16px;'>🚀 How it works</p>", unsafe_allow_html=True)
    cols = st.columns(4)
    steps = [
        ("1️⃣","Describe","Type your trip in plain English — destination, budget, dates, preferences"),
        ("2️⃣","Research","Agent searches flights, hotels, and activities in parallel via real APIs"),
        ("3️⃣","Reason",  "Groq LLM detects conflicts between your preferences and real-world data"),
        ("4️⃣","Deliver", "Get a complete day-by-day itinerary + downloadable PDF"),
    ]
    for col,(num,title,desc) in zip(cols,steps):
        with col:
            st.markdown(f"""<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;
padding:20px 16px;text-align:center;'>
<p style='font-size:28px;margin:0 0 8px;'>{num}</p>
<p style='font-weight:700;color:#1E293B!important;margin:0 0 6px;font-size:15px;'>{title}</p>
<p style='font-size:12px;color:#64748B!important;margin:0;line-height:1.5;'>{desc}</p>
</div>""", unsafe_allow_html=True)