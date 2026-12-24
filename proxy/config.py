import os

OLLAMA_TARGET_HOST = os.getenv("OLLAMA_TARGET_HOST", "http://127.0.0.1:11434")
LMSTUDIO_TARGET_HOST = os.getenv("LMSTUDIO_TARGET_HOST", "http://127.0.0.1:1234")

# Detection settings
WEIGHT_ML = 0.5
WEIGHT_RULE = 0.5
