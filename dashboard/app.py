import streamlit as st
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dashboard.theme import inject_theme
from dashboard.tabs import overview, transactions, prompt_live_test, detections_triage, explainability, benchmark, policy_audit, help_doc

st.set_page_config(page_title="SPECTRA v2.0", layout="wide", initial_sidebar_state="expanded")

inject_theme()

_nav_icons = {
    "Overview": ":material/bar_chart:",
    "Traffic Logs": ":material/list_alt:",
    "Live Security Test": ":material/science:",
    "Detections & Triage": ":material/warning:",
    "Explainability & Decision": ":material/lightbulb:",
    "Governance & Audit": ":material/gavel:",
    "Security Evaluation": ":material/cloud_sync:",
    "Help & Documentation": ":material/help_outline:"
}

cur_page = st.session_state.get("page", "Overview")

with st.sidebar:
    st.markdown('''
    <div style="padding: 15px 0 20px 0; border-bottom: 1px solid #1f2937; margin-bottom: 15px; display: flex; align-items: center; gap: 12px;">
        <div style="background: linear-gradient(135deg, #1d4ed8, #7c3aed); border-radius: 10px; padding: 12px; display: flex; align-items: center; justify-content: center; width: 48px; height: 48px;">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#60a5fa" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            </svg>
        </div>
        <div>
            <div style="font-size: 1.8rem; font-weight: 900; color: #f9fafb; letter-spacing: 0.02em; line-height: 1.0; margin-bottom: 4px;">SPECTRA</div>
            <div style="font-size: 0.65rem; color: #9ca3af; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; line-height: 1.4;">
                AI RUNTIME GOVERNANCE<br>PLATFORM
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown('''
    <div style="background:rgba(16,185,129,0.1); border:1px solid #10b981; padding:8px; border-radius:5px; text-align:center; color:#34d399; font-weight:bold; margin-bottom: 20px;">
        PROXY STATUS: ONLINE<br>
        <span style="font-size:0.75rem; font-weight:normal;">Target: 127.0.0.1:11434</span>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
    
    def _draw_nav(nav):
        icon = _nav_icons.get(nav, ":material/circle:")
        is_sel = (cur_page == nav)
        if st.button(nav, key=f"nav_{nav}", use_container_width=True, icon=icon, type="primary" if is_sel else "secondary"):
            st.session_state["page"] = nav
            st.rerun()

    def _section_header(title):
        st.markdown(f'<div style="font-size:0.7rem; font-weight:800; color:#9ca3af; text-transform:uppercase; margin-bottom:10px; margin-top:15px; letter-spacing:0.1em; border-bottom:1px solid #1f2937; padding-bottom:5px;">{title}</div>', unsafe_allow_html=True)

    _draw_nav("Overview")
    
    _section_header("OPERATIONS")
    _draw_nav("Traffic Logs")
    _draw_nav("Live Security Test")
    _draw_nav("Detections & Triage")
    
    _section_header("ANALYSIS")
    _draw_nav("Explainability & Decision")
    
    _section_header("GOVERNANCE")
    _draw_nav("Governance & Audit")
    
    _section_header("RESEARCH")
    _draw_nav("Security Evaluation")
    
    _section_header("HELP")
    _draw_nav("Help & Documentation")

    # --- ZSCALER UI CLONE START ---
    
    st.markdown('<div style="height:2px;background:#1f2937;margin:15px 0 10px 0;border-radius:2px"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:.65rem;font-weight:700;text-transform:uppercase;letter-spacing:.14em;color:#6b7280;margin-bottom:4px">Filters</div>', unsafe_allow_html=True)
    risk_filter = st.selectbox("Risk Level", ["All","LOW","MEDIUM","HIGH","CRITICAL"], key="risk_filter", label_visibility="collapsed")
    
    st.markdown('<div style="height:2px;background:#1f2937;margin:10px 0 10px 0;border-radius:2px"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:.65rem;font-weight:700;text-transform:uppercase;letter-spacing:.14em;color:#6b7280;margin-bottom:6px">Controls</div>', unsafe_allow_html=True)
    auto_refresh = st.toggle("Auto-refresh (30s)", value=False, key="auto_refresh_tog2")
    if st.button("Refresh Now", use_container_width=True, key="refresh_btn2", icon=":material/refresh:"):
        st.rerun()

    # Fetch actual stats from DB
    import sqlite3
    from database.db import DB_PATH
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT action, COUNT(*) FROM audit_log GROUP BY action")
        action_counts = dict(c.fetchall())
        conn.close()
        blocked_ct = action_counts.get("BLOCK", 0)
        redacted_ct = action_counts.get("REDACT", 0)
        flagged_ct = action_counts.get("FLAG", 0)
    except Exception:
        blocked_ct = redacted_ct = flagged_ct = 0

    st.markdown('<div style="height:2px;background:#1f2937;margin:10px 0 10px 0;border-radius:2px"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:.65rem;font-weight:700;text-transform:uppercase;letter-spacing:.14em;color:#6b7280;margin-bottom:6px">Enforcement Stats</div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="display:flex;gap:5px;flex-wrap:wrap">'
        f'<span style="background:rgba(239,68,68,0.2);color:#f87171;border:1px solid rgba(239,68,68,0.5);border-radius:20px;padding:3px 10px;font-size:.78rem;font-weight:700">BLOCKED {blocked_ct}</span>'
        f'<span style="background:rgba(234,179,8,0.2);color:#facc15;border:1px solid rgba(234,179,8,0.5);border-radius:20px;padding:3px 10px;font-size:.78rem;font-weight:700">REDACTED {redacted_ct}</span>'
        f'<span style="background:rgba(16,185,129,0.2);color:#34d399;border:1px solid rgba(16,185,129,0.5);border-radius:20px;padding:3px 10px;font-size:.78rem;font-weight:700">FLAGGED {flagged_ct}</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:2px;background:#1f2937;margin:10px 0 10px 0;border-radius:2px"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:.65rem;font-weight:700;text-transform:uppercase;letter-spacing:.14em;color:#6b7280;margin-bottom:6px">Quick Actions</div>', unsafe_allow_html=True)
    if st.button("Edit Policies", use_container_width=True, key="qa_policy", icon=":material/gavel:"):
        st.session_state["page"] = "Governance & Audit"
        st.rerun()
    st.download_button("Export Audit Log", data="dummy,csv,data\n1,2,3", file_name="spectra_audit_log.csv", mime="text/csv", use_container_width=True, key="qa_audit_dl2", icon=":material/assignment:")
    if st.button("Notify SOC", use_container_width=True, key="qa_soc2", icon=":material/campaign:"):
        st.success("SOC Notified!")
        
    st.markdown('<div style="height:20px"></div>', unsafe_allow_html=True)

if cur_page == "Overview":
    overview.render()
elif cur_page == "Traffic Logs":
    transactions.render()
elif cur_page == "Live Security Test":
    prompt_live_test.render()
elif cur_page == "Detections & Triage":
    detections_triage.render()
elif cur_page == "Explainability & Decision":
    explainability.render()
elif cur_page == "Governance & Audit":
    policy_audit.render()
elif cur_page == "Security Evaluation":
    benchmark.render()
elif cur_page == "Help & Documentation":
    help_doc.render()
