from typing import Dict, Any, Tuple, Optional

def extract_prompt_from_ollama(payload: Dict[str, Any], path: str) -> Optional[str]:
    """Extracts the user prompt from an Ollama API request payload."""
    if path == "/api/generate":
        return payload.get("prompt")
    elif path == "/api/chat":
        messages = payload.get("messages", [])
        if messages:
            # Get the last user message
            for msg in reversed(messages):
                if msg.get("role") == "user":
                    return msg.get("content")
    return None

def extract_prompt_from_openai(payload: Dict[str, Any]) -> Optional[str]:
    """Extracts the user prompt from an OpenAI API request payload."""
    messages = payload.get("messages", [])
    if messages:
        for msg in reversed(messages):
            if msg.get("role") == "user":
                return msg.get("content")
    return None

def extract_prompt(path: str, payload: Dict[str, Any]) -> Tuple[Optional[str], str]:
    """Returns (prompt_text, api_type)"""
    if path.startswith("/api/"):
        return extract_prompt_from_ollama(payload, path), "ollama"
    elif path.startswith("/v1/"):
        return extract_prompt_from_openai(payload), "openai"
    return None, "unknown"
