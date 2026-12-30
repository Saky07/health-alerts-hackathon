import io
import json
from urllib.error import URLError

import pytest

from health_alerts import model


def test_request_stays_on_this_computer_and_passes_the_answer_format(monkeypatch):
    sent = []

    def fake_open(request, timeout):
        sent.append(request)
        return io.BytesIO(json.dumps({"message": {"content": " Hi. "}}).encode())

    monkeypatch.setattr(model, "urlopen", fake_open)
    assert model.chat("system", "prompt", {"type": "object"}) == "Hi."
    body = json.loads(sent[0].data)
    assert sent[0].host == "127.0.0.1:11434"
    assert (body["model"], body["format"]) == (model.MODEL, {"type": "object"})


def test_ollama_being_off_gives_a_clear_error(monkeypatch):
    def refuse(request, timeout):
        raise URLError("refused")

    monkeypatch.setattr(model, "urlopen", refuse)
    with pytest.raises(model.ModelError, match="Is it running"):
        model.chat("system", "prompt")
