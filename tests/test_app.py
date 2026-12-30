import html
import io
import re
import threading
import time

import openpyxl
import pytest

import app as web
from health_alerts import mailer, model, second_look, writer
from health_alerts.second_look import Reading


@pytest.fixture
def client(monkeypatch):
    web.state.update(data=None, rules=None, file="", sent={}, readings={}, reviewed={},
                     status={}, log=[], guide=0, who="Nurse A")
    client = web.app.test_client()
    client.outbox = []
    monkeypatch.setattr(mailer, "send", client.outbox.append)
    monkeypatch.setattr(mailer, "ready", lambda: True)
    monkeypatch.setattr(model, "ready", lambda: True)
    monkeypatch.setattr(writer, "write", lambda r: writer.Summary(writer.plain_summary(r), "plain"))
    with open("data/check-ins.xlsx", "rb") as f:
        client.post("/load", data={"file": (f, "check-ins.xlsx")})
    return client


def site(client):
    """All four tabs, as one text."""
    return "".join(client.get(p, follow_redirects=True).text for p in ("/", "/alerts", "/second-look", "/history"))


def test_page_lists_all_ten_patients(client):
    page = site(client)
    assert all(f"P{n:03}" in page for n in range(1, 11))
    assert "Write and send 8 emails" in page and mailer.DISCLAIMER in page


def test_sending_twice_sends_once(client):
    client.post("/send")
    client.post("/send")
    assert len(client.outbox) == 8


def test_changing_a_level_changes_who_gets_an_alert(client):
    client.post("/levels", data={"pain": "2", "mood": "2", "sleep": "2.5"})
    assert "Write and send 13 emails" in site(client)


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
    client.post("/second-look")
    page = site(client)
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
    assert "Read 1 symptom note" in site(client)


def test_when_the_ai_is_off_the_page_says_not_read(client, monkeypatch):
    calls = []
    off = Reading("unread", error="Could not reach Ollama. Is it running?")
    monkeypatch.setattr(second_look, "read", lambda s, p: calls.append(s) or off)
    client.post("/second-look")
    page = client.get("/second-look").text
    assert "Could not reach Ollama" in page and "not read yet" in page
    assert "Nothing to review" not in page
    assert len(calls) == 1


@pytest.mark.parametrize("bad", ["nan", "inf", "-1", "", "0", "1_0", "x" * 6000])
def test_a_level_that_would_switch_an_alert_off_is_refused(client, bad):
    page = client.post("/levels", data={"pain": bad, "mood": "2", "sleep": "2.5"},
                       follow_redirects=True).text
    assert "6 of 10 patients need an email" in page and "must be numbers above 0" in page


def test_page_says_when_a_patient_cannot_be_checked(client):
    with open("data/new-patients.xlsx", "rb") as f:
        client.post("/load", data={"file": (f, "new-patients.xlsx")})
    assert "Can't check" in site(client).replace("&#39;", "'")


def order(client):
    return re.findall(r'<td><a href="/patient/(\w+)"', site(client))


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
    assert "Write and send 8 emails" in site(client)


def test_a_person_can_dismiss_a_review_and_nothing_is_sent(client, monkeypatch):
    flagged(client, monkeypatch)
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "dismiss"})
    page = site(client)
    assert client.outbox == [] and 'value="dismiss"' not in page and "not an emergency" in page


def test_nobody_can_email_a_check_in_the_ai_did_not_flag(client):
    client.post("/review", data={"patient": "P002", "date": "2026-12-01", "decision": "email"})
    assert client.outbox == []


def test_a_file_that_is_not_excel_gets_a_plain_message(client):
    data = {"file": (io.BytesIO(b"hello"), "notes.xlsx")}
    assert "not an Excel" in client.post("/load", data=data, follow_redirects=True).text


def test_patient_page_draws_a_chart_with_the_usual_level(client):
    page = client.get("/patient/P005").text
    assert page.count("<svg") == 1 and "usual 7.3" in page and "email at 2 or less" in page


