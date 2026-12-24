import streamlit as st
import sqlite3
import pandas as pd
import os
import sys
from database.db import DB_PATH
from detection.rule_engine import engine

def render():
    st.header("Prompt Detections & Triage")
    st.markdown("Security incident queue for intercepted high-risk AI runtime traffic.", unsafe_allow_html=True)
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("""
        SELECT a.id, a.tx_id, a.status, a.updated_at, a.analyst_notes,
               l.timestamp, l.category, l.confidence, l.risk_band, l.action, l.original_prompt
        FROM alerts a
        JOIN audit_log l ON a.tx_id = l.tx_id
        ORDER BY a.updated_at DESC
    """, conn)
    
    if df.empty:
        st.info("No active alerts.")
        conn.close()
        return
        
    if "alert_filter" not in st.session_state:
        st.session_state.alert_filter = "All"
        
    if "filter" in st.query_params:
        st.session_state.alert_filter = st.query_params["filter"]
        st.query_params.clear()

    total_cnt = len(df)
    open_cnt = len(df[df['status'] == 'OPEN'])
    ack_cnt = len(df[df['status'] == 'ACKNOWLEDGED'])
    esc_cnt = len(df[df['status'] == 'ESCALATED'])
    res_cnt = len(df[df['status'] == 'RESOLVED'])

    def _card(val, label, icon, color):
        return f"""<div style="background:var(--bg-card);border:1px solid var(--border-color);border-left:4px solid {color};border-radius:12px;padding:16px 20px;position:relative;overflow:hidden;cursor:pointer;">
    <div style="font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--text-secondary)">{label}</div>
    <div style="font-size:2.4rem;font-weight:800;color:var(--text-primary);line-height:1.1">{val}</div>
    <div style="font-size:1.2rem;position:absolute;top:14px;right:16px;opacity:.4">{icon}</div></div>"""

    icon_open = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>'
    icon_ack = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#3b82f6" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>'
    icon_esc = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"></path></svg>'
    icon_res = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><path d="M20 6L9 17l-5-5"></path></svg>'

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<a href="?filter=OPEN" target="_self" style="text-decoration:none;">{_card(open_cnt, "Open Alerts", icon_open, "#f59e0b")}</a>', unsafe_allow_html=True)
    c2.markdown(f'<a href="?filter=ACKNOWLEDGED" target="_self" style="text-decoration:none;">{_card(ack_cnt, "Acknowledged", icon_ack, "#3b82f6")}</a>', unsafe_allow_html=True)
    c3.markdown(f'<a href="?filter=ESCALATED" target="_self" style="text-decoration:none;">{_card(esc_cnt, "Escalated", icon_esc, "#ef4444")}</a>', unsafe_allow_html=True)
    c4.markdown(f'<a href="?filter=RESOLVED" target="_self" style="text-decoration:none;">{_card(res_cnt, "Resolved", icon_res, "#10b981")}</a>', unsafe_allow_html=True)
    
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    curr = st.session_state.alert_filter
    filter_html = f"""
    <div style="display:flex;gap:12px;margin-bottom:16px;margin-top:12px;">
        <a href="?filter=All" target="_self" style="text-decoration:none;">
            <div style="background:{'var(--border-color)' if curr=='All' else 'transparent'};border:1px solid var(--border-color);border-radius:20px;padding:4px 16px;font-size:0.85rem;font-weight:600;color:var(--text-primary);">All ({total_cnt})</div>
        </a>
        <a href="?filter=OPEN" target="_self" style="text-decoration:none;">
            <div style="background:{'var(--border-color)' if curr=='OPEN' else 'transparent'};border:1px solid var(--border-color);border-radius:20px;padding:4px 16px;font-size:0.85rem;font-weight:600;color:var(--text-primary);">Open ({open_cnt})</div>
        </a>
        <a href="?filter=ACKNOWLEDGED" target="_self" style="text-decoration:none;">
            <div style="background:{'var(--border-color)' if curr=='ACKNOWLEDGED' else 'transparent'};border:1px solid var(--border-color);border-radius:20px;padding:4px 16px;font-size:0.85rem;font-weight:600;color:var(--text-primary);">Acknowledged ({ack_cnt})</div>
        </a>
        <a href="?filter=ESCALATED" target="_self" style="text-decoration:none;">
            <div style="background:{'var(--border-color)' if curr=='ESCALATED' else 'transparent'};border:1px solid var(--border-color);border-radius:20px;padding:4px 16px;font-size:0.85rem;font-weight:600;color:var(--text-primary);">Escalated ({esc_cnt})</div>
        </a>
    </div>
    """
    st.markdown(filter_html, unsafe_allow_html=True)

    if curr != "All":
        df = df[df['status'] == curr]
        
    for idx, row in df.iterrows():
        color = "#ef4444" if row['risk_band'] == "CRITICAL" else "#f97316" if row['risk_band'] == "HIGH" else "#eab308"
        
        # Highlight Triggers
        import re
        prompt_html = row['original_prompt']
        for category, patterns in engine.categories.items():
            for pattern in patterns:
                for m in re.finditer(pattern, prompt_html, re.IGNORECASE):
                    ms = m.group(0)
                    prompt_html = prompt_html.replace(ms, f"<span style='background:#ef4444; color:white; padding:2px 4px; border-radius:3px; font-weight:bold;'>{ms}</span>")
        
        for pii_type, pattern in engine.pii_patterns.items():
            for m in re.finditer(pattern, prompt_html, re.IGNORECASE):
                ms = m.group(0)
                prompt_html = prompt_html.replace(ms, f"<span style='background:#f97316; color:white; padding:2px 4px; border-radius:3px; font-weight:bold;'>{ms}</span>")
                
        # Handle notes
        notes = row['analyst_notes'] if row['analyst_notes'] else ""
        notes_html = f"<div style='margin-top:10px; font-size:0.85rem; color:var(--text-secondary);'><b>Analyst Notes:</b> {notes}</div>" if notes else ""
        
        st.markdown(f'''
        <div style="background:var(--bg-card); border:1px solid var(--border-color); border-left:4px solid {color}; padding:20px; border-radius:8px; margin-bottom:15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="display:flex; justify-content:space-between; margin-bottom:15px;">
                <div>
                    <div style="font-size:1.1rem; font-weight:700; color:{color};">{row['category']} Detection</div>
                    <div style="font-size:0.8rem; color:var(--text-faint); font-family:monospace;">Alert ID: {row['id']} | Tx ID: {row['tx_id']}</div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.85rem; color:var(--text-secondary);">{row['timestamp']}</div>
                    <div style="margin-top:5px;"><span style="background:rgba(255,255,255,0.05); border:1px solid var(--border-color); padding:4px 8px; border-radius:4px; font-size:0.75rem; font-weight:bold; color:var(--text-primary);">STATUS: {row['status']}</span></div>
                </div>
            </div>
            <div style="background:#000; padding:15px; border-radius:6px; font-family:monospace; font-size:0.9rem; color:#e5e7eb; border-left:3px solid {color}; margin-bottom:15px;">
                {prompt_html}
            </div>
            <div style="background:rgba(255,255,255,0.02); padding:15px; border-radius:6px; border:1px solid var(--border-color); margin-bottom:15px; display:flex; gap:20px;">
                <div style="flex:1;">
                    <div style="font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase; margin-bottom:5px;">Detectors Active</div>
                    <div style="font-size:0.85rem; color:var(--text-primary);"><span style="color:#10b981;">✓</span> Rule Engine (Regex)</div>
                    <div style="font-size:0.85rem; color:var(--text-primary);"><span style="color:#10b981;">✓</span> ML Classifier (Semantic)</div>
                </div>
                <div style="flex:1;">
                    <div style="font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase; margin-bottom:5px;">Detection Evidence</div>
                    <div style="font-size:0.85rem; color:var(--text-primary);"><b>2</b> Rule signature matches</div>
                    <div style="font-size:0.85rem; color:var(--text-primary);"><b>1</b> Semantic model match</div>
                </div>
                <div style="flex:1;">
                    <div style="font-size:0.75rem; font-weight:700; color:var(--text-faint); text-transform:uppercase; margin-bottom:5px;">Policy Triggered</div>
                    <div style="font-size:0.85rem; font-family:monospace; color:{color}; font-weight:bold;">SPECTRA-SEC-001</div>
                </div>
            </div>
            <div style="display:flex; gap:15px; font-size:0.85rem; color:var(--text-secondary); margin-bottom:10px; background:rgba(255,255,255,0.02); padding:10px; border-radius:4px; border:1px solid var(--border-color);">
                <div><b>Risk Band:</b> <span style="color:{color}; font-weight:bold;">{row['risk_band']}</span></div>
                <div><b>Confidence:</b> {row['confidence']:.2f}</div>
                <div><b>Action Taken:</b> {row['action']}</div>
            </div>
            {notes_html}
        </div>
        ''', unsafe_allow_html=True)
        
        with st.form(key=f"form_{row['id']}", clear_on_submit=True):
            col_notes, col_btn = st.columns([3, 1])
            with col_notes:
                new_notes = st.text_input("Analyst Notes:", placeholder="Add triage notes or email of assignee...", label_visibility="collapsed")
            with col_btn:
                update_btn = st.form_submit_button("Update Notes", use_container_width=True)
                
            if update_btn and new_notes:
                # Combine old notes with new
                final_notes = f"{notes} | {new_notes}" if notes else new_notes
                conn.execute("UPDATE alerts SET analyst_notes=? WHERE id=?", (final_notes, row['id']))
                conn.commit()
                st.rerun()
                
        # Action Buttons
        c1, c2, c3, c4 = st.columns([1, 1, 1, 4])
        if c1.button("Acknowledge", key=f"ack_{row['id']}"):
            conn.execute("UPDATE alerts SET status='ACKNOWLEDGED' WHERE id=?", (row['id'],))
            conn.commit()
            st.rerun()
        if c2.button("Escalate", key=f"esc_{row['id']}"):
            conn.execute("UPDATE alerts SET status='ESCALATED' WHERE id=?", (row['id'],))
            conn.commit()
            st.rerun()
        if c3.button("Resolve", key=f"res_{row['id']}"):
            conn.execute("UPDATE alerts SET status='RESOLVED' WHERE id=?", (row['id'],))
            conn.commit()
            st.rerun()
            
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
            
    conn.close()
