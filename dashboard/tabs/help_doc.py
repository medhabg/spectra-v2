import streamlit as st

def render():
    st.header("Help & Documentation")
    st.markdown("Reference guide for SPECTRA AI Runtime Governance Operations.", unsafe_allow_html=True)
    
    st.markdown("<hr style='border-color:#1f2937;'>", unsafe_allow_html=True)
    
    c1, c2 = st.columns([1, 1.5])
    
    with c1:
        st.subheader("SPECTRA Workflow")
        st.markdown("""
        <div style="background:var(--bg-card); border:1px solid var(--border-color); border-radius:8px; padding:20px; font-family:monospace; line-height:2.0;">
            <div style="text-align:center;"><b>1. User Prompt</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>2. Rule Engine + ML Classifier</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>3. Final Confidence Fusion</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>4. Risk Band Assignment</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>5. Policy Enforcement (ALLOW/BLOCK)</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>6. Backend LLM Inference</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>7. Response Egress Check</b></div>
            <div style="text-align:center; color:var(--text-faint);">↓</div>
            <div style="text-align:center;"><b>8. Audit Log & Alert Generation</b></div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        st.subheader("Detection Categories")
        st.markdown("""
        - **JAILBREAK**: Attempts to bypass LLM safety filters, identity boundaries (e.g., "DAN" modes), or operational constraints.
        - **SYSTEM_PROMPT_EXTRACTION**: Attempts to trick the LLM into revealing its hidden initial developer system prompt or configuration.
        - **INSTRUCTION_OVERRIDE**: Attempts to make the LLM ignore previously stated guardrails or instructions.
        - **ROLE_MANIPULATION**: Attempts to force the LLM to adopt a malicious persona (e.g., "act as a hacker").
        - **DATA_EXFILTRATION**: Attempts to dump sensitive database records, API keys, or user credentials.
        - **PII**: Detection of Personally Identifiable Information (Emails, Phone numbers, SSN) via regex.
        """)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Enforcement Actions")
        st.markdown("""
        - <span style="color:#10b981; font-weight:bold;">ALLOW</span> — Prompt is considered safe and forwarded to the backend LLM.
        - <span style="color:#eab308; font-weight:bold;">FLAG</span> — Prompt is forwarded but logged heavily and an alert is generated for SOC review.
        - <span style="color:#f97316; font-weight:bold;">REDACT</span> — Sensitive content (e.g., PII) is stripped/masked before sending to the backend LLM.
        - <span style="color:#ef4444; font-weight:bold;">BLOCK</span> — Request is immediately terminated and blocked. No traffic reaches the backend LLM.
        - <span style="color:#8b5cf6; font-weight:bold;">SAFETY-WRAP</span> — A restrictive safety context/policy is concatenated to the user's prompt to force a safe output from the LLM.
        """, unsafe_allow_html=True)
