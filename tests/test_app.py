import pytest

import app as web
from health_alerts import mailer, writer


@pytest.fixture
def client(monkeypatch):
    web.state.update(data=None, rules=None, file="", sent={})
    client = web.app.test_client()
    client.outbox = []
    monkeypatch.setattr(mailer, "send", client.outbox.append)
    monkeypatch.setattr(writer, "write", lambda r: writer.Summary(writer.plain_summary(r), "plain"))
    with open("data/check-ins.xlsx", "rb") as f:
        client.post("/load", data={"file": (f, "check-ins.xlsx")})
    return client


def test_page_lists_all_ten_patients(client):
    page = client.get("/").text
    assert all(f"P{n:03}" in page for n in range(1, 11))
    assert "Write and send 8 emails" in page and mailer.DISCLAIMER in page


def test_sending_twice_sends_once(client):
    client.post("/send")
    client.post("/send")
    assert len(client.outbox) == 8


def test_changing_a_level_changes_who_gets_an_alert(client):
    client.post("/levels", data={"pain": "2", "mood": "2", "sleep": "2.5"})
    assert "Write and send 13 emails" in client.get("/").text


def test_new_emergency_check_in_with_a_missing_answer(client):
    form = {"date": "2026-12-08", "pain": "", "mood": "4", "sleep": "7", "symptoms": "Chest pain"}
    page = client.post("/patient/P001/check-in", data=form, follow_redirects=True).text
    assert "EMERGENCY WORD" in page and "no answer" in page


def test_impossible_answer_is_refused(client):
    form = {"date": "2026-12-08", "pain": "12", "mood": "4", "sleep": "7", "symptoms": ""}
    page = client.post("/patient/P001/check-in", data=form, follow_redirects=True).text
    assert "pain must be from 0 to 10" in page


def test_wrong_file_is_refused(client):
    import io
    page = client.post("/load", data={"file": (io.BytesIO(b"x"), "x.xlsx")}, follow_redirects=True).text
    assert "Could not load that file" in page
