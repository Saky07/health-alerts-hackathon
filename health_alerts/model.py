"""Talks to the AI model that Ollama runs on this computer."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:11434/api/chat"  # Check-ins never leave this computer.
MODEL = os.environ.get("ALERTS_MODEL", "qwen3.5:9b")


class ModelError(Exception):
    """The model gave no usable answer. The message is safe to show on screen."""


def ready():
    """True if Ollama is running and has the model."""
    try:
        with urlopen(URL.replace("/chat", "/tags"), timeout=1) as response:
            return MODEL in [m["name"] for m in json.load(response)["models"]]
    except (OSError, KeyError, ValueError):
        return False


def chat(system, prompt, schema=None, temperature=0.3, turns=()):
    """turns: earlier (question, answer) pairs that show the model what a good answer looks like."""
    shown = [m for q, a in turns for m in ({"role": "user", "content": q}, {"role": "assistant", "content": a})]
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, *shown, {"role": "user", "content": prompt}],
        "stream": False,
        "think": False,
        "keep_alive": "30m",
        "options": {"temperature": temperature, "num_predict": 300},
    }
    if schema:
        body["format"] = schema
    request = Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=120) as response:
            return json.load(response)["message"]["content"].strip()
    except HTTPError as e:
        raise ModelError(f"Ollama returned an error ({e.code}). Is {MODEL} downloaded?")
    except (URLError, TimeoutError):
        raise ModelError("Could not reach Ollama. Is it running?")
    except (KeyError, ValueError):
        raise ModelError("Ollama gave an answer that could not be read.")
