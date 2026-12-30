import io
import re

import pytest

import app as web
from health_alerts import mailer, second_look, writer
from health_alerts.second_look import Reading


@pytest.fixture
def client(monkeypatch):
    web.state.update(data=None, rules=None, file="", sent={}, readings={}, reviewed={})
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


def passed_out(client):
    form = {"date": "2026-12-08", "pain": "1", "mood": "4", "sleep": "7", "symptoms": "Passed out"}
    client.post("/patient/P001/check-in", data=form)


def fake_read(symptoms, phrases):
    return Reading("review", "fainted") if symptoms == "Passed out" else Reading("clear")


def test_second_look_asks_a_person_to_review_but_sends_no_email(client, monkeypatch):
    monkeypatch.setattr(second_look, "read", fake_read)
    passed_out(client)
    page = client.post("/second-look", follow_redirects=True).text
    assert "Please review" in page and "Passed out" in page
    assert "Write and send 8 emails" in page


def test_second_look_skips_what_the_rules_already_caught(client, monkeypatch):
    seen = []
    monkeypatch.setattr(second_look, "read", lambda s, p: seen.append(s) or Reading("clear"))
    client.post("/second-look")
    assert "Stiff knee" in seen and "Fainted in the kitchen this morning" not in seen
    assert len(seen) == len(set(seen))


def test_second_look_reads_each_text_only_once(client, monkeypatch):
    monkeypatch.setattr(second_look, "read", fake_read)
    client.post("/second-look")
    passed_out(client)
    assert "Read 1 symptom note" in client.get("/").text


def test_when_the_ai_is_off_the_page_says_not_read(client, monkeypatch):
    calls = []
    off = Reading("unread", error="Could not reach Ollama. Is it running?")
    monkeypatch.setattr(second_look, "read", lambda s, p: calls.append(s) or off)
    page = client.post("/second-look", follow_redirects=True).text
    assert "Could not reach Ollama" in page and "not read yet" in page
    assert "Nothing to review" not in page
    assert len(calls) == 1


@pytest.mark.parametrize("bad", ["nan", "inf", "-1", ""])
def test_a_level_that_would_switch_an_alert_off_is_refused(client, bad):
    page = client.post("/levels", data={"pain": bad, "mood": "2", "sleep": "2.5"},
                       follow_redirects=True).text
    assert "Write and send 8 emails" in page


def test_page_says_when_a_patient_cannot_be_checked(client):
    with open("data/new-patients.xlsx", "rb") as f:
        client.post("/load", data={"file": (f, "new-patients.xlsx")})
    assert "Can't check" in client.get("/").text.replace("&#39;", "'")


def order(client):
    return re.findall(r'<td><a href="/patient/(\w+)"', client.get("/").text)


def test_most_urgent_patients_come_first(client):
    assert order(client) == ["P010", "P005", "P003", "P007", "P008", "P009", "P004", "P001", "P002", "P006"]


def flagged(client, monkeypatch):
    monkeypatch.setattr(second_look, "read", fake_read)
    passed_out(client)
    client.post("/second-look")


def test_flagged_patient_comes_right_after_emergencies(client, monkeypatch):
    flagged(client, monkeypatch)
    assert order(client)[:2] == ["P010", "P001"]


def test_a_person_can_approve_a_review_and_it_is_emailed_once(client, monkeypatch):
    flagged(client, monkeypatch)
    choice = {"patient": "P001", "date": "2026-12-08", "decision": "email"}
    client.post("/review", data=choice)
    client.post("/review", data=choice)
    assert [m["Subject"] for m in client.outbox] == ["[PLEASE REVIEW] P001, check-in 2026-12-08"]
    text = client.outbox[0].get_body(("plain",)).get_content()
    assert "Passed out" in text and "approved by a person" in text and mailer.DISCLAIMER in text
    assert "Write and send 8 emails" in client.get("/").text


def test_a_person_can_dismiss_a_review_and_nothing_is_sent(client, monkeypatch):
    flagged(client, monkeypatch)
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "dismiss"})
    page = client.get("/").text
    assert client.outbox == [] and 'value="dismiss"' not in page and "not an emergency" in page


def test_nobody_can_email_a_check_in_the_ai_did_not_flag(client):
    client.post("/review", data={"patient": "P002", "date": "2026-12-01", "decision": "email"})
    assert client.outbox == []


def test_a_file_that_is_not_excel_gets_a_plain_message(client):
    data = {"file": (io.BytesIO(b"hello"), "notes.xlsx")}
    assert "not an Excel" in client.post("/load", data=data, follow_redirects=True).text


def test_patient_page_draws_a_chart_with_the_usual_level(client):
    page = client.get("/patient/P005").text
    assert page.count("<svg") == 3 and "usual 7.3" in page
