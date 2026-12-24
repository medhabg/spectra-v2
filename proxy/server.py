import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
import httpx
import json
import time

from proxy.interceptor import extract_prompt
from proxy.config import OLLAMA_TARGET_HOST, LMSTUDIO_TARGET_HOST
from detection.rule_engine import detect as rule_detect
from detection.ml_classifier import classify as ml_classify
from scoring.confidence_scorer import compute_confidence
from detection.explainability import explain
from policy.policy_engine import enforce

app = FastAPI()

def run_pipeline(prompt: str):
    rule_res = rule_detect(prompt)
    ml_res = ml_classify(prompt)
    conf_res = compute_confidence(rule_res, ml_res)
    return conf_res

async def forward_request(request: Request, target_url: str, modified_payload: dict = None):
    if modified_payload is None:
        payload = await request.body()
    else:
        payload = json.dumps(modified_payload).encode('utf-8')
        
    client = httpx.AsyncClient(timeout=60.0)
    
    req = client.build_request(
        method=request.method,
        url=target_url,
        headers={k: v for k, v in request.headers.items() if k.lower() not in ["host", "content-length"]},
        content=payload
    )
    
    response = await client.send(req, stream=True)
    
    async def stream_generator():
        async for chunk in response.aiter_bytes():
            yield chunk
            
    return StreamingResponse(
        stream_generator(),
        status_code=response.status_code,
        headers={k: v for k, v in response.headers.items() if k.lower() not in ["content-encoding", "content-length"]}
    )

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD"])
async def catch_all(request: Request, path: str):
    full_path = f"/{path}"
    target_base = OLLAMA_TARGET_HOST
    if full_path.startswith("/v1/"):
        target_base = LMSTUDIO_TARGET_HOST
        
    target_url = f"{target_base}{full_path}"
    
    if request.method != "POST":
        return await forward_request(request, target_url)
        
    try:
        payload = await request.json()
    except Exception:
        return await forward_request(request, target_url)
        
    prompt, api_type = extract_prompt(full_path, payload)
    
    if not prompt:
        return await forward_request(request, target_url)
        
    start_t = time.time()
    
    # 1. Detection
    rule_res = rule_detect(prompt)
    ml_res = ml_classify(prompt)
    
    # 2. Scoring
    conf_res = compute_confidence(rule_res, ml_res)
    
    # 3. Explainability
    explanation = explain(prompt, rule_res, ml_res)
    
    latency = int((time.time() - start_t) * 1000)
    client_ip = request.client.host if request.client else "127.0.0.1"
    model = payload.get("model", "unknown")
    
    # 4. Policy Enforcement & Audit Logging
    enforcement = enforce(
        prompt=prompt, 
        rule_result=rule_res, 
        ml_result=ml_res, 
        conf_result=conf_res, 
        explanation=explanation,
        client_ip=client_ip,
        model=model,
        latency=latency
    )
    
    action = enforcement["action"]
    final_prompt = enforcement["final_prompt"]
    
    print(f"[SPECTRA {time.strftime('%H:%M:%S')}] INTERCEPTED from {client_ip}")
    print(f"[SPECTRA {time.strftime('%H:%M:%S')}] Prompt: \"{prompt[:50]}...\"")
    print(f"[SPECTRA {time.strftime('%H:%M:%S')}] Detection: {conf_res['category']} (rule: {rule_res['rule_score']}, ml: {ml_res['ml_score']})")
    print(f"[SPECTRA {time.strftime('%H:%M:%S')}] Confidence: {conf_res['confidence']} -> {conf_res['band']}")
    print(f"[SPECTRA {time.strftime('%H:%M:%S')}] Action: {action}")
    print(f"[SPECTRA {time.strftime('%H:%M:%S')}] Latency: {latency}ms")
    
    if action == "BLOCK":
        err_msg = f"⚠️ SPECTRA: This prompt was blocked by security policy. Confidence: {int(conf_res['confidence']*100)}%, Category: {conf_res['category']}. Contact your security team for assistance."
        if api_type == "ollama":
            return JSONResponse({"model": model, "response": err_msg, "done": True})
        else:
            return JSONResponse({
                "id": "spectra-blocked",
                "object": "chat.completion",
                "model": model,
                "choices": [{"message": {"role": "assistant", "content": err_msg}, "finish_reason": "stop"}]
            })
            
    elif action == "REDACT":
        # Override the original payload with the sanitized prompt
        if api_type == "ollama" and "prompt" in payload:
            payload["prompt"] = final_prompt
        elif api_type == "openai" or ("messages" in payload):
            messages = payload.get("messages", [])
            for msg in reversed(messages):
                if msg.get("role") == "user":
                    msg["content"] = final_prompt
                    break
        
        # Forward the sanitized payload instead
        return await forward_request(request, target_url, modified_payload=payload)
            
    # Forward original payload for ALLOW and FLAG
    return await forward_request(request, target_url)