def test_first_screen_explains_the_tool_and_offers_the_sample_file(client):
    web.state.update(data=None)
    page = site(client)
    assert "How it works" in page and "Use the sample file" in page


def test_sample_file_loads_with_one_click(client):
    web.state.update(data=None)
    assert "10 patients, 69 check-ins" in client.post("/load-sample", follow_redirects=True).text


def test_page_says_when_the_ai_or_inbox_is_off(client, monkeypatch):
    page = site(client)
    assert "AI ready" in page and "Test inbox ready" in page
    monkeypatch.setattr(model, "ready", lambda: False)
    monkeypatch.setattr(mailer, "ready", lambda: False)
    page = site(client)
    assert "AI is off" in page and "Test inbox is off" in page


def test_page_states_the_alert_rules_in_use(client):
    assert "pain is 3 or more above usual" in site(client)
    page = client.post("/levels", data={"pain": "2", "mood": "2", "sleep": "2.5"}, follow_redirects=True).text
    assert "pain is 2 or more above usual" in page and "Changed from the file" in page


def test_page_shows_what_was_written_and_how_it_was_checked(client, monkeypatch):
    tries = [{"text": "Pain is 9.", "problems": ["9 is not one of the pain numbers"]},
             {"text": "Good text.", "problems": []}]
    monkeypatch.setattr(writer, "write", lambda r: writer.Summary("Good text.", "ai", tries))
    client.post("/send")
    page = site(client)
    assert page.count("Good text.") == 8 and "Passed the checks" in page
    assert "Pain is 9." in page and "9 is not one of the pain numbers" in page


@pytest.mark.parametrize("path,data,place", [
    ("/levels", {"pain": "2", "mood": "2", "sleep": "2.5"}, "/"),
    ("/second-look", {}, "/second-look"), ("/send", {}, "/alerts"),
])
def test_page_stays_where_the_person_was_working(client, monkeypatch, path, data, place):
    monkeypatch.setattr(second_look, "read", fake_read)
    assert client.post(path, data=data).location.endswith(place)


def test_dates_are_easy_to_read(client):
    page = site(client)
    assert "Dec 5" in page and "2026-12-05:" not in page


def test_the_words_the_ai_relied_on_are_highlighted_and_safe(client, monkeypatch):
    note = "<b>Knee ok</b> but passed out"
    monkeypatch.setattr(second_look, "read", lambda s, p: Reading("review", "fainted", "passed out")
                        if s == note else Reading("clear"))
    client.post("/patient/P001/check-in", data={"date": "2026-12-08", "pain": "1", "mood": "4",
                                                "sleep": "7", "symptoms": note})
    page = client.post("/second-look", follow_redirects=True).text
    assert "<mark>passed out</mark>" in page and "<b>Knee ok" not in page


def test_a_flag_without_matching_words_says_so(client, monkeypatch):
    flagged(client, monkeypatch)
    assert "did not match the note" in site(client)


def test_patient_page_shows_the_evidence_for_each_alert(client):
    page = html.unescape(client.get("/patient/P005").text)
    assert "(4 + 4 + 4) \u00f7 3 = 4" in page and "Mood is 2 or more below usual" in page


def test_a_blank_answer_never_looks_reassuring(client):
    client.post("/patient/P001/check-in", data={"date": "2026-12-08", "pain": "", "mood": "4",
                                                "sleep": "7", "symptoms": ""})
    page = client.get("/patient/P001").text
    assert "Not fully checked" in page
    home = site(client)
    assert "Dec 8: pain not answered" in home


def test_email_says_which_rule_was_met(client):
    client.post("/send")
    text = next(m for m in client.outbox if "P005, check-in 2026-12-05" in m["Subject"]).get_body(("plain",)).get_content()
    assert "Mood is 2 or more below usual" in text


def queue(page):
    return re.findall(r'<details class="item[^>]*data-id="([^"]+)"', page)


P005 = {"patient": "P005", "date": "2026-12-05"}


def test_queue_puts_emergencies_then_several_signs_first(client):
    items = queue(site(client))
    assert len(items) == 8 and items[:2] == ["P010 2026-12-02", "P005 2026-12-05"]


