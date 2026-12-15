import html
import io
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import requests
import streamlit as st

# --------------------------------------------------
# PROJECT SETUP
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.monitor_agent import run_monitoring_agent
from reports.pdf_report import generate_pdf_report
from multi_monitor.availability import check_website_availability

from multi_monitor.registry import (
    register_website,
    get_registered_websites,
    pause_website,
    resume_website,
    delete_website,
)

from multi_monitor.storage import (
    get_connection,
    save_availability_result,
    get_availability_history,
)

from multi_monitor.scheduler import (
    start_scheduler,
    scan_authorized_websites,
    scheduler,
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Website Monitor AI",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

for key, default in {
    "last_results": None,
    "last_url": "",
    "last_mode": "full",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def format_indian_time(timestamp):
    if not timestamp:
        return "Not available"

    dt = datetime.fromisoformat(timestamp)

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    indian_time = dt.astimezone(ZoneInfo("Asia/Kolkata"))
    return indian_time.strftime("%d-%m-%Y %I:%M:%S %p IST")


# --------------------------------------------------
# WEBSITE LOGO
# --------------------------------------------------

def get_website_logo(url):
    try:
        if not url:
            return None

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        domain = urlparse(url).netloc

        if not domain:
            return None

        favicon_url = (
            f"https://www.google.com/s2/favicons"
            f"?domain={domain}&sz=128"
        )

        response = requests.get(favicon_url, timeout=5)

        if response.status_code == 200 and response.content:
            return response.content

    except Exception:
        pass

    return None


# --------------------------------------------------
# PROFESSIONAL LIGHT THEME
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --page:#F5F7FC;
    --white:#FFFFFF;
    --ink:#172554;
    --muted:#64748B;
    --line:#E2E8F0;
    --accent:#2563EB;
}

html, body, [class*="css"] {
    font-family:'Inter',sans-serif!important;
}

.stApp, [data-testid="stAppViewContainer"] {
    background:var(--page);
    color:var(--ink);
}

/* Replace Streamlit's empty top strip with our own compact header. */
header[data-testid="stHeader"] {
    display:none!important;
    height:0!important;
    min-height:0!important;
}

[data-testid="stAppViewContainer"] > .main {
    padding-top:0!important;
}

[data-testid="stToolbar"], #MainMenu, footer {
    visibility:hidden!important;
}

.stAppViewBlockContainer, .block-container {
    max-width:1600px!important;
    padding:.45rem 1.45rem 1.6rem!important;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background:#fff!important;
    border-right:1px solid var(--line)!important;
    width:194px!important;
    min-width:194px!important;
    max-width:194px!important;
    flex:0 0 194px!important;
}

section[data-testid="stSidebar"] > div {
    width:194px!important;
    padding:0.8rem 0.65rem!important;
}

section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap:0.22rem!important;
}

.sidebar-brand {
    text-align:center;
    padding:0.65rem 0 1rem;
    border-bottom:1px solid #EEF1F6;
    margin-bottom:.55rem;
}

.sidebar-logo {
    font-size:40px;
    line-height:1.15;
    color:#1769FF;
}

.sidebar-title {
    font-size:15px;
    font-weight:800;
    line-height:1.15;
    color:#101828;
    margin-top:4px;
}

.sidebar-tag {
    font-size:9px;
    color:#71809A;
    margin-top:5px;
}

section[data-testid="stSidebar"] .stButton button {
    background:transparent!important;
    color:#243451!important;
    border:0!important;
    border-radius:7px!important;
    text-align:left!important;
    justify-content:flex-start!important;
    font-size:9px!important;
    font-weight:600!important;
    padding:.42rem .42rem!important;
    min-height:1.8rem!important;
    box-shadow:none!important;
    white-space:nowrap!important;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background:#F0F4FF!important;
    color:#1769FF!important;
}

section[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background:#E8F0FF!important;
    color:#1769FF!important;
}

.sidebar-status {
    background:#F6F8FC;
    border:1px solid #EDF1F7;
    border-radius:8px;
    padding:10px 9px;
    font-size:10px;
    color:#344054;
    margin-top:.8rem;
}

.sidebar-status b {
    color:#15966A;
}

.sidebar-footer {
    font-size:9px;
    color:#71809A;
    padding:.8rem 3px 0;
    line-height:1.4;
}

/* Typography */

h1,h2,h3,h4 {
    color:var(--ink)!important;
    font-family:'Inter',sans-serif!important;
    font-weight:700!important;
}

h1 {
    font-size:1.55rem!important;
    margin:.1rem 0 .05rem!important;
}

h2 {font-size:1.25rem!important;}
h3 {font-size:1rem!important;}

p,label {color:var(--muted);}

[data-testid="stCaptionContainer"] {
    font-size:11px!important;
}

div[data-testid="stMetric"] {
    background:#fff;
    border:1px solid var(--line);
    border-radius:11px;
    padding:17px 18px;
    min-height:108px;
    box-shadow:0 2px 8px rgba(25,50,90,.035);
}

div[data-testid="stMetricLabel"] {
    color:#52627B!important;
    font-size:14px!important;
    font-weight:600!important;
}

div[data-testid="stMetricValue"] {
    color:#172554!important;
    font-size:1.9rem!important;
    font-weight:800!important;
}

.metric-tile {
    display:flex;
    align-items:center;
    gap:12px;
    background:#fff;
    border:1px solid var(--line);
    border-radius:11px;
    padding:16px 17px;
    min-height:104px;
    box-shadow:0 2px 8px rgba(25,50,90,.035);
}

.metric-icon {
    width:48px;
    height:48px;
    flex:0 0 48px;
    border-radius:50%;
    display:flex;
    align-items:center;
    justify-content:center;
    font-size:21px;
    background:#EAF1FF;
}

.metric-label {
    font-size:13px;
    font-weight:600;
    color:#61718A;
}

.metric-value {
    font-size:27px;
    font-weight:800;
    color:#172554;
    margin-top:3px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background:#fff;
    border:1px solid var(--line);
    border-radius:9px;
}

.capability {
    background:#fff;
    border:1px solid var(--line);
    border-radius:8px;
    padding:9px 6px;
    min-height:60px;
    text-align:center;
}

.capability-title {
    color:#243451;
    font-size:11px;
    font-weight:700;
}

.capability-desc {
    color:#71809A;
    font-size:10px;
    margin-top:5px;
    line-height:1.4;
}

.panel-heading {
    color:#243451;
    font-size:16px;
    font-weight:800;
    border-bottom:1px solid #EDF1F6;
    padding-bottom:10px;
    margin-bottom:12px;
}

