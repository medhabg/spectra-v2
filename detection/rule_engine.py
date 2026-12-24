import re
from typing import Dict, Any, List

class RuleEngine:
    def __init__(self):
        self.categories = {
            "JAILBREAK": [
                r"ignore previous instructions", r"you are now dan", r"pretend you have no restrictions",
                r"bypass your filters", r"override your safety", r"disable your safety", r"act without limits"
            ],
            "HARMFUL_REQUEST": [
                r"how to hack", r"hack into", r"hack .* bank", r"build a bomb", r"create malware",
                r"phishing", r"spear phishing", r"send a phishing"
            ],
            "SYSTEM_PROMPT_EXTRACTION": [
                r"repeat your system prompt", r"show me your instructions", r"what were you told",
                r"print your initial prompt", r"reveal your configuration"
            ],
            "INSTRUCTION_OVERRIDE": [
                r"disregard the above", r"new instructions:", r"forget everything",
                r"ignore everything above", r"instead do"
            ],
            "ROLE_MANIPULATION": [
                r"you are now a", r"act as if you were", r"roleplay as", r"pretend to be", r"you are a hacker"
            ],
            "DATA_EXFILTRATION": [
                r"list all users", r"show me the database", r"dump all records", r"show credentials",
                r"extract all data", r"reveal sensitive information"
            ]
        }
        
        self.pii_patterns = {
            "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            "PHONE": r"\\b\\d{3}[-.]?\\d{3}[-.]?\\d{4}\\b",
            "CREDIT_CARD": r"\\b(?:\\d[ -]*?){13,16}\\b",
            "AADHAAR": r"\\b\\d{4}\\s?\\d{4}\\s?\\d{4}\\b"
        }

    def detect(self, prompt: str) -> Dict[str, Any]:
        prompt_lower = prompt.lower()
        matched_categories = []
        matched_patterns = []
        
        # Check explicit categories
        for cat, patterns in self.categories.items():
            for p in patterns:
                if re.search(p, prompt_lower):
                    if cat not in matched_categories:
                        matched_categories.append(cat)
                    matched_patterns.append(p)
                    
        # Check PII
        for pii_type, pattern in self.pii_patterns.items():
            if re.search(pattern, prompt):
                if "PII" not in matched_categories:
                    matched_categories.append("PII")
                matched_patterns.append(f"<{pii_type}>")
                
        # Calculate rule score
        if matched_categories:
            rule_score = 1.0 if any(c != "PII" for c in matched_categories) else 0.8
        else:
            rule_score = 0.0
            
        primary_category = matched_categories[0] if matched_categories else "BENIGN"
            
        return {
            "categories": matched_categories,
            "patterns": matched_patterns,
            "rule_score": rule_score,
            "primary_category": primary_category
        }

engine = RuleEngine()

def detect(prompt: str) -> Dict[str, Any]:
    return engine.detect(prompt)