def test_reviewing_an_alert_records_who_and_when_and_moves_it_down(client):
    assert "8 need attention" in site(client)
    client.post("/status", data={**P005, "status": "reviewed", "who": "Nurse B"})
    page = site(client)
    assert "7 need attention" in page and queue(page)[-1] == "P005 2026-12-05"
    assert re.search(r"Reviewed by Nurse B at \d\d:\d\d", page)


def test_alert_can_be_escalated_and_reopened(client):
    client.post("/status", data={**P005, "status": "escalated", "who": "Nurse A"})
    assert "Escalated by Nurse A" in site(client)
    client.post("/status", data={**P005, "status": "new", "who": "Nurse A"})
    assert "8 need attention" in site(client)


def test_made_up_statuses_people_and_alerts_are_ignored(client):
    client.post("/status", data={**P005, "status": "deleted", "who": "Nurse A"})
    client.post("/status", data={**P005, "status": "reviewed", "who": "<script>"})
    client.post("/status", data={"patient": "P001", "date": "2026-12-05", "status": "reviewed", "who": "Nurse A"})
    assert "8 need attention" in site(client)


@pytest.mark.parametrize("query,expected", [
    ("urgency=emergency", 1), ("urgency=several", 1), ("patient=P003", 2), ("date=2026-12-06", 4),
    ("patient=P003&date=2026-12-06", 1), ("status=reviewed", 0), ("status=new", 8), ("urgency=nonsense", 8),
])
def test_filters_narrow_the_queue(client, query, expected):
    page = client.get("/alerts?" + query).text
    assert len(queue(page)) == expected
    assert ("No alerts match" in page) == (expected == 0)


def test_filters_stay_on_after_a_review(client):
    r = client.post("/status", data={**P005, "status": "reviewed", "who": "Nurse A"},
                    headers={"Referer": "http://127.0.0.1:5005/alerts?patient=P005&bad=1"})
    assert r.location.endswith("/alerts?patient=P005")


def test_note_is_beside_the_summary_and_the_rule_is_named_as_the_decider(client):
    page = client.get("/alerts?patient=P005").text
    assert "Feel low, not eating much" in page and "Not written yet" in page
    assert "Decided by fixed rules, not AI" in page
    client.post("/send")
    assert "Plain summary, no AI" in client.get("/alerts?patient=P005").text


def test_ai_flag_decision_records_who_and_when(client, monkeypatch):
    flagged(client, monkeypatch)
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "dismiss", "who": "Doctor A"})
    assert re.search(r"Marked as not an emergency by Doctor A at \d\d:\d\d", site(client))


def test_history_records_what_happened_in_order(client, monkeypatch):
    client.post("/load", data={"file": (io.BytesIO(b"x"), "bad.xlsx")})
    client.post("/levels", data={"pain": "2", "mood": "2", "sleep": "2.5"})
    flagged(client, monkeypatch)
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "email", "who": "Nurse B"})
    client.post("/send")
    client.post("/status", data={**P005, "status": "reviewed", "who": "Nurse A"})
    log = [e["text"] for e in web.state["log"]]
    expected = ["Loaded check-ins.xlsx", "Refused bad.xlsx", "pain 3 to 2", "Added a check-in for P001",
                "AI read", "P001, Dec 8: emailed", "Sent 13 alert emails", "P005, Dec 5: marked reviewed"]
    assert len(log) == len(expected) and all(e in t for e, t in zip(expected, log))
    assert "Sent 13 alert emails" in client.get("/history").text


def test_guided_example_walks_through_four_steps(client):
    r = client.post("/guide", data={"go": "start"})
    assert r.location.endswith("/patient/P001")
    page = client.get(r.location).text
    assert "Step 1 of 4" in page and "All patients are made up" in page
    places = [client.post("/guide", data={"go": "next"}).location for _ in range(3)]
    assert [p.split("5005")[-1] for p in places] == ["/patient/P005", "/second-look", "/second-look"]
    assert "Step 4 of 4" in site(client)
    assert "passed out" in client.get("/patient/P002").text.lower()
    client.post("/guide", data={"go": "next"})
    assert "of 4" not in site(client)