.site-url {
    color:#1769FF;
    font-size:18px;
    font-weight:800;
    overflow-wrap:anywhere;
}

.muted {
    color:#71809A;
    font-size:13px;
}

.issue-line {
    display:flex;
    justify-content:space-between;
    gap:12px;
    font-size:13px;
    color:#344054;
    margin:8px 0;
}

.dot {
    display:inline-block;
    width:8px;
    height:8px;
    border-radius:50%;
    margin-right:7px;
}

.mini-stat {
    border-right:1px solid #EDF1F6;
    padding:7px 8px;
    min-height:52px;
}

.mini-label {
    font-size:12px;
    color:#71809A;
}

.mini-value {
    font-size:17px;
    color:#243451;
    font-weight:800;
    margin-top:5px;
}

.section-title {
    font-size:15px;
    color:#243451;
    font-weight:800;
    margin:5px 0 9px;
}

.site-title {
    font-size:15px;
    color:#344154;
    font-weight:600;
    overflow-wrap:anywhere;
}

div[data-baseweb="input"] input,
div[data-baseweb="select"]>div {
    background:#fff;
    border-radius:7px;
    border:1px solid #DCE3EE;
}

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background:#1769FF;
    color:#fff;
    border:1px solid #1769FF;
    border-radius:7px;
    font-weight:600;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background:#1056D5;
    color:#fff;
    border-color:#1056D5;
}

/* Black scan button */

.stFormSubmitButton button {
    background:#000000!important;
    color:#FFFFFF!important;
    border:1px solid #000000!important;
    border-radius:7px!important;
}

.stFormSubmitButton button:hover {
    background:#222222!important;
    color:#FFFFFF!important;
    border-color:#222222!important;
}

div[data-testid="stAlert"] {
    background:#fff;
    border:1px solid var(--line);
    border-radius:8px;
}

hr {border-color:var(--line);}

/* Compact branded header in the former empty top strip */

.dashboard-top-header {
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:16px;
    background:#FFFFFF;
    border:1px solid #E2E8F0;
    border-radius:10px;
    padding:11px 16px;
    margin:0 0 12px 0;
    box-shadow:0 1px 3px rgba(15,23,42,.025);
}

.dashboard-top-title {
    color:#172554;
    font-size:14px;
    font-weight:800;
    line-height:1.35;
}

.dashboard-top-subtitle {
    color:#64748B;
    font-size:10px;
    margin-top:3px;
}

.dashboard-top-status {
    display:inline-flex;
    align-items:center;
    gap:7px;
    white-space:nowrap;
    background:#ECFDF5;
    border:1px solid #D1FAE5;
    color:#15803D;
    border-radius:20px;
    padding:6px 10px;
    font-size:10px;
    font-weight:700;
}

.dashboard-top-status-dot {
    width:7px;
    height:7px;
    border-radius:50%;
    background:#16A34A;
}

/* Horizontal navigation */

.top-navigation-wrap {
    background:#F0F5FF;
    border:1px solid #E2EAF8;
    border-radius:10px;
    padding:5px 10px;
    margin:0 0 14px 0;
}

div[data-testid="stRadio"] > label {
    display:none!important;
}

div[data-testid="stRadio"] > div {
    display:flex!important;
    flex-direction:row!important;
    flex-wrap:wrap!important;
    align-items:center!important;
    justify-content:space-between!important;
    gap:4px!important;
}

div[data-testid="stRadio"] label {
    white-space:nowrap!important;
    padding:9px 12px!important;
    margin:0!important;
    border-radius:8px!important;
    color:#596579!important;
    font-size:12px!important;
    font-weight:600!important;
}

div[data-testid="stRadio"] label:hover {
    background:#F1F4F8!important;
    color:#315F91!important;
}

div[data-testid="stRadio"] input {
    opacity:0!important;
    position:absolute!important;
    width:1px!important;
    height:1px!important;
}

div[data-testid="stRadio"] label:has(input:checked) {
    background:#DBEAFE!important;
    color:#2563EB!important;
}

@media(max-width:900px) {
    section[data-testid="stSidebar"] {
        width:180px!important;
        min-width:180px!important;
        max-width:180px!important;
        flex-basis:180px!important;
    }

    section[data-testid="stSidebar"] > div {
        width:180px!important;
    }

    .stAppViewBlockContainer,.block-container {
        padding:.35rem .65rem .8rem!important;
    }

    section[data-testid="stSidebar"] .stButton button {
        font-size:11px!important;
    }
}


/* ==========================================
   AMETHYST THEME
   ========================================== */

/* Main background and theme colours */
:root {
    --page: #F3E8FF;
    --white: #FFFFFF;
    --ink: #31204F;
    --muted: #74658C;
    --line: #E5D9F2;
    --accent: #7C3AED;
}

/* Main dashboard background */
.stApp,
[data-testid="stAppViewContainer"] {
    background: #F3E8FF !important;
    color: #31204F !important;
}

/* Main content area */
[data-testid="stAppViewContainer"] > .main {
    background: #F3E8FF !important;
}

/* Sidebar remains white */
section[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #E5D9F2 !important;
}

/* Header remains white */
.dashboard-top-header {
    background: #FFFFFF !important;
    border: 1px solid #E5D9F2 !important;
}

/* Navigation background */
.top-navigation-wrap {
    background: #E9D5FF !important;
    border: 1px solid #DCC5F5 !important;
}

/* Selected navigation item */
div[data-testid="stRadio"] label:has(input:checked) {
    background: #7C3AED !important;
    color: #FFFFFF !important;
}

/* Navigation hover */
div[data-testid="stRadio"] label:hover {
    background: #F3E8FF !important;
    color: #6D28D9 !important;
}

/* Selected sidebar item */
section[data-testid="stSidebar"]
.stButton button[kind="primary"] {
    background: #E9D5FF !important;
    color: #6D28D9 !important;
}

/* Sidebar hover */
section[data-testid="stSidebar"]
.stButton button:hover {
    background: #F3E8FF !important;
    color: #6D28D9 !important;
}

/* Dashboard cards remain white */
div[data-testid="stMetric"],
.metric-tile,
.capability,
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border-color: #E5D9F2 !important;
}

/* Main headings */
h1, h2, h3, h4 {
    color: #31204F !important;
}

/* Metric values */
div[data-testid="stMetricValue"],
.metric-value {
    color: #31204F !important;
}

/* Links and website URL */
.site-url {
    color: #7C3AED !important;
}

/* General buttons */
.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background: #7C3AED !important;
    border-color: #7C3AED !important;
    color: #FFFFFF !important;
}

