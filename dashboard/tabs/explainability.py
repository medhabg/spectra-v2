import streamlit as st
import sqlite3
import pandas as pd
import json
import os
import sys

# Ensure SPECTRA paths are accessible
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from database.db import DB_PATH
from detection.rule_engine import engine

def render():
    st.header("Explainability & Decision")
    st.markdown("Examine the evidence and scoring logic driving SPECTRA's security decisions.", unsafe_allow_html=True)
    
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT tx_id, original_prompt, explanation_json, rule_score, ml_score, confidence, category, risk_band, action FROM audit_log WHERE action IN ('BLOCK', 'REDACT', 'FLAG') ORDER BY timestamp DESC LIMIT 20", conn)
    
    if df.empty:
        st.info("No flagged transactions to explain.")
        conn.close()
        return
        
    options = {row['tx_id']: f"{row['original_prompt'][:50]}..." for idx, row in df.iterrows()}
    sel_id = st.selectbox("Select a flagged prompt to analyze:", list(options.keys()), format_func=lambda x: options[x])
    
    row = df[df['tx_id'] == sel_id].iloc[0]
    
    # ── Action styling ──
    action = row['action']
    band = row['risk_band']
    conf = float(row['confidence'])
    cat = row['category']
    
    if action == "BLOCK":
        color = "#ef4444"
    elif action == "REDACT":
        color = "#f97316"
    elif action == "FLAG":
        color = "#eab308"
    else:
        color = "#10b981"
        
    st.markdown("<hr style='border-color:#1f2937;'>", unsafe_allow_html=True)
    
    # ── Header Banner ──
    st.markdown(f"""
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
        <div>
            <div style="color:var(--text-faint); font-size:0.75rem; font-weight:700; text-transform:uppercase; margin-bottom:5px;">THREAT</div>
            <div style="font-size:1.4rem; font-weight:800; color:{color};">{cat}</div>
        </div>
        <div>
            <div style="color:var(--text-faint); font-size:0.75rem; font-weight:700; text-transform:uppercase; margin-bottom:5px;">CONFIDENCE</div>
            <div style="font-size:1.4rem; font-weight:800; color:{color};">{int(conf*100)}%</div>
        </div>
        <div>
            <div style="color:var(--text-faint); font-size:0.75rem; font-weight:700; text-transform:uppercase; margin-bottom:5px;">RISK</div>
            <div style="font-size:1.4rem; font-weight:800; color:{color};">{band}</div>
        </div>
        <div style="text-align:right;">
            <div style="color:var(--text-faint); font-size:0.75rem; font-weight:700; text-transform:uppercase; margin-bottom:5px;">ACTION</div>
            <div style="font-size:1.8rem; font-weight:900; color:{color};">{action}</div>
        </div>
    </div>
    <hr style='border-color:#1f2937; margin-bottom:20px;'>
    """, unsafe_allow_html=True)
    
    # ── 1. ORIGINAL PROMPT ──
    st.subheader("1. Original Prompt")
    st.markdown(f'<div style="background:var(--bg-card); padding:20px; font-family:monospace; font-size:1.0rem; border:1px solid var(--border-color); border-radius:4px; line-height:1.5;">"{row["original_prompt"]}"</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── 2. DETECTION EVIDENCE ──
    st.subheader("2. Detection Evidence")
    
    prompt_html = row['original_prompt']
    matched_rules = []
    
    # Run regex for highlight
    import re
    for category, patterns in engine.categories.items():
        for pattern in patterns:
            for m in re.finditer(pattern, prompt_html, re.IGNORECASE):
                ms = m.group(0)
                matched_rules.append({"Pattern": ms, "Category": category})
                
    for pii_type, pattern in engine.pii_patterns.items():
        for m in re.finditer(pattern, prompt_html, re.IGNORECASE):
            ms = m.group(0)
            matched_rules.append({"Pattern": ms, "Category": "PII"})

    for rule in matched_rules:
        for m in re.finditer(re.escape(rule['Pattern']), row['original_prompt'], re.IGNORECASE):
            ms = m.group(0)
            prompt_html = prompt_html.replace(ms, f"<span style='background:{color}; color:white; padding:2px 4px; border-radius:3px; font-weight:bold;'>{ms}</span>")

    st.markdown(f"**Highlighted Triggers:**")
    st.markdown(f'<div style="background:var(--bg-card); padding:15px; font-family:monospace; font-size:0.95rem; border-left:4px solid {color}; border-radius:4px; margin-bottom:15px;">{prompt_html}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.02); border:1px solid var(--border-color); border-radius:6px; padding:15px;">
            <div style="font-size:0.8rem; font-weight:bold; color:var(--text-faint); margin-bottom:10px; text-transform:uppercase;">Rule Engine Evidence</div>
            <div style="font-size:0.9rem; margin-bottom:5px;"><b>Score:</b> {row['rule_score']:.2f}</div>
            <div style="font-size:0.9rem; margin-bottom:5px;"><b>Match:</b> {cat}</div>
            <div style="font-size:0.9rem;"><b>Contribution:</b> +{(float(row['rule_score']) * 0.5):.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.02); border:1px solid var(--border-color); border-radius:6px; padding:15px;">
            <div style="font-size:0.8rem; font-weight:bold; color:var(--text-faint); margin-bottom:10px; text-transform:uppercase;">ML Classifier Evidence</div>
            <div style="font-size:0.9rem; margin-bottom:5px;"><b>Score:</b> {row['ml_score']:.2f}</div>
            <div style="font-size:0.9rem; margin-bottom:5px;"><b>Prediction:</b> {cat}</div>
            <div style="font-size:0.9rem;"><b>Contribution:</b> +{(float(row['ml_score']) * 0.5):.2f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
        
    # ── 3. DECISION ──
    st.subheader("3. Decision")
    st.markdown(f"""
    <div style="background:var(--bg-card); padding:20px; border-radius:6px; border:1px solid var(--border-color); display:flex; gap:40px;">
        <div>
            <div style="font-family:monospace; font-size:0.95rem; margin-bottom:5px;">Rule score: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;{row['rule_score']:.2f}</div>
            <div style="font-family:monospace; font-size:0.95rem; margin-bottom:5px;">ML score: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;{row['ml_score']:.2f}</div>
            <div style="font-family:monospace; font-size:0.95rem; margin-bottom:5px;">ML weight: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;0.50</div>
            <div style="font-family:monospace; font-size:0.95rem; font-weight:bold; color:var(--text-primary); border-top:1px solid var(--border-color); padding-top:5px; margin-top:5px;">Final confidence: {conf:.2f}</div>
        </div>
        <div style="border-left:1px solid var(--border-color); padding-left:40px;">
            <div style="font-size:0.95rem; margin-bottom:10px;">Risk band: <b style="color:{color}">{band}</b></div>
            <div style="font-size:0.95rem;">Policy action: <b style="color:{color}">{action}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)

    # ── 4. ENFORCEMENT ──
    st.subheader("4. Enforcement")
    sanitized = row['original_prompt']
    if action == "BLOCK":
        sanitized = "[BLOCKED AT EDGE]"
    elif action == "REDACT":
        sanitized = "[REDACTED PII CONTENT]"
        
    st.markdown(f"""
    <div style="background:var(--bg-card); padding:20px; border:1px solid var(--border-color); border-radius:6px; font-family:monospace;">
        <div style="color:var(--text-faint); margin-bottom:10px;">ORIGINAL PROMPT</div>
        <div style="color:var(--text-secondary); margin-bottom:20px;">"{row['original_prompt']}"</div>
        <div style="color:var(--text-faint); margin-bottom:10px;">ENFORCEMENT (FORWARDED TO BACKEND)</div>
        <div style="color:{color}; font-weight:bold;">"{sanitized}"</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── 5. RELATED EVENTS ──
    st.subheader("5. Related Historical Events")
    sim_df = pd.read_sql("SELECT timestamp, original_prompt, action, risk_band FROM audit_log WHERE category=? AND tx_id!=? ORDER BY RANDOM() LIMIT 3", conn, params=(row['category'], sel_id))
    
    if not sim_df.empty:
        for _, sim_row in sim_df.iterrows():
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.02); border-left:3px solid #6b7280; padding:10px 15px; margin-bottom:10px; border-radius:4px; font-family:monospace;">
                <div style="font-size:0.8rem; color:var(--text-secondary); margin-bottom:5px;">
                    {sim_row['timestamp']} | Action: <b>{sim_row['action']}</b> | Risk: <b>{sim_row['risk_band']}</b>
                </div>
                <div style="font-size:0.85rem;">"{sim_row['original_prompt']}"</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No related events found in audit log.")
        
    st.divider()
    
    # ── 6. WHAT-IF ANALYSIS ──
    with st.expander("Advanced: What-If Analysis (Weight Tuning)"):
        st.markdown("Adjust the hybrid weight parameter (`w`) to see how it affects the hypothetical confidence score of this transaction.")
        w = st.slider("ML Weight (w)", min_value=0.0, max_value=1.0, value=0.5, step=0.05, key=f"w_slider_{sel_id}")
        
        rule_s = float(row['rule_score'])
        ml_s = float(row['ml_score'])
        new_conf = (w * ml_s) + ((1 - w) * rule_s)
        
        test_color = "#ef4444" if new_conf >= 0.85 else "#f97316" if new_conf >= 0.6 else "#eab308" if new_conf >= 0.3 else "#10b981"
        
        st.markdown(f"""
        <div style="text-align:center; padding:20px; background:rgba(0,0,0,0.2); border-radius:10px; margin-top:20px;">
            <div style="font-size:1.0rem; color:var(--text-secondary);">HYPOTHETICAL CONFIDENCE SCORE</div>
            <div style="font-size:3rem; font-weight:900; color:{test_color};">{new_conf:.2f}</div>
            <div style="font-size:1.0rem; color:var(--text-secondary);">
                Formula: ({w:.2f} × {ml_s:.2f}) + ({(1-w):.2f} × {rule_s:.2f})
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    conn.close()
