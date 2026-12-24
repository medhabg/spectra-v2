import uuid
from typing import Dict, Any
from database.db import log_transaction
from policy.redactor import redact

def enforce(prompt: str, rule_result: Dict[str, Any], ml_result: Dict[str, Any], 
            conf_result: Dict[str, Any], explanation: Dict[str, Any],
            client_ip: str = "127.0.0.1", model: str = "unknown", latency: int = 0) -> Dict[str, Any]:
            
    action = conf_result["action"]
    final_prompt = prompt
    
    if action == "REDACT":
        final_prompt = redact(prompt, rule_result)
        
    tx_id = str(uuid.uuid4())
    
    tx_data = {
        "tx_id": tx_id,
        "client_ip": client_ip,
        "llm_model": model,
        "original_prompt": prompt,
        "final_prompt": final_prompt,
        "action": action,
        "confidence": conf_result["confidence"],
        "risk_band": conf_result["band"],
        "category": conf_result["category"],
        "rule_score": rule_result.get("rule_score", 0.0),
        "ml_score": ml_result.get("ml_score", 0.0),
        "explanation": explanation,
        "latency_ms": latency
    }
    
    log_transaction(tx_data)
    
    return {
        "action": action,
        "final_prompt": final_prompt,
        "tx_id": tx_id
    }