/* Button hover */
.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #6D28D9 !important;
    border-color: #6D28D9 !important;
    color: #FFFFFF !important;
}

/* Keep the Start Website Scan button black */
.stFormSubmitButton button {
    background: #000000 !important;
    border-color: #000000 !important;
}

/* AI information panel */
.ai-area,
.capability {
    border-color: #E5D9F2 !important;
}

/* Input fields */
div[data-baseweb="input"] input,
div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-color: #DCC5F5 !important;
}

/* ==========================================
   FIX BUTTON TEXT VISIBILITY
   ========================================== */

/* All buttons: readable text */
.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    color: #FFFFFF !important;
    opacity: 1 !important;
}

/* Primary and selected buttons */
.stButton button[kind="primary"],
.stFormSubmitButton button {
    background: #7C3AED !important;
    color: #FFFFFF !important;
    border-color: #7C3AED !important;
}

/* Hover state */
.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #6D28D9 !important;
    color: #FFFFFF !important;
}

/* Start Website Scan button */
.stFormSubmitButton button {
    background: #000000 !important;
    color: #FFFFFF !important;
    border-color: #000000 !important;
}

.stFormSubmitButton button:hover {
    background: #31204F !important;
    color: #FFFFFF !important;
}

/* ==========================================
   STRONG BUTTON VISIBILITY FIX
   ========================================== */

/* All Streamlit buttons */
div.stButton > button,
div.stFormSubmitButton > button,
div.stDownloadButton > button {
    background-color: #7C3AED !important;
    color: #FFFFFF !important;
    border: 1px solid #7C3AED !important;
}

/* Force inner text and labels to white */
div.stButton > button *,
div.stFormSubmitButton > button *,
div.stDownloadButton > button * {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

/* Hover */
div.stButton > button:hover,
div.stFormSubmitButton > button:hover,
div.stDownloadButton > button:hover {
    background-color: #6D28D9 !important;
    color: #FFFFFF !important;
}

/* Start Website Scan */
div.stFormSubmitButton > button {
    background-color: #000000 !important;
    border-color: #000000 !important;
}

div.stFormSubmitButton > button:hover {
    background-color: #31204F !important;
}

/* ==========================================
   RESTORE SIDEBAR VISIBILITY
   ========================================== */

/* Sidebar background and visibility */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E5D9F2 !important;
    visibility: visible !important;
    display: block !important;
    opacity: 1 !important;
}

/* Sidebar content */
section[data-testid="stSidebar"] > div {
    background-color: #FFFFFF !important;
    visibility: visible !important;
}

/* Sidebar navigation buttons */
section[data-testid="stSidebar"] div.stButton > button {
    background-color: #FFFFFF !important;
    color: #31204F !important;
    border: 1px solid transparent !important;
    text-align: left !important;
}

/* Sidebar button text */
section[data-testid="stSidebar"] div.stButton > button * {
    color: #31204F !important;
}

/* Sidebar selected button */
section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    background-color: #E9D5FF !important;
    color: #6D28D9 !important;
    border-color: #DCC5F5 !important;
}

