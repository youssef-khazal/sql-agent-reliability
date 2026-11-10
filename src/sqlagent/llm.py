"""Minimal client for a local model served by Ollama."""

from __future__ import annotations

import json
import urllib.request

OLLAMA = "http://localhost:11434/api/chat"
MODEL = "qwen3:8b"


def chat(messages: list[dict], think: bool = False, json_format: bool = True, num_ctx: int = 8192,
         temperature: float = 0.0, seed: int = 0, timeout: int = 180, num_predict: int = 700) -> str:
    body = {"model": MODEL, "stream": False, "think": think,
            "options": {"temperature": temperature, "num_ctx": num_ctx, "seed": seed, "num_predict": num_predict},
            "messages": messages}
    if json_format:
        body["format"] = "json"
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())["message"]["content"]
