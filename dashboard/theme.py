import streamlit as st

def inject_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    :root {
        --bg-base: #0a0e1a;
        --bg-card: #111827;
        --border-color: #1f2937;
        --text-primary: #f9fafb;
        --text-secondary: #9ca3af;
        
        --color-critical: #ef4444;
        --color-high: #f97316;
        --color-medium: #eab308;
        --color-low: #10b981;
    }
    
    html, body {
        background-color: var(--bg-base) !important;
        color: var(--text-secondary) !important;
    }
    
    .stApp {
        background-color: var(--bg-base) !important;
    }
    .stApp > *, .stApp .main {
        background-color: var(--bg-base) !important;
    }
    
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 1rem !important;
    }
    
    [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }
    
    h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--text-primary) !important;
    }
    
    p, .stMarkdown p, .stMarkdown li, .stMarkdown span {
        color: var(--text-secondary) !important;
    }
    
    /* Sidebar */
    [data-testid='stSidebar'] {
        background: var(--bg-card) !important;
        border-right: 1px solid var(--border-color) !important;
    }
    [data-testid='stSidebar'], [data-testid='stSidebar'] *,
    [data-testid='stSidebar'] p, [data-testid='stSidebar'] span,
    [data-testid='stSidebar'] label, [data-testid='stSidebar'] div {
        color: var(--text-secondary) !important;
    }
    
    /* Form inputs */
    .stSelectbox>label, .stTextInput>label, .stMultiSelect>label {
        color: var(--text-secondary) !important;
        font-size: .8rem !important;
    }
    .stSelectbox>div>div, .stTextInput>div>div>input, .stDateInput>div>div>input {
        background: var(--bg-card) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
    }
    [data-baseweb='select'] *, [data-baseweb='select'] span {
        color: var(--text-primary) !important;
        background: var(--bg-card) !important;
    }
    [data-baseweb='popover'], [data-baseweb='menu'] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
    }
    [data-baseweb='menu'] li:hover {
        background: #1f2937 !important;
    }
    
    /* Dataframes */
    [data-testid="stDataFrame"] * {
        color: var(--text-primary) !important;
    }
    [data-testid="stDataFrame"] [data-testid="StyledFullScreenButton"] {
        color: var(--text-secondary) !important;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu, header, footer {visibility: hidden;}
    
    /* KPI Cards */
    .kpi-card {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 20px;
        position: relative;
        overflow: hidden;
    }
    .kpi-accent-left {
        position: absolute;
        left: 0; top: 0; bottom: 0;
        width: 4px;
    }
    .accent-blue { background: #3b82f6; }
    .accent-green { background: #10b981; }
    .accent-red { background: #ef4444; }
    .accent-yellow { background: #eab308; }
    
    .kpi-label { font-size: 0.85rem; color: var(--text-secondary); text-transform: uppercase; font-weight: 700; letter-spacing: 0.05em; }
    .kpi-value { font-size: 2.2rem; font-weight: 800; margin-top: 5px; }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    .badge-CRITICAL { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.5); }
    .badge-HIGH { background: rgba(249, 115, 22, 0.2); color: #fb923c; border: 1px solid rgba(249, 115, 22, 0.5); }
    .badge-MEDIUM { background: rgba(234, 179, 8, 0.2); color: #facc15; border: 1px solid rgba(234, 179, 8, 0.5); }
    .badge-LOW { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.5); }
    
    /* Zscaler transaction row detail box */
    .tx-detail-box {
        background: #000;
        border: 1px solid var(--border-color);
        border-left: 3px solid #3b82f6;
        padding: 15px;
        font-family: monospace;
        font-size: 0.85rem;
        margin-top: -15px;
        margin-bottom: 20px;
    }
    
    /* Sidebar nav buttons */
    div[data-testid='stSidebar'] div.stButton button {justify-content:flex-start!important;text-align:left!important;border:none!important;background:transparent!important;box-shadow:none!important;padding:8px 16px!important;color:var(--text-secondary)!important;font-weight:500!important;font-size:.95rem!important;border-radius:8px!important;margin-bottom:4px!important}
    div[data-testid='stSidebar'] div.stButton button > div {display:flex!important;justify-content:flex-start!important;align-items:center!important;width:100%!important;gap:12px!important}
    div[data-testid='stSidebar'] div.stButton button p {margin:0!important;text-align:left!important;display:flex!important;justify-content:flex-start!important}
    div[data-testid='stSidebar'] div.stButton button:hover {background:rgba(255,255,255,0.05)!important;color:var(--text-primary)!important;}
    div[data-testid='stSidebar'] div.stButton button[kind='primary'] {background:rgba(255,255,255,0.08)!important;color:#ffffff!important;font-weight:600!important;}
    div[data-testid='stSidebar'] div.stButton button[kind='primary'] * {color:#ffffff!important;}
    
    </style>
    """, unsafe_allow_html=True)