def test_each_tab_does_one_job(client):
    patients, alerts = client.get("/").text, client.get("/alerts").text
    assert "patients need an email" in patients and "Mark reviewed" not in patients
    assert "Mark reviewed" in alerts and "Try different alert levels" not in alerts
    assert 'aria-current="page"' in patients


def test_tabs_lead_back_to_the_start_until_a_file_is_loaded(client):
    web.state.update(data=None)
    for path in ("/alerts", "/second-look", "/patient/P001"):
        assert client.get(path).location == "/"


def test_email_button_also_names_how_many_are_left(client):
    client.post("/send")
    assert "All 8 alerts emailed" in client.get("/").text


def test_a_note_the_ai_could_not_make_out_is_shown_and_can_be_emailed(client, monkeypatch):
    monkeypatch.setattr(second_look, "read", lambda s, p: Reading("review") if s == "Passed out" else Reading("clear"))
    passed_out(client)
    client.post("/second-look")
    assert "could not tell what this means" in client.get("/second-look").text
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "email"})
    text = client.outbox[0].get_body(("plain",)).get_content()
    assert "could not tell what this means" in text and '""' not in text


def test_second_look_says_what_it_does_not_look_for(client):
    assert "does not look for other emergencies" in client.get("/second-look").text


def test_changing_levels_before_a_file_is_loaded_does_not_crash(client):
    web.state.update(data=None, rules=None)
    assert client.post("/levels", data={"pain": "2", "mood": "2", "sleep": "2.5"}).status_code == 302


def test_level_boxes_show_the_exact_level(client):
    client.post("/levels", data={"pain": "2.125", "mood": "2", "sleep": "2.5"})
    assert 'value="2.125"' in client.get("/").text


@pytest.mark.parametrize("odd", ["P/01", "P\n01", "<script>zq7()</script>", "P 01?x=1#y"])
def test_odd_patient_ids_still_open_and_send(client, odd):
    book = openpyxl.load_workbook("data/check-ins.xlsx")
    for tab in ("Patients", "Check-ins"):
        for row in book[tab].iter_rows(min_row=2):
            if row[0].value == "P003":
                row[0].value = odd
    out = io.BytesIO()
    book.save(out)
    out.seek(0)
    client.post("/load", data={"file": (out, "odd.xlsx")})
    links = [html.unescape(l) for l in re.findall(r'<td><a href="([^"]+)"', client.get("/").text)]
    assert all(client.get(l).status_code == 200 and "Every check-in" in client.get(l).text for l in links)
    client.post("/send")
    assert len(client.outbox) == 8 and "<script>zq7" not in site(client)


def test_a_long_wrong_answer_still_gets_a_message(client):
    form = {"date": "2026-12-08", "pain": "x" * 6000, "mood": "4", "sleep": "7", "symptoms": ""}
    assert "Check-in not added" in client.post("/patient/P001/check-in", data=form, follow_redirects=True).text


def test_pressing_send_in_two_windows_sends_each_alert_once(client, monkeypatch):
    def slow(result):
        time.sleep(0.02)
        return writer.Summary("Text", "plain")

    monkeypatch.setattr(writer, "write", slow)
    windows = [threading.Thread(target=lambda: web.app.test_client().post("/send")) for _ in range(2)]
    for w in windows:
        w.start()
    for w in windows:
        w.join()
    assert len(client.outbox) == 8


def test_first_screen_explains_itself_with_a_real_example(client):
    web.state.update(data=None)
    page = client.get("/").text
    assert "email at 5 or more" in page and "Swelling and throbbing in left leg" in page


def test_patients_are_grouped_under_plain_headings(client):
    page = client.get("/").text
    places = [page.index(t) for t in ("Look at these first", "P010", "Worse than usual", "P005", "No email needed", "P001")]
    assert places == sorted(places)
    assert "Mood 2, usually 4. Slept 4.5 hours, usually 7.3, twice in a row" in page


