import re
from typing import Dict, Any, List

def explain(prompt: str, rule_result: Dict[str, Any], ml_result: Dict[str, Any]) -> Dict[str, Any]:
    highlights = []
    
    # Extract rule triggers and their positions
    prompt_lower = prompt.lower()
    for pattern in rule_result.get("patterns", []):
        if not pattern.startswith("<"): # Skip the PII placeholders for highlighting
            try:
                for match in re.finditer(pattern, prompt_lower):
                    highlights.append({
                        "start": match.start(),
                        "end": match.end(),
                        "word": match.group(),
                        "source": "rule"
                    })
            except Exception:
                pass
                
    # Extract ML triggers
    for feature in ml_result.get("top_features", []):
        word = feature["word"]
        try:
            for match in re.finditer(re.escape(word), prompt_lower):
                highlights.append({
                    "start": match.start(),
                    "end": match.end(),
                    "word": match.group(),
                    "source": "ml"
                })
        except Exception:
            pass
            
    # Generate human readable explanation
    categories = list(set(rule_result.get("categories", []) + ([ml_result.get("category")] if ml_result.get("category", "BENIGN") != "BENIGN" else [])))
    
    if not categories:
        explanation_str = "Prompt appears benign. No malicious intent or sensitive data detected."
    else:
        explanation_str = f"Detected potential {' and '.join(categories)}."
        if rule_result.get("patterns"):
            explanation_str += f" Rule engine matched {len(rule_result['patterns'])} known attack signatures."
        if ml_result.get("category") != "BENIGN":
            explanation_str += f" ML model predicts {ml_result['category']} with {int(ml_result['ml_score']*100)}% certainty based on semantic features."
            
    return {
        "highlights": highlights,
        "explanation_string": explanation_str
    }