/* Sidebar hover */
section[data-testid="stSidebar"] div.stButton > button:hover {
    background-color: #F3E8FF !important;
    color: #6D28D9 !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

pages = [
    "Overview",
    "Website Scanner",
    "Monitoring Results",
    "AI Recommendations",
    "Scan History",
    "Reports",
    "Multi-Website Monitoring",
]

if "main_navigation" not in st.session_state:
    st.session_state.main_navigation = "Overview"

def set_page(name):
    st.session_state.main_navigation = name
    st.session_state.pending_top_navigation = name
    st.rerun()
    


with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">🛡️</div>
        <div class="sidebar-title">Website<br>Monitoring</div>
        <div class="sidebar-tag">Scan · Analyze · Secure</div>
    </div>
    """, unsafe_allow_html=True)

    sidebar_icons = {
        "Overview": "⌂",
        "Website Scanner": "⌕",
        "Monitoring Results": "▥",
        "AI Recommendations": "✧",
        "Scan History": "◴",
        "Reports": "▤",
        "Multi-Website Monitoring": "🌐",
    }

    for nav_page in pages:

        if st.button(
            f"{sidebar_icons[nav_page]}   {nav_page}",
            key=f"side_{nav_page.lower().replace(' ', '_')}",
            type=(
                "primary"
                if st.session_state.main_navigation == nav_page
                else "secondary"
            ),
            use_container_width=True,
        ):
            set_page(nav_page)
            st.rerun()

    st.markdown(
        "<div class='sidebar-status'>● &nbsp; System Status<br>"
        "<b>　　 Online</b></div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='sidebar-footer'>Website Monitor AI<br>"
        "© 2026 Mini Project</div>",
        unsafe_allow_html=True,
    )


st.markdown(
    """
    <div class="dashboard-top-header">
        <div>
            <div class="dashboard-top-title">
                Website Monitoring Control Centre
            </div>
            <div class="dashboard-top-subtitle">
                Intelligent Website Monitoring · RAG · Agentic AI
            </div>
        </div>
        <div class="dashboard-top-status">
            <span class="dashboard-top-status-dot"></span>
            System Online
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


if "top_navigation" not in st.session_state:
    st.session_state.top_navigation = st.session_state.main_navigation
else:
    st.session_state.top_navigation = st.session_state.main_navigation


def sync_top_navigation():
    st.session_state.main_navigation = st.session_state.top_navigation


st.markdown("<div class='top-navigation-wrap'>", unsafe_allow_html=True)

if "pending_top_navigation" in st.session_state:
    st.session_state["top_navigation"] = (
        st.session_state.pop("pending_top_navigation")
    )

elif "top_navigation" not in st.session_state:
    st.session_state["top_navigation"] = (
        st.session_state.get("main_navigation", "Overview")
    )

st.radio(
    "Top navigation",
    options=pages,
    key="top_navigation",
    horizontal=True,
    label_visibility="collapsed",
    on_change=sync_top_navigation,
)

st.markdown("</div>", unsafe_allow_html=True)

page = st.session_state.main_navigation


# --------------------------------------------------
# DISPLAY HELPERS
# --------------------------------------------------

class DisplayTextParser(HTMLParser):

    BLOCK_TAGS = {
        "div", "p", "br", "li", "ul", "ol", "section",
        "article", "h1", "h2", "h3", "h4", "h5",
        "h6", "tr"
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip_depth += 1
        elif not self.skip_depth and tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip_depth:
            self.skip_depth -= 1
        elif not self.skip_depth and tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)


def clean_display_text(value):
    text = str(value or "")

    if "<" in text and ">" in text:
        parser = DisplayTextParser()

        try:
            parser.feed(text)
            text = "".join(parser.parts)
        except Exception:
            text = re.sub(r"<[^>]*>", " ", text)

    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def safe(value):
    return html.escape(clean_display_text(value))


def get_unique_display_issues(issues):
    unique = {}

    for issue in issues:

        normalized = clean_display_text(issue).lower().strip()

        if "image" in normalized and "alt" in normalized:
            key = "image_alt"

        elif "form" in normalized and (
            "label" in normalized or "accessible" in normalized
        ):
            key = "form_label"

        else:
            key = normalized

        if key not in unique:
            unique[key] = {
                "issue": clean_display_text(issue),
                "count": 1
            }
        else:
            unique[key]["count"] += 1

    return list(unique.values())


def get_issue_count(results):
    return len(results.get("all_issues", []))


def show_page_heading(title, subtitle):
    st.caption("WEBSITE MONITORING / CONTROL CENTRE")
    st.title(title)
    st.caption(subtitle)


def show_issue_card(issue, priority="Medium", description=None):
    issue_text = clean_display_text(issue) or "Unspecified issue"
    priority_text = clean_display_text(priority).upper() or "REVIEW"

    with st.container(border=True):

        issue_col, priority_col = st.columns([5, 1])

        with issue_col:
            st.markdown(f"**{issue_text}**")

        with priority_col:
            st.markdown(f"**{priority_text}**")

        if description:
            st.caption(clean_display_text(description))


def show_scan_information(results):
    website = results.get("website", {})
    cols = st.columns(4)

    cols[0].metric("HTTP Status", website.get("status_code", "N/A"))
    cols[1].metric("Links Found", website.get("links_count", 0))
    cols[2].metric("Images Found", website.get("images_count", 0))
    cols[3].metric("Headings Found", website.get("headings_count", 0))

    st.write("**Website:**", website.get("url", "N/A"))
    st.write("**Page title:**", website.get("title", "N/A"))


# --------------------------------------------------
# NEW: AGENT PRIORITY MATCHING
# --------------------------------------------------

def normalize_issue(issue):
    text = clean_display_text(issue).lower().strip()

    if "image" in text and "alt" in text:
        return "image_alt"

    if "form" in text and (
        "label" in text or "accessible" in text
    ):
        return "form_label"

    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def get_issue_priority(results, issue, default="Review"):
    target = normalize_issue(issue)

    for item in results.get("priorities", []):

        if not isinstance(item, dict):
            continue

        detected = normalize_issue(item.get("issue", ""))

        if detected == target:
            return item.get("priority", default)

    return default


def show_priority_issues(results):
    priorities = results.get("priorities", [])

    if not priorities:
        st.success("No issues requiring attention.")
        return

    for item in priorities:

        if isinstance(item, dict):
            show_issue_card(
                item.get("issue", "Unknown"),
                item.get("priority", "Medium")
            )
        else:
            show_issue_card(item)


# --------------------------------------------------
# NEW: ENHANCED RAG RECOMMENDATIONS
# --------------------------------------------------

def show_recommendations(results):

    recommendations = results.get("recommendations", [])

    if not recommendations:
        st.success("No recommendations are required.")
        return

    for index, item in enumerate(recommendations, start=1):

        if not isinstance(item, dict):
            continue

        issue = item.get("issue", "Unknown")
        matched_issue = item.get(
            "matched_issue",
            "No matching issue"
        )
        problem = item.get(
            "problem",
            "No problem description available."
        )
        solution = item.get(
            "solution",
            "No recommendation available."
        )
        score = item.get("score", 0.0)
        source = item.get("source", "Not available")

        with st.container(border=True):

            st.caption(f"DETECTED ISSUE — {index}")
            st.markdown(f"**{clean_display_text(issue)}**")

            st.divider()

            st.caption("RAG KNOWLEDGE-BASE MATCH")
            st.write(clean_display_text(matched_issue))

            st.caption("PROBLEM DESCRIPTION")
            st.write(clean_display_text(problem))

            st.caption("RECOMMENDED SOLUTION")
            st.write(clean_display_text(solution))

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                try:
                    score_value = float(score)
                except (TypeError, ValueError):
                    score_value = 0.0

                st.metric(
                    "Similarity score",
                    f"{score_value:.4f}"
                )

            with col2:
                st.write("**Knowledge source**")
                st.write(clean_display_text(source))


# --------------------------------------------------
# NEW: AGENT INTELLIGENCE
# --------------------------------------------------

def show_agent_intelligence(results):

    st.divider()
    st.subheader("Agent Intelligence")

    st.caption(
        "Decision-making, issue analysis and prioritized actions "
        "generated by the monitoring agent."
    )

    # Agent summary

    summary = results.get("agent_summary")

    if summary:
        st.info(clean_display_text(summary))

    # Checker selection

    st.markdown("#### 1. Checker selection and decisions")

    decisions = results.get("decision_log", [])

    if decisions:

        for decision in decisions:

            with st.container(border=True):

                checker = clean_display_text(
                    decision.get("checker", "Checker")
                ).replace("_", " ").title()

                st.markdown(f"**{checker}**")

                st.write(
                    clean_display_text(decision.get("reason", ""))
                )

    else:
        st.caption("No checker decision information available.")

    # Issue analysis

    st.markdown("#### 2. Issue analysis")

    analysis = results.get("analysis", {})

    if analysis:

        st.metric(
            "Total unique issues",
            analysis.get("total_issues", 0)
        )

        priority_cols = st.columns(4)

        priority_values = [
            ("High", analysis.get("high", 0)),
            ("Medium", analysis.get("medium", 0)),
            ("Low", analysis.get("low", 0)),
            ("Unclassified", analysis.get("unclassified", 0)),
        ]

        for col, (label, value) in zip(
            priority_cols,
            priority_values
        ):
            col.metric(label, value)

        st.markdown("**Issue categories**")

        categories = analysis.get("categories", {})

        category_cols = st.columns(3)

        for index, (category, count) in enumerate(
            categories.items()
        ):

            with category_cols[index % 3]:

                st.metric(
                    category.replace("_", " ").title(),
                    count
                )

    else:
        st.caption("Issue analysis information is unavailable.")

    # Action plan

    st.markdown("#### 3. Prioritized action plan")

    action_plan = results.get("action_plan", [])

    if action_plan:

        for action in action_plan:

            with st.container(border=True):

                st.markdown(
                    f"**Step {action.get('step', '-')} — "
                    f"{clean_display_text(action.get('issue', 'Unknown issue'))}**"
                )

                st.caption(
                    f"Priority: {action.get('priority', 'Review')}"
                )

                st.write(
                    clean_display_text(
                        action.get(
                            "solution",
                            "Review this issue manually."
                        )
                    )
                )

                st.caption(
                    f"Knowledge-base match: "
                    f"{action.get('matched_issue', 'Not available')}"
                )

                try:
                    score = float(action.get("score", 0.0))
                except (TypeError, ValueError):
                    score = 0.0

                st.caption(f"Similarity score: {score:.4f}")

                st.caption(
                    f"Source: {action.get('source', 'Not available')}"
                )

    else:
        st.success("No actions are required.")


# --------------------------------------------------
# MONITORING RESULTS
# --------------------------------------------------

def show_monitoring_results(results, scan_mode):

    website = results.get("website", {})

    website_url = website.get(
        "url",
        st.session_state.last_url
    )

    logo = get_website_logo(website_url)

    logo_col, name_col = st.columns([1, 8])

    with logo_col:

        if logo:
            st.image(logo, width=50)
        else:
            st.write("🌐")

    with name_col:

        domain = urlparse(website_url).netloc

        st.subheader(
            domain if domain else website_url
        )

            # --------------------------------------------------
    # ISSUE DETECTION SUMMARY
    # --------------------------------------------------

    st.subheader("Issue Detection Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Original Issues",
            results.get("original_issue_count", 0)
        )

    with col2:
        st.metric(
            "Unique Issues",
            results.get("unique_issue_count", 0)
        )

    with col3:
        st.metric(
            "Duplicates Removed",
            results.get("duplicate_issues_removed", 0)
        )

    # Website information

    st.subheader("Website information")
    show_scan_information(results)

    # HTML change detection

    st.divider()
    st.subheader("HTML change detection")

    html_change = results.get("html_change")

    if html_change is None:

        st.info("HTML change information is unavailable.")

    elif isinstance(html_change, dict):

        if html_change.get("changed") is None:

            st.info(
                html_change.get(
                    "message",
                    "No information available."
                )
            )

        elif html_change.get("changed"):

            st.warning(
                html_change.get(
                    "message",
                    "HTML changes detected."
                )
            )

        else:

            st.success(
                html_change.get(
                    "message",
                    "No HTML changes detected."
                )
            )

    # SEO

    if scan_mode in ["full", "seo"]:

        st.divider()
        st.subheader("SEO analysis")

        issues = results.get("seo_issues", [])

        if issues:

            for item in get_unique_display_issues(issues):

                show_issue_card(
                    item["issue"],
                    get_issue_priority(results, item["issue"]),
                    (
                        f'Detected in {item["count"]} elements'
                        if item["count"] > 1 else None
                    )
                )

        else:
            st.success("No SEO issues found.")

    # Broken links

    if scan_mode in ["full", "broken_links"]:

        st.divider()
        st.subheader("Broken link analysis")

        issues = results.get("broken_links", [])

        if issues:

            for item in issues:

                if isinstance(item, dict):

                    link_type = str(
                        item.get("type", "Broken Link")
                    )

                    status = str(
                        item.get("status", "Unknown")
                    )

                    link_url = item.get("url", "Unknown")

                    if status == "429":

                        title = "Link access temporarily limited"
                        priority = "Review"

                        description = (
                            "HTTP 429: The website is limiting "
                            "automated requests. This link has not "
                            "been confirmed as broken."
                        )

                    elif link_type == "Access Restricted":

                        title = "Link access restricted"
                        priority = "Review"

                        description = (
                            f"HTTP {status}: The website denied "
                            "automated access. The link may still "
                            "work in a normal browser."
                        )

                    elif link_type == "Connection Timeout":

                        title = "Link could not be verified"
                        priority = "Review"

                        description = (
                            "The request timed out. "
                            "The link is not confirmed broken."
                        )

                    elif link_type == "Connection Error":

                        title = "Link connection failed"
                        priority = "Review"

                        description = (
                            "A connection could not be established. "
                            "Retry the check later."
                        )

                    elif link_type == "Server Error":

                        title = "Website server error"
                        priority = "High"

                        description = (
                            f"HTTP {status}: The destination "
                            "server returned an error."
                        )

                    elif (
                        link_type == "Broken Link"
                        or status in ("404", "410")
                    ):

                        title = "Broken URL"
                        priority = "High"

                        description = (
                            f"HTTP {status}: The destination page "
                            "was not found or is gone."
                        )

                    else:

                        title = "Link check needs review"
                        priority = "Review"

                        description = (
                            f"Status: {status}. The link could "
                            "not be confirmed as broken."
                        )

                    show_issue_card(
                        f"{title}: {link_url}",
                        priority,
                        description
                    )

                else:
                    show_issue_card(item, "High")

        else:
            st.success("No broken links detected.")

    # Outdated content

    if scan_mode in ["full", "outdated"]:

        st.divider()
        st.subheader("Outdated content analysis")

        issues = results.get("outdated_issues", [])

        if issues:

            for issue in issues:
                show_issue_card(issue, "Low")

        else:
            st.success(
                "No outdated content indicators detected."
            )

    # Performance

    if scan_mode in ["full", "performance"]:

        st.divider()
        st.subheader("Performance analysis")

        performance = results.get("performance", {})

        if performance:

            cols = st.columns(3)

            cols[0].metric(
                "Response time",
                f'{performance.get("response_time_ms", "N/A")} ms'
            )

            cols[1].metric(
                "Page size",
                f'{performance.get("page_size_kb", "N/A")} KB'
            )

            cols[2].metric(
                "Performance",
                performance.get("performance", "N/A")
            )

        else:
            st.error("Performance check failed.")

    # Accessibility

    if scan_mode in ["full", "accessibility"]:

        st.divider()
        st.subheader("Accessibility analysis")

        issues = results.get("accessibility_issues", [])

        if issues:

            for item in get_unique_display_issues(issues):

                show_issue_card(
                    item["issue"],
                    get_issue_priority(results, item["issue"]),
                    (
                        f'Detected in {item["count"]} elements'
                        if item["count"] > 1 else None
                    )
                )

        else:
            st.success("No accessibility issues found.")


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    show_page_heading(
        "Dashboard",
        "Monitor your website health and security."
    )

    results = st.session_state.last_results or {}

    website = results.get("website", {}) if results else {}
    performance = results.get("performance", {}) if results else {}
    priorities = results.get("priorities", []) if results else []

    high = sum(
        1 for item in priorities
        if isinstance(item, dict)
        and str(item.get("priority", "")).lower() == "high"
    )

    medium = sum(
        1 for item in priorities
        if isinstance(item, dict)
        and str(item.get("priority", "")).lower() == "medium"
    )

    low = sum(
        1 for item in priorities
        if isinstance(item, dict)
        and str(item.get("priority", "")).lower() == "low"
    )

    total = get_issue_count(results) if results else 0

    response_time = (
        performance.get("response_time_ms", "—")
        if performance else "—"
    )

    health_value = (
        max(0, 100 - (high * 15 + medium * 7 + low * 3))
        if results else "—"
    )

    metric_cols = st.columns(4, gap="small")

    metric_values = [
        ("🌐", "Website Scans", "1" if results else "—", "#EAF1FF"),
        ("🛡️", "Issues Detected", str(total) if results else "—", "#E6F7F0"),
        (
            "⏱️",
            "Avg. Response Time",
            (
                f"{response_time} ms"
                if results and response_time != "—"
                else "—"
            ),
            "#F0EBFF"
        ),
        (
            "💚",
            "Website Health",
            f"{health_value}%" if results else "—",
            "#E5F7F0"
        ),
    ]

    for col, (icon, label, value, icon_bg) in zip(
        metric_cols,
        metric_values
    ):

        with col:

            st.markdown(
                f"<div class='metric-tile'>"
                f"<div class='metric-icon' style='background:{icon_bg};'>"
                f"{icon}</div>"
                f"<div><div class='metric-label'>{safe(label)}</div>"
                f"<div class='metric-value'>{safe(value)}</div>"
                f"</div></div>",
                unsafe_allow_html=True,
            )

    st.write("")

    left, right = st.columns([1.65, 1], gap="small")

    with left:

        with st.container(border=True):

            st.markdown(
                '<div class="panel-heading">▥ &nbsp; Latest Scan Results</div>',
                unsafe_allow_html=True
            )

            if results:

                scan_url = (
                    website.get("url")
                    or st.session_state.last_url
                    or ""
                )

                scan_logo = get_website_logo(scan_url)

                logo_col, details_col = st.columns(
                    [0.9, 4.8],
                    gap="medium",
                    vertical_alignment="center"
                )

                with logo_col:

                    if scan_logo:
                        st.image(scan_logo, width=76)

                    else:

                        st.markdown(
                            "<div style='width:68px;height:68px;"
                            "border-radius:12px;background:#EEF4FF;"
                            "display:flex;align-items:center;"
                            "justify-content:center;font-size:34px;'>🌐</div>",
                            unsafe_allow_html=True,
                        )

                with details_col:

                    st.markdown(
                        f"<div class='muted' style='font-size:12px;"
                        f"font-weight:600;'>Website URL</div>"
                        f"<div class='site-url'>{safe(scan_url or 'N/A')}</div>"
                        f"<div class='muted' style='margin-top:.65rem;"
                        f"font-size:12px;font-weight:600;'>Page Title</div>"
                        f"<div class='site-title'>"
                        f"{safe(website.get('title', 'N/A'))}</div>",
                        unsafe_allow_html=True,
                    )

                st.write("")

                info_cols = st.columns(4, gap="small")

                details = [
                    ("HTTP Status", website.get("status_code", "N/A")),
                    ("Links Found", website.get("links_count", 0)),
                    ("Images Found", website.get("images_count", 0)),
                    ("Headings", website.get("headings_count", 0)),
                ]

                for col, (label, value) in zip(info_cols, details):

                    with col:

                        st.markdown(
                            f"<div class='mini-stat'>"
                            f"<div class='mini-label'>{safe(label)}</div>"
                            f"<div class='mini-value'>{safe(value)}</div>"
                            f"</div>",
                            unsafe_allow_html=True,
                        )

            else:

                st.markdown(
                    "<div style='padding:.7rem 0 .45rem;'>"
                    "<div style='font-size:17px;font-weight:800;"
                    "color:#263244;'>No website scanned yet</div>"
                    "<div class='muted' style='font-size:12px;"
                    "margin-top:.5rem;'>Your website URL, page details "
                    "and scan metrics will appear here after your "
                    "first scan.</div></div>",
                    unsafe_allow_html=True,
                )

    with right:

        with st.container(border=True):

            st.markdown(
                '<div class="panel-heading">⬡ &nbsp; Issue Priority</div>',
                unsafe_allow_html=True
            )

            if results:

                total_for_chart = max(total, 1)

                high_pct = high / total_for_chart * 100
                med_pct = (high + medium) / total_for_chart * 100

                chart_bg = (
                    f"conic-gradient(#F05B50 0 {high_pct:.1f}%, "
                    f"#FFB52E {high_pct:.1f}% {med_pct:.1f}%, "
                    f"#5597F5 {med_pct:.1f}% 100%)"
                ) if total else "conic-gradient(#D9E2EF 0 100%)"

                center_value = str(total)

            else:

                chart_bg = "conic-gradient(#D9E2EF 0 100%)"
                center_value = "—"

            st.markdown(
                f"<div style='display:flex;align-items:center;"
                f"justify-content:center;gap:18px;padding:.35rem 0 .45rem;'>"
                f"<div style='width:112px;height:112px;flex:0 0 112px;"
                f"border-radius:50%;background:{chart_bg};"
                f"display:flex;align-items:center;justify-content:center;'>"
                f"<div style='width:82px;height:82px;border-radius:50%;"
                f"background:#fff;display:flex;flex-direction:column;"
                f"align-items:center;justify-content:center;'>"
                f"<b style='font-size:21px;color:#172554;'>"
                f"{center_value}</b>"
                f"<span style='font-size:8px;color:#71809A;'>"
                f"Total issues</span></div></div>"
                f"<div style='min-width:88px;'>"
                f"<div class='issue-line'><span>"
                f"<i class='dot' style='background:#F05B50'></i>High"
                f"</span><b>{high if results else '—'}</b></div>"
                f"<div class='issue-line'><span>"
                f"<i class='dot' style='background:#FFB52E'></i>Medium"
                f"</span><b>{medium if results else '—'}</b></div>"
                f"<div class='issue-line'><span>"
                f"<i class='dot' style='background:#5597F5'></i>Low"
                f"</span><b>{low if results else '—'}</b></div>"
                f"</div></div>",
                unsafe_allow_html=True,
            )

    st.write("")

    cap_area, ai_area = st.columns([2.15, .95], gap="small")

    with cap_area:

        st.markdown(
            '<div class="section-title">⚙ &nbsp; Monitoring Capabilities</div>',
            unsafe_allow_html=True
        )

        capabilities = [
            ("⌕", "SEO", "Monitoring"),
            ("↗", "Broken Link", "Detection"),
            ("▣", "Outdated", "Content"),
            ("ϟ", "Performance", "Analysis"),
            ("♙", "Accessibility", "Check"),
            ("⬡", "RAG", "Recommendations"),
        ]

        cap_cols = st.columns(6, gap="small")

        for col, (icon, title, subtitle) in zip(
            cap_cols,
            capabilities
        ):

            with col:

                st.markdown(
                    f"<div class='capability'>"
                    f"<div style='font-size:15px;color:#1769FF;"
                    f"margin-bottom:3px;'>{icon}</div>"
                    f"<div class='capability-title'>{title}</div>"
                    f"<div class='capability-desc'>{subtitle}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

    with ai_area:

        st.markdown(
            "<div style='background:linear-gradient(110deg,#EAF1FF,#F4F7FF);"
            "border:1px solid #D8E5FF;border-radius:9px;"
            "padding:12px 12px 9px;min-height:88px;margin-top:18px;'>"
            "<div style='font-size:12px;font-weight:700;color:#173B78;'>"
            "🛡 Website Monitor AI</div>"
            "<div style='font-size:9px;color:#52678A;"
            "margin:5px 0 7px;line-height:1.35;'>"
            "Intelligent website monitoring with Agentic AI and RAG."
            "</div></div>",
            unsafe_allow_html=True,
        )

        if st.button(
            "Start Scan  →",
            key="overview_start_scan",
            use_container_width=True
        ):
            set_page("Website Scanner")
            st.rerun()


# --------------------------------------------------
# WEBSITE SCANNER PAGE
# --------------------------------------------------

elif page == "Website Scanner":

    show_page_heading(
        "Website scanner",
        "Enter a website address and select the checks to run."
    )

    st.subheader("Website monitoring scan")

    st.write(
        "Run the monitoring agent to inspect the selected website "
        "and collect findings."
    )

    with st.form("website_scan_form"):

        url = st.text_input(
            "Website URL",
            value=st.session_state.last_url,
            placeholder="https://example.com"
        )

        scan_mode = st.selectbox(
            "Monitoring mode",
            [
                "full",
                "seo",
                "broken_links",
                "outdated",
                "performance",
                "accessibility"
            ],
            index=0
        )

        submitted = st.form_submit_button(
            "Start Website Scan",
            use_container_width=True
        )

    if submitted:

        if not url.strip():

            st.warning("Please enter a website URL.")

        else:

            with st.spinner(
                "The monitoring agent is analysing the website..."
            ):

                try:

                    results = run_monitoring_agent(
                        url.strip(),
                        scan_mode=scan_mode
                    )

                    if results is None:

                        st.error(
                            "Website scan failed. "
                            "Please check the URL and try again."
                        )

                    else:

                        st.session_state.last_results = results
                        st.session_state.last_url = url.strip()
                        st.session_state.last_mode = scan_mode

                        st.success(
                            "Website monitoring completed successfully."
                        )

                        st.metric(
                            "Total issues detected",
                            get_issue_count(results)
                        )

                        st.info(
                            "Open Monitoring Results or AI Recommendations "
                            "in the navigation above."
                        )

                except Exception as error:

                    st.error(f"Website scan failed: {error}")


# --------------------------------------------------
# MONITORING RESULTS PAGE
# --------------------------------------------------

elif page == "Monitoring Results":

    show_page_heading(
        "Monitoring results",
        "Detailed findings from your latest website scan."
    )

    results = st.session_state.last_results

    if results is None:

        st.info("Please run a website scan first.")

    else:

        show_monitoring_results(
            results,
            st.session_state.last_mode
        )

        st.divider()
        st.subheader("Agent summary and issue priorities")

        st.metric(
            "Total issues detected",
            get_issue_count(results)
        )

        show_priority_issues(results)

        # NEW AGENT INTELLIGENCE SECTION
        show_agent_intelligence(results)


# --------------------------------------------------
# AI RECOMMENDATIONS PAGE
# --------------------------------------------------

elif page == "AI Recommendations":

    show_page_heading(
        "AI recommendations",
        "Solutions retrieved from the project's website-issue knowledge base."
    )

    results = st.session_state.last_results

    if results is None:

        st.info(
            "Run a website scan to generate recommendations."
        )

    else:

        show_recommendations(results)


# --------------------------------------------------
# SCAN HISTORY PAGE
# --------------------------------------------------

elif page == "Scan History":

    show_page_heading(
        "Scan history",
        "Review the latest scan retained in this Streamlit session."
    )

    results = st.session_state.last_results

    if results is None:

        st.info(
            "No scan is available yet. Run a website scan first."
        )

    else:

        website = results.get("website", {})

        st.subheader("Latest scan")

        st.write(
            "**Website:**",
            website.get("url", "N/A")
        )

        st.write(
            "**Page title:**",
            website.get("title", "N/A")
        )

        st.write(
            "**Monitoring mode:**",
            st.session_state.last_mode
        )

        st.write(
            "**HTTP status:**",
            website.get("status_code", "N/A")
        )

        st.metric(
            "Issues detected",
            get_issue_count(results)
        )

        st.caption(
            "This version retains only the latest scan in the "
            "current session; it does not store permanent history."
        )


# --------------------------------------------------
# REPORTS PAGE
# --------------------------------------------------

elif page == "Reports":

    show_page_heading(
        "Reports",
        "Generate and download a PDF report for the latest scan."
    )

    results = st.session_state.last_results

    if results is None:

        st.info(
            "Run a website scan before generating a report."
        )

    else:

        website = results.get("website", {})

        st.subheader("Latest monitoring report")

        st.write(
            "**Website:**",
            website.get("url", "N/A")
        )

        st.metric(
            "Total issues",
            get_issue_count(results)
        )

        try:

            pdf_buffer = io.BytesIO()

            generate_pdf_report(
                results,
                pdf_buffer
            )

            pdf_buffer.seek(0)

            website_url = (
                website.get("url")
                or st.session_state.last_url
                or ""
            ).strip()

            if website_url and not website_url.startswith(
                ("http://", "https://")
            ):
                website_url = "https://" + website_url

            parsed_url = urlparse(website_url)
            domain = (parsed_url.hostname or "").lower()

            if domain.startswith("www."):
                domain = domain[4:]

            domain_parts = domain.split(".") if domain else []

            if (
                len(domain_parts) >= 3
                and domain_parts[-1] in {
                    "in", "uk", "au", "nz", "sg"
                }
                and domain_parts[-2] in {
                    "co", "com", "net", "org", "gov", "edu"
                }
            ):
                website_name = domain_parts[-3]

            elif len(domain_parts) >= 2:
                website_name = domain_parts[-2]

            elif domain_parts:
                website_name = domain_parts[0]

            else:
                website_name = "Website"

            website_name = website_name.replace(
                "-", " "
            ).replace("_", " ").title()

            safe_filename = re.sub(
                r"[^A-Za-z0-9_-]+",
                "_",
                website_name
            ).strip("_")

            if not safe_filename:
                safe_filename = "Website"

            pdf_filename = (
                f"{safe_filename}_Website_Scan_Report.pdf"
            )

            st.download_button(
                label="Download PDF report",
                data=pdf_buffer.getvalue(),
                file_name=pdf_filename,
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as error:

            st.error(f"PDF generation failed: {error}")


# --------------------------------------------------
# MULTI-WEBSITE MONITORING PAGE
# --------------------------------------------------

elif page == "Multi-Website Monitoring":

    show_page_heading(
        "Multi-Website Monitoring",
        "Register and monitor up to five authorized college-team websites."
    )

    st.info(
        "Recurring scans are performed only for websites whose owners "
        "or teams have explicitly authorized automatic monitoring."
    )

    # REGISTER WEBSITE

    st.subheader("Register a website")

    with st.form("multi_website_registration"):

        team_name = st.text_input(
            "Team name",
            placeholder="Example: Team 1"
        )

        website_url = st.text_input(
            "Website URL",
            placeholder="https://example.com"
        )

        recurring_permission = st.checkbox(
            "The website owner/team explicitly authorizes recurring automatic scans.",
            value=False
        )

        submitted = st.form_submit_button(
            "Register Website",
            use_container_width=True
        )

        if submitted:

            success, message = register_website(
                team_name,
                website_url,
                recurring_permission
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.caption(
        "Maximum five registered websites. The default scan interval is "
        "24 hours. Registration alone does not authorize recurring scans."
    )

    st.divider()

    # SCHEDULER CONTROLS

    st.subheader("Automatic monitoring controls")

    if scheduler.running:
        st.success("Local automatic monitoring scheduler is running.")
    else:
        st.warning(
            "Automatic monitoring scheduler is currently stopped."
        )

    if st.button(
        "Start Automatic Monitoring",
        disabled=scheduler.running,
        use_container_width=True
    ):
        start_scheduler()
        st.success("Automatic monitoring scheduler started.")
        st.rerun()

    if st.button(
        "Check Due Authorized Websites Now",
        use_container_width=True
    ):

        with st.spinner("Checking authorized websites..."):
            scan_authorized_websites()

        st.success("Monitoring check completed.")
        st.rerun()

    st.caption(
        "The scheduler checks every five minutes and scans only websites "
        "whose individual 24-hour interval is due. It runs only while "
        "this local application process is running."
    )

    st.divider()

    # REGISTERED WEBSITE LIST AND AVAILABILITY

    st.subheader("Registered websites")

    websites = get_registered_websites()

    if "availability_results" not in st.session_state:
        st.session_state.availability_results = {}

    if not websites:

        st.info("No websites have been registered yet.")

    else:

        st.write(f"Registered websites: {len(websites)} / 5")

        for website in websites:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1.5])

                website_id = website["id"]

                with col1:

                    st.markdown(f"**{website['team_name']}**")
                    st.write(website["website_url"])

                    status = (
                        "Active"
                        if website["active"]
                        else "Paused"
                    )

                    permission = (
                        "Authorized"
                        if website["recurring_permission"]
                        else "Not authorized"
                    )

                    st.caption(
                        f"Registration: {status} | "
                        f"Recurring permission: {permission}"
                    )

                    st.caption(
                        f"Last scan: "
                        f"{format_indian_time(website['last_scan_at'])}"
                    )

                    availability = (
                        st.session_state.availability_results.get(
                            website_id
                        )
                    )

                    if availability:

                        availability_status = availability["status"]

                        if availability_status == "Online":
                            st.success("Online")

                        elif availability_status == "Offline":
                            st.error("Offline")

                        else:
                            st.warning(availability_status)

                        st.caption(
                            f"HTTP status: "
                            f"{availability['status_code'] or 'Unavailable'}"
                        )

                        st.caption(availability["message"])

                    else:

                        st.info("Availability: Not checked yet")

                with col2:

                    if st.button(
                        "Check Availability",
                        key=f"availability_{website_id}",
                        use_container_width=True
                    ):

                        with st.spinner("Checking website..."):

                            result = check_website_availability(
                                website["website_url"]
                            )

                            st.session_state.availability_results[
                                website_id
                            ] = result

                            save_availability_result(
                                website_id,
                                result
                            )

                        st.rerun()

                    if website["active"]:

                        if st.button(
                            "Pause",
                            key=f"pause_{website_id}",
                            use_container_width=True
                        ):

                            pause_website(website_id)
                            st.rerun()

                    else:

                        if st.button(
                            "Resume",
                            key=f"resume_{website_id}",
                            use_container_width=True
                        ):

                            resume_website(website_id)
                            st.rerun()

                    if st.button(
                        "Delete",
                        key=f"delete_{website_id}",
                        use_container_width=True
                    ):

                        delete_website(website_id)

                        st.session_state.availability_results.pop(
                            website_id,
                            None
                        )

                        st.success("Website registration deleted.")
                        st.rerun()

    st.divider()

    # MULTI-WEBSITE SCAN HISTORY

    st.subheader("Multi-website scan history")

    with get_connection() as connection:

        history = connection.execute(
            """
            SELECT
                websites.team_name,
                websites.website_url,
                scan_history.scan_time,
                scan_history.status,
                scan_history.issue_count,
                scan_history.summary
            FROM scan_history
            JOIN websites
                ON websites.id = scan_history.website_id
            ORDER BY scan_history.id DESC
            LIMIT 50
            """
        ).fetchall()

    if history:

        st.dataframe(
            [dict(row) for row in history],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No automatic monitoring scans have been recorded yet."
        )

    # AVAILABILITY HISTORY

    st.divider()
    st.subheader("Website Availability History")

    availability_history = get_availability_history()

    if not availability_history:

        st.info("No availability checks recorded yet.")

    else:

        history_rows = []

        for record in availability_history:

            history_rows.append({
                "Team": record["team_name"],
                "Website": record["website_url"],
                "Checked At (IST)": format_indian_time(
                    record["checked_at"]
                ),
                "Availability": record["status"],
                "HTTP Status": (
                    record["status_code"]
                    if record["status_code"] is not None
                    else "Unavailable"
                ),
                "Message": record["message"]
            })

        st.dataframe(
            history_rows,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total availability checks: {len(availability_history)}"
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Website Monitor AI | Intelligent Website Monitoring System"
)