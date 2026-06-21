# app.py - PropAI Real Estate Message Generator (ALL IN ONE FILE)
import os
import datetime
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

# ── GROQ SETUP ───────────────────────────────────────────────
MODEL = "llama-3.3-70b-versatile"

def call_groq(prompt, max_tokens=1024):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")
    client = Groq(api_key=api_key)
    system = (
        "You are an expert real estate sales communication specialist. "
        "You craft highly personalized, persuasive messages for Indian real estate agents. "
        "Be specific, professional, action-oriented, and write in English only."
    )
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        max_tokens=max_tokens,
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()

def gen_whatsapp(name, budget, prop, loc, note, tone):
    return call_groq(
        "Write a WhatsApp follow-up message for a real estate client.\n"
        "Client: " + name + " | Budget: " + budget + " | Property: " + prop +
        " | Location: " + loc + " | Last interaction: " + note + " | Tone: " + tone + "\n"
        "Requirements: warm greeting, reference last interaction, mention 1-2 matching properties, "
        "soft call-to-action, under 200 words, simple line breaks.\n"
        "Write ONLY the WhatsApp message.",
        max_tokens=512
    )

def gen_sms(name, budget, prop, loc, note, tone):
    return call_groq(
        "Write a property pitch SMS (max 160 chars) for a real estate client.\n"
        "Client: " + name + " | Budget: " + budget + " | Property: " + prop +
        " | Location: " + loc + " | Tone: " + tone + "\n"
        "Write ONLY the SMS text.",
        max_tokens=100
    )

def gen_linkedin(name, budget, prop, loc, note, tone):
    return call_groq(
        "Write a LinkedIn outreach message for a real estate prospect.\n"
        "Client: " + name + " | Budget: " + budget + " | Property: " + prop +
        " | Location: " + loc + " | Tone: " + tone + "\n"
        "Requirements: professional, position as trusted advisor, mention " + loc + " market expertise, "
        "under 300 characters, soft CTA.\n"
        "Write ONLY the LinkedIn message.",
        max_tokens=200
    )

def gen_email(name, budget, prop, loc, note, tone):
    return call_groq(
        "Write an email follow-up for a real estate client.\n"
        "Client: " + name + " | Budget: " + budget + " | Property: " + prop +
        " | Location: " + loc + " | Last interaction: " + note + " | Tone: " + tone + "\n"
        "Format: SUBJECT: [subject] then EMAIL BODY: [body]\n"
        "Include: greeting, reference last interaction, 2-3 property options, market insight, CTA, sign-off.\n"
        "Under 400 words. Write ONLY the subject and email body.",
        max_tokens=800
    )

def gen_cold_call(name, budget, prop, loc, note, tone):
    return call_groq(
        "Write a cold call script for a real estate agent.\n"
        "Client: " + name + " | Budget: " + budget + " | Property: " + prop +
        " | Location: " + loc + " | Last interaction: " + note + " | Tone: " + tone + "\n"
        "Sections: OPENING | QUALIFYING QUESTIONS | VALUE PROPOSITION | PROPERTY PITCH | CLOSE | OBJECTION HANDLERS\n"
        "Make it conversational with actual dialogue. Write ONLY the script.",
        max_tokens=1200
    )

GEN_FUNCS = {
    "whatsapp":  gen_whatsapp,
    "sms":       gen_sms,
    "linkedin":  gen_linkedin,
    "email":     gen_email,
    "cold_call": gen_cold_call,
}

STAGES = [
    "New Lead", "Contacted", "Follow-up", "Site Visit Scheduled",
    "Negotiation", "Closed Won", "Closed Lost"
]
STAGE_COLORS = {
    "New Lead":              "#60a5fa",
    "Contacted":             "#a78bfa",
    "Follow-up":             "#fbbf24",
    "Site Visit Scheduled":  "#34d399",
    "Negotiation":           "#fb923c",
    "Closed Won":            "#22c55e",
    "Closed Lost":           "#ef4444",
}

# ── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="PropAI - Real Estate Message Generator",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── SESSION STATE INIT ─────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []          # list of client records
if "active_idx" not in st.session_state:
    st.session_state.active_idx = None      # index into history currently shown

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #0d1117 50%, #0a0f1a 100%);
    color: #e2e8f0;
}
section[data-testid="stSidebar"] {
    background: rgba(10,10,15,0.97);
    border-right: 1px solid rgba(99,102,241,0.15);
}
.hero {
    text-align: center;
    padding: 2.5rem 1rem 2rem;
    background: linear-gradient(135deg, rgba(99,102,241,0.12), rgba(16,185,129,0.06));
    border-radius: 24px;
    border: 1px solid rgba(99,102,241,0.2);
    margin-bottom: 2rem;
}
.badge {
    display: inline-block;
    background: rgba(99,102,241,0.2);
    border: 1px solid rgba(99,102,241,0.35);
    border-radius: 100px;
    padding: 0.3rem 1rem;
    font-size: 0.72rem;
    color: #a5b4fc;
    font-weight: 600;
    letter-spacing: 0.1em;
    margin-bottom: 0.8rem;
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #818cf8, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.hero p { font-size: 0.95rem; color: #64748b; margin-top: 0.5rem; }
.sec-label {
    font-size: 0.68rem; font-weight: 700;
    letter-spacing: 0.15em; color: #6366f1;
    text-transform: uppercase; margin-bottom: 0.3rem;
}
.sec-title { font-size: 1.25rem; font-weight: 700; color: #f1f5f9; margin-bottom: 1.1rem; }
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: rgba(15,23,42,0.85) !important;
    border: 1px solid rgba(99,102,241,0.25) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: rgba(99,102,241,0.6) !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.1) !important;
}
label[data-testid="stWidgetLabel"] p {
    color: #94a3b8 !important; font-size: 0.85rem !important; font-weight: 500 !important;
}
div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
    color: white !important; border: none !important;
    border-radius: 14px !important; padding: 0.85rem 2rem !important;
    font-size: 1rem !important; font-weight: 700 !important;
    width: 100% !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.35) !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stButton"] > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(99,102,241,0.5) !important;
}
.card {
    background: rgba(15,23,42,0.9);
    border: 1px solid rgba(99,102,241,0.18);
    border-radius: 18px; padding: 1.5rem; margin-bottom: 1rem;
}
.card-head {
    display: flex; align-items: center; gap: 0.6rem;
    margin-bottom: 0.85rem; padding-bottom: 0.7rem;
    border-bottom: 1px solid rgba(99,102,241,0.12);
}
.card-title { font-size: 0.95rem; font-weight: 700; color: #c7d2fe; }
.card-body {
    color: #cbd5e1; font-size: 0.9rem;
    line-height: 1.75; white-space: pre-wrap; word-break: break-word;
}
.stTabs [data-baseweb="tab-list"] {
    background: rgba(15,23,42,0.7) !important;
    border-radius: 12px !important; padding: 0.25rem !important;
    border: 1px solid rgba(99,102,241,0.15) !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important; color: #475569 !important;
    font-weight: 600 !important; font-size: 0.82rem !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
    color: white !important;
}
.chips { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-bottom: 1.25rem; }
.chip {
    background: rgba(99,102,241,0.1);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 100px; padding: 0.3rem 0.85rem;
    font-size: 0.78rem; color: #a5b4fc; font-weight: 500;
}
.empty {
    display: flex; flex-direction: column; align-items: center;
    justify-content: center; min-height: 380px;
    background: rgba(15,23,42,0.5);
    border: 2px dashed rgba(99,102,241,0.18);
    border-radius: 20px; padding: 2rem; text-align: center;
}
.empty-icon { font-size: 3.5rem; margin-bottom: 0.75rem; }
.empty-label { font-size: 1rem; font-weight: 600; color: #334155; }
.empty-sub { font-size: 0.83rem; color: #1e293b; max-width: 260px; line-height: 1.6; margin-top: 0.4rem; }
.footer {
    text-align: center; margin-top: 2.5rem;
    padding-top: 1.5rem;
    border-top: 1px solid rgba(99,102,241,0.08);
    color: #1e293b; font-size: 0.78rem;
}
.footer b { color: #6366f1; }

/* KPI dashboard */
.kpi-row { display: flex; gap: 1rem; margin-bottom: 2rem; flex-wrap: wrap; }
.kpi-card {
    flex: 1; min-width: 160px;
    background: rgba(15,23,42,0.9);
    border: 1px solid rgba(99,102,241,0.18);
    border-radius: 16px; padding: 1.1rem 1.3rem;
}
.kpi-label { font-size: 0.7rem; font-weight: 700; letter-spacing: 0.08em; color: #6366f1; text-transform: uppercase; }
.kpi-value { font-size: 1.8rem; font-weight: 800; color: #f1f5f9; margin-top: 0.3rem; }
.kpi-sub { font-size: 0.74rem; color: #64748b; margin-top: 0.1rem; }

/* stage badge */
.stage-badge {
    display: inline-block; border-radius: 100px; padding: 0.18rem 0.7rem;
    font-size: 0.7rem; font-weight: 700; color: #0a0a0f;
}

/* sidebar history items */
.hist-item {
    background: rgba(99,102,241,0.06);
    border: 1px solid rgba(99,102,241,0.15);
    border-radius: 12px; padding: 0.6rem 0.8rem; margin-bottom: 0.55rem;
}
.hist-name { font-size: 0.85rem; font-weight: 700; color: #e2e8f0; }
.hist-meta { font-size: 0.72rem; color: #64748b; margin-top: 0.15rem; }
</style>
""", unsafe_allow_html=True)

# ── HELPER FUNCTIONS ────────────────────────────────────────────
def stage_badge_html(stage):
    color = STAGE_COLORS.get(stage, "#94a3b8")
    return '<span class="stage-badge" style="background:' + color + ';">' + stage + '</span>'

def generate_all(name, budget, prop, loc, note, tone):
    return {key: fn(name, budget, prop, loc, note, tone) for key, fn in GEN_FUNCS.items()}

def build_all_text(record):
    r = record["results"]
    return (
        "PROPAI - MESSAGES FOR: " + record["name"] + "\n" + "=" * 60 + "\n"
        + "Budget: " + record["budget"] + " | Property: " + record["prop"] + " | Location: " + record["loc"] + "\n"
        + "Stage: " + record["stage"] + " | Generated: " + record["created_at"] + "\n" + "=" * 60 + "\n\n"
        + "WHATSAPP\n" + "-" * 40 + "\n" + r["whatsapp"] + "\n\n"
        + "SMS\n" + "-" * 40 + "\n" + r["sms"] + "\n\n"
        + "LINKEDIN\n" + "-" * 40 + "\n" + r["linkedin"] + "\n\n"
        + "EMAIL\n" + "-" * 40 + "\n" + r["email"] + "\n\n"
        + "COLD CALL SCRIPT\n" + "-" * 40 + "\n" + r["cold_call"]
    )

# ── SIDEBAR: HISTORY ────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sec-label">History</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title" style="font-size:1.05rem;">Past Clients</div>', unsafe_allow_html=True)

    if not st.session_state.history:
        st.caption("No clients generated yet. Your generation history will appear here.")
    else:
        for idx in reversed(range(len(st.session_state.history))):
            rec = st.session_state.history[idx]
            st.markdown(
                '<div class="hist-item">'
                '<div class="hist-name">' + rec["name"] + '</div>'
                '<div class="hist-meta">' + rec["budget"] + ' • ' + rec["loc"] + '</div>'
                '<div class="hist-meta">' + stage_badge_html(rec["stage"]) + '&nbsp;&nbsp;' + rec["created_at"] + '</div>'
                '</div>',
                unsafe_allow_html=True
            )
            bcol1, bcol2 = st.columns([1, 1])
            with bcol1:
                if st.button("View", key="view_" + str(idx), use_container_width=True):
                    st.session_state.active_idx = idx
                    st.rerun()
            with bcol2:
                if st.button("Delete", key="del_" + str(idx), use_container_width=True):
                    st.session_state.history.pop(idx)
                    if st.session_state.active_idx == idx:
                        st.session_state.active_idx = None
                    elif st.session_state.active_idx is not None and st.session_state.active_idx > idx:
                        st.session_state.active_idx -= 1
                    st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Clear All History", use_container_width=True):
            st.session_state.history = []
            st.session_state.active_idx = None
            st.rerun()

# ── HERO ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="badge">AI-POWERED &nbsp;|&nbsp; GROQ LLAMA 3.3 70B &nbsp;|&nbsp; PROPAI</div>
    <h1>PropAI</h1>
    <p>Generate personalized WhatsApp, SMS, LinkedIn, Email &amp; Cold Call scripts<br>for your real estate clients in seconds.</p>
</div>
""", unsafe_allow_html=True)

# ── KPI DASHBOARD ────────────────────────────────────────────
hist = st.session_state.history
total_clients = len(hist)
total_messages = total_clients * 5
active_leads = sum(1 for r in hist if r["stage"] not in ("Closed Won", "Closed Lost"))
closed_won = sum(1 for r in hist if r["stage"] == "Closed Won")
win_rate = (closed_won / total_clients * 100) if total_clients else 0

st.markdown(
    '<div class="kpi-row">'
    '<div class="kpi-card"><div class="kpi-label">Total Clients</div>'
    '<div class="kpi-value">' + str(total_clients) + '</div>'
    '<div class="kpi-sub">added so far</div></div>'

    '<div class="kpi-card"><div class="kpi-label">Messages Generated</div>'
    '<div class="kpi-value">' + str(total_messages) + '</div>'
    '<div class="kpi-sub">across all channels</div></div>'

    '<div class="kpi-card"><div class="kpi-label">Active Leads</div>'
    '<div class="kpi-value">' + str(active_leads) + '</div>'
    '<div class="kpi-sub">not closed yet</div></div>'

    '<div class="kpi-card"><div class="kpi-label">Closed Won</div>'
    '<div class="kpi-value">' + str(closed_won) + '</div>'
    '<div class="kpi-sub">' + ("%.0f" % win_rate) + '% win rate</div></div>'
    '</div>',
    unsafe_allow_html=True
)

# ── LAYOUT ───────────────────────────────────────────────────
col1, _, col2 = st.columns([1.1, 0.05, 1.85])

with col1:
    st.markdown('<div class="sec-label">Client Details</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title">Fill in the form</div>', unsafe_allow_html=True)
    with st.form("form"):
        name    = st.text_input("Client Name", placeholder="e.g. Rajesh Sharma")
        budget  = st.text_input("Budget", placeholder="e.g. 50L - 80L or 1.2Cr")
        prop    = st.selectbox("Property Type", [
            "Apartment / Flat", "Villa / Independent House",
            "Plot / Land", "Commercial Space", "Studio Apartment", "Penthouse"
        ])
        loc     = st.text_input("Preferred Location", placeholder="e.g. Bandra West, Mumbai")
        note    = st.text_area("Last Interaction Note",
            placeholder="e.g. Met at expo, wants 3BHK near metro, possession by Dec 2025",
            height=120)
        tone    = st.selectbox("Message Tone", [
            "Friendly & Warm", "Professional & Formal",
            "Urgent & FOMO-driven", "Consultative & Advisory"
        ])
        stage   = st.selectbox("Client Stage", STAGES, index=0)
        st.markdown("<br>", unsafe_allow_html=True)
        go = st.form_submit_button("Generate All 5 Messages")

    st.markdown("""
<div style="margin-top:1.25rem;background:rgba(16,185,129,0.05);border:1px solid rgba(16,185,129,0.15);border-radius:14px;padding:1.1rem 1.25rem;">
    <div style="color:#34d399;font-size:0.72rem;font-weight:700;letter-spacing:0.1em;margin-bottom:0.5rem;">TIPS FOR BEST RESULTS</div>
    <ul style="color:#475569;font-size:0.82rem;line-height:1.9;margin:0;padding-left:1.1rem;">
        <li>Add specific last interaction notes</li>
        <li>Mention exact location / neighbourhood</li>
        <li>Include client timeline if known</li>
        <li>Note any concerns or objections raised</li>
    </ul>
</div>
""", unsafe_allow_html=True)

# ── HANDLE FORM SUBMIT ─────────────────────────────────────────
if go:
    missing = [f for f, v in [("Client Name", name), ("Budget", budget), ("Location", loc), ("Last Interaction Note", note)] if not v.strip()]
    if missing:
        with col2:
            st.error("Please fill in: " + ", ".join(missing))
    else:
        with col2:
            with st.spinner("Generating your 5 messages with AI..."):
                try:
                    results = generate_all(name, budget, prop, loc, note, tone)
                    record = {
                        "name": name, "budget": budget, "prop": prop, "loc": loc,
                        "note": note, "tone": tone, "stage": stage,
                        "created_at": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p"),
                        "results": results,
                    }
                    st.session_state.history.append(record)
                    st.session_state.active_idx = len(st.session_state.history) - 1
                except ValueError as e:
                    st.error("API Key Error: " + str(e))
                except Exception as e:
                    st.error("Error: " + str(e))

# ── OUTPUT PANEL ────────────────────────────────────────────────
with col2:
    st.markdown('<div class="sec-label">AI Generated Output</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title">Your personalized messages</div>', unsafe_allow_html=True)

    idx = st.session_state.active_idx
    if idx is not None and 0 <= idx < len(st.session_state.history):
        record = st.session_state.history[idx]
        results = record["results"]

        st.success("Showing messages for " + record["name"])

        st.markdown(
            '<div class="chips">'
            + ''.join('<span class="chip">' + x + '</span>' for x in [record["name"], record["budget"], record["loc"], record["prop"]])
            + '<span class="chip">' + stage_badge_html(record["stage"]) + '</span>'
            + '</div>',
            unsafe_allow_html=True
        )

        # ── Client Stage Tracker ──
        scol1, scol2 = st.columns([2, 1])
        with scol1:
            new_stage = st.selectbox(
                "Update Client Stage", STAGES,
                index=STAGES.index(record["stage"]),
                key="stage_select_" + str(idx)
            )
            if new_stage != record["stage"]:
                st.session_state.history[idx]["stage"] = new_stage
                st.rerun()

        tabs = st.tabs(["WhatsApp", "SMS", "LinkedIn", "Email", "Cold Call"])
        items = [
            ("💬", "WhatsApp Follow-up",  "whatsapp"),
            ("📱", "SMS Pitch",            "sms"),
            ("💼", "LinkedIn Outreach",    "linkedin"),
            ("📧", "Email Follow-up",      "email"),
            ("📞", "Cold Call Script",     "cold_call"),
        ]
        for tab, (icon, title, key) in zip(tabs, items):
            with tab:
                st.markdown(
                    '<div class="card">'
                    '<div class="card-head">'
                    '<span style="font-size:1.3rem">' + icon + '</span>'
                    '<span class="card-title">' + title + '</span>'
                    '</div>'
                    '<div class="card-body">' + results[key] + '</div>'
                    '</div>',
                    unsafe_allow_html=True
                )
                rcol1, rcol2 = st.columns([1, 1])
                with rcol1:
                    if st.button("🔄 Regenerate " + title, key="regen_" + key + "_" + str(idx)):
                        with st.spinner("Regenerating " + title + "..."):
                            try:
                                new_text = GEN_FUNCS[key](
                                    record["name"], record["budget"], record["prop"],
                                    record["loc"], record["note"], record["tone"]
                                )
                                st.session_state.history[idx]["results"][key] = new_text
                                st.rerun()
                            except ValueError as e:
                                st.error("API Key Error: " + str(e))
                            except Exception as e:
                                st.error("Error: " + str(e))
                with rcol2:
                    with st.expander("Copy text"):
                        st.code(results[key], language=None)

        st.markdown("<br>", unsafe_allow_html=True)
        st.download_button(
            "Download All Messages (.txt)", data=build_all_text(record),
            file_name="propai_" + record["name"].replace(" ", "_").lower() + ".txt",
            mime="text/plain", use_container_width=True
        )
    else:
        st.markdown("""
<div class="empty">
    <div class="empty-icon">🤖</div>
    <div class="empty-label">Your messages will appear here</div>
    <div class="empty-sub">Fill in the client details and click <strong>Generate All 5 Messages</strong></div>
    <div style="display:flex;flex-wrap:wrap;gap:0.6rem;justify-content:center;margin-top:1rem;">
        <span style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.18);border-radius:100px;padding:0.28rem 0.8rem;font-size:0.76rem;color:#4f46e5;">WhatsApp</span>
        <span style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.18);border-radius:100px;padding:0.28rem 0.8rem;font-size:0.76rem;color:#4f46e5;">SMS</span>
        <span style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.18);border-radius:100px;padding:0.28rem 0.8rem;font-size:0.76rem;color:#4f46e5;">LinkedIn</span>
        <span style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.18);border-radius:100px;padding:0.28rem 0.8rem;font-size:0.76rem;color:#4f46e5;">Email</span>
        <span style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.18);border-radius:100px;padding:0.28rem 0.8rem;font-size:0.76rem;color:#4f46e5;">Cold Call</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── FOOTER ───────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    PropAI &nbsp;|&nbsp; Powered by <b>Groq LLaMA 3.3 70B</b> &nbsp;|&nbsp; Built for Indian Real Estate Agents
</div>
""", unsafe_allow_html=True)