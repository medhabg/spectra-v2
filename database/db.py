import sqlite3
import os
import json
from typing import Dict, Any, List

DB_PATH = os.path.join(os.path.dirname(__file__), "spectra.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    # Audit log for every intercepted prompt
    c.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tx_id TEXT UNIQUE,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            client_ip TEXT,
            app_name TEXT,
            user_email TEXT,
            llm_model TEXT,
            original_prompt TEXT,
            final_prompt TEXT,
            action TEXT,
            confidence REAL,
            risk_band TEXT,
            category TEXT,
            rule_score REAL,
            ml_score REAL,
            explanation_json TEXT,
            latency_ms INTEGER
        )
    ''')
    
    # Alerts triage table
    c.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tx_id TEXT,
            status TEXT DEFAULT 'OPEN',
            analyst_notes TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def log_transaction(tx_data: Dict[str, Any]):
    conn = get_connection()
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO audit_log (
            tx_id, client_ip, app_name, user_email, llm_model, 
            original_prompt, final_prompt, action, confidence, 
            risk_band, category, rule_score, ml_score, 
            explanation_json, latency_ms
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        tx_data.get("tx_id"),
        tx_data.get("client_ip"),
        tx_data.get("app_name", "Terminal"),
        tx_data.get("user_email", "dev.user@spectra.io"),
        tx_data.get("llm_model", "unknown"),
        tx_data.get("original_prompt"),
        tx_data.get("final_prompt"),
        tx_data.get("action"),
        tx_data.get("confidence"),
        tx_data.get("risk_band"),
        tx_data.get("category"),
        tx_data.get("rule_score"),
        tx_data.get("ml_score"),
        json.dumps(tx_data.get("explanation", {})),
        tx_data.get("latency_ms")
    ))
    
    # Create an alert if it was flagged, blocked, or redacted
    if tx_data.get("action") in ["BLOCK", "FLAG", "REDACT"]:
        c.execute('INSERT INTO alerts (tx_id) VALUES (?)', (tx_data.get("tx_id"),))
        
    conn.commit()
    conn.close()

# Initialize DB on load
init_db()
