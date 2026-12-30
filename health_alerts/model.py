"""Talks to the AI model that Ollama runs on this computer."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:11434/api/chat"  # Check-ins never leave this computer.
MODEL = os.environ.get("ALERTS_MODEL", "qwen3.5:9b")


class ModelError(Exception):
    """The model gave no usable answer. The message is safe to show on screen."""


def chat(system, prompt, schema=None, temperature=0.3):
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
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
