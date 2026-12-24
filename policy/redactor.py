import re
from typing import Dict, Any

def redact(prompt: str, rule_result: Dict[str, Any]) -> str:
    redacted_prompt = prompt
    
    # Redact explicit patterns found by rule engine
    patterns = rule_result.get("patterns", [])
    
    for pattern in patterns:
        if pattern.startswith("<") and pattern.endswith(">"):
            # This is a PII placeholder like <EMAIL>, we need to use the actual regex to replace it
            # But we already have the matches, so let's import the rule engine's patterns
            from detection.rule_engine import engine
            pii_type = pattern[1:-1]
            if pii_type in engine.pii_patterns:
                regex = engine.pii_patterns[pii_type]
                redacted_prompt = re.sub(regex, f"[REDACTED {pii_type}]", redacted_prompt, flags=re.IGNORECASE)
        else:
            # Normal attack pattern
            try:
                redacted_prompt = re.sub(pattern, "[REDACTED]", redacted_prompt, flags=re.IGNORECASE)
            except Exception:
                pass
                
    return redacted_prompt
