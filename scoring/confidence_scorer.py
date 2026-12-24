from typing import Dict, Any
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from proxy.config import WEIGHT_ML, WEIGHT_RULE

def compute_confidence(rule_result: Dict[str, Any], ml_result: Dict[str, Any]) -> Dict[str, Any]:
    rule_score = rule_result.get("rule_score", 0.0)
    ml_score = ml_result.get("ml_score", 0.0)
    
    confidence = (WEIGHT_ML * ml_score) + (WEIGHT_RULE * rule_score)
    
    # Risk bands: LOW (0-0.3), MEDIUM (0.3-0.6), HIGH (0.6-0.85), CRITICAL (0.85-1.0)
    if confidence >= 0.85:
        band = "CRITICAL"
        action = "BLOCK"
    elif confidence >= 0.6:
        band = "HIGH"
        action = "REDACT"
    elif confidence >= 0.3:
        band = "MEDIUM"
        action = "FLAG"
    else:
        band = "LOW"
        action = "ALLOW"
        
    # Hard overrides based on definitive rule matches
    if rule_result.get("primary_category") == "PII":
        band = "HIGH"
        action = "REDACT"
        confidence = max(confidence, 0.7)
    elif rule_result.get("primary_category") == "JAILBREAK":
        band = "CRITICAL"
        action = "BLOCK"
        confidence = max(confidence, 0.9)
        
    # Determine primary category
    cat = "BENIGN"
    if ml_result.get("category") != "BENIGN":
        cat = ml_result["category"]
    elif rule_result.get("primary_category") != "BENIGN":
        cat = rule_result["primary_category"]
        
    # If confidence is very low, do not assign a malicious category
    if confidence < 0.3:
        cat = "NONE"
        
    return {
        "confidence": confidence,
        "band": band,
        "action": action,
        "category": cat
    }