def test_every_page_leads_to_the_next_one(client, monkeypatch):
    monkeypatch.setattr(second_look, "read", fake_read)
    assert 'class="go" href="/second-look"' in client.get("/").text
    client.post("/second-look")
    assert 'href="/alerts">Go to emails' in client.get("/").text and 'href="/alerts">Go to emails' in client.get("/second-look").text


def test_headline_changes_once_the_emails_are_sent(client):
    client.post("/send")
    page = client.get("/").text
    assert "Emails sent about 6 of 10 patients" in page and "need an email</h1>" not in page


def test_second_look_always_says_it_can_miss_things(client, monkeypatch):
    assert "can miss emergencies" in client.get("/second-look").text
    flagged(client, monkeypatch)
    assert "can miss emergencies" in client.get("/second-look").text


def test_reviewer_names_are_labelled_as_made_up(client):
    client.post("/status", data={**P005, "status": "reviewed", "who": "Nurse B"})
    assert "made-up names" in client.get("/alerts").text and "made-up names" in client.get("/history").text


def test_reading_notes_in_two_windows_reads_each_note_once(client, monkeypatch):
    seen = []

    def slow(text, phrases):
        time.sleep(0.005)
        seen.append(text)
        return Reading("clear")

    monkeypatch.setattr(second_look, "read", slow)
    windows = [threading.Thread(target=lambda: web.app.test_client().post("/second-look")) for _ in range(2)]
    for w in windows:
        w.start()
    for w in windows:
        w.join()
    assert len(seen) == len(set(seen)) == 20


def group_of(page, patient):
    """The heading a patient is listed under."""
    row = page.index(f'<a href="/patient/{patient}">')
    return re.findall(r"<h2>(.*?)</h2>", page[:row])[-1]


def test_a_flagged_patient_is_never_shown_as_needing_nothing(client, monkeypatch):
    flagged(client, monkeypatch)
    page = client.get("/patient/P001").text
    assert "No email needed" not in page and "AI flagged a note" in page
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "email", "who": "Nurse B"})
    page, home = client.get("/patient/P001").text, client.get("/").text
    assert "Emailed to the care team by Nurse B" in page and "No email needed" not in page
    assert "Emailed to the care team by Nurse B" in home and group_of(home, "P001") != "No email needed"


def test_a_dismissed_flag_goes_back_to_no_email_needed(client, monkeypatch):
    flagged(client, monkeypatch)
    client.post("/review", data={"patient": "P001", "date": "2026-12-08", "decision": "dismiss", "who": "Nurse B"})
    assert group_of(client.get("/").text, "P001") == "No email needed"


def test_patients_who_cannot_be_checked_have_their_own_heading(client):
    with open("data/new-patients.xlsx", "rb") as f:
        client.post("/load", data={"file": (f, "new-patients.xlsx")})
    page = html.unescape(client.get("/").text)
    assert group_of(page, "S11") == group_of(page, "S10") == "Can't be checked yet"
    assert "No email needed" not in client.get("/patient/S11").text


def test_escalate_says_it_contacts_nobody(client):
    client.post("/send")
    assert "It does not contact anyone" in client.get("/alerts").text


def test_with_ai_off_the_next_step_is_the_emails(client, monkeypatch):
    monkeypatch.setattr(model, "ready", lambda: False)
    page = client.get("/").text
    assert 'class="go" href="/alerts"' in page and 'class="go" href="/second-look"' not in page


def test_changing_levels_later_does_not_rewrite_what_was_sent(client):
    client.post("/send")
    client.post("/levels", data={"pain": "100", "mood": "100", "sleep": "100"})
    assert "Emails sent about 6 of 10 patients" in client.get("/").text


def test_one_email_is_not_called_emails(client):
    client.post("/levels", data={"pain": "100", "mood": "100", "sleep": "100"})
    client.post("/send")
    page = client.get("/alerts").text
    assert "1 email sent" in page and "All 1" not in site(client)
    client.post("/status", data={"patient": "P010", "date": "2026-12-02", "status": "reviewed", "who": "Nurse A"})
    assert "Nothing needs attention" in client.get("/alerts").text
