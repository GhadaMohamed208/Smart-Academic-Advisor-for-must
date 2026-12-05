"""Web application tests using Streamlit's test harness."""
import pytest
from streamlit.testing.v1 import AppTest
from src.database.db import Database
from src.services.auth import Auth
from src.services.data_loader import ROOT, load_sample_students

STUDENT_PAGES = ["dashboard", "profile", "program_advisor", "course_catalog", "course_eligibility", "semester_planner",
                 "graduation_progress", "risk_analysis", "what_if", "assistant", "about"]
ADMIN_PAGES = ["accounts", "admin", "course_catalog", "about"]
PW = "a-long-app-password"

def script(name):
    import sys, importlib
    import streamlit as st
    sys.path.insert(0, st.session_state["root"])
    from src.ui import common
    importlib.import_module(f"src.ui.{name}").render(common.get_kb())

def open_page(name, uid="90000002", role="student"):
    at = AppTest.from_function(script, args=(name,), default_timeout=60)
    at.session_state["root"] = str(ROOT)
    if uid:
        at.session_state["user"] = {"role": role, "id": uid, "method": "local", "seen": 9e12}
    return at.run()

def app():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()

@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("ADVISOR_DB", str(tmp_path / "app.db"))
    monkeypatch.setenv("ADVISOR_ADMIN_PASSWORD", "s3cret-admin")
    for s in load_sample_students():
        Database().save(s)

def button(at, label):
    return next(b for b in at.button if b.label == label)

def field(at, label):
    return next(t for t in at.text_input if t.label == label)

def test_signed_out_shows_only_login():
    at = app()
    assert not at.exception and len(at.tabs) == 3 and not at.metric
    assert not at.warning or "SYNTHETIC" not in at.warning[0].value

def test_student_login_flow():
    code = Auth().issue_code("90000002")
    Auth().activate("90000002@must.edu.eg", code, PW)
    at = app()
    field(at, "University email").set_value("90000002@must.edu.eg")
    field(at, "Application password").set_value(PW)
    button(at, "Sign in").click().run()
    assert not at.exception and at.session_state["user"] == {**at.session_state["user"], "role": "student", "id": "90000002"}
    assert any("Welcome" in h.value for h in at.subheader)
    button(at, "Sign out").click().run()
    assert "user" not in at.session_state and len(at.tabs) == 3

def test_wrong_password():
    at = app()
    field(at, "University email").set_value("90000002@must.edu.eg")
    field(at, "Application password").set_value("nope")
    button(at, "Sign in").click().run()
    assert at.error and "user" not in at.session_state

def test_admin_login_flow():
    at = app()
    field(at, "Administrator username").set_value("admin")
    field(at, "Administrator password").set_value("s3cret-admin")
    button(at, "Administrator sign in").click().run()
    assert not at.exception and at.session_state["user"]["role"] == "admin" and at.title[0].value == "Student Accounts"

@pytest.mark.parametrize("name", STUDENT_PAGES)
@pytest.mark.parametrize("uid", ["90000001", "90000003", "90000004", "11111111"])
def test_student_pages_render(name, uid):
    assert not open_page(name, uid).exception

@pytest.mark.parametrize("name", ADMIN_PAGES)
def test_admin_pages_render(name):
    assert not open_page(name, "admin", "admin").exception

@pytest.mark.parametrize("name", ["accounts", "admin"])
@pytest.mark.parametrize("uid", ["90000002", None])
def test_students_cannot_reach_admin_pages(name, uid):
    at = open_page(name, uid)
    assert any("permission" in e.value for e in at.error) and not at.tabs

def test_admin_creates_account():
    at = open_page("accounts", "admin", "admin")
    field(at, "University ID (8 digits)").set_value("55556666")
    button(at, "Create account / reset password").click().run()
    assert at.code and Auth().exists("55556666")

def test_student_creates_own_profile():
    at = open_page("profile", "11111111")
    field(at, "Name").set_value("Test Person")
    button(at, "Save profile").click().run()
    assert not at.exception and Database().get("11111111")["name"] == "Test Person"

def test_invalid_gpa_rejected():
    at = open_page("profile")
    next(t for t in at.text_input if t.label.startswith("GPA")).set_value("abc")
    button(at, "Save profile").click().run()
    assert at.error and Database().get("90000002")["gpa"] == 3.1

def test_buttons():
    at = open_page("program_advisor")
    button(at, "Get recommendation").click().run()
    assert not at.exception and (at.success or at.warning)
    at = open_page("what_if")
    button(at, "Run simulation").click().run()
    assert not at.exception
    at = open_page("assistant")
    at.chat_input[0].set_value("What are the graduation requirements for AI?").run()
    assert not at.exception and any("140" in m.value for m in at.markdown)
    at = open_page("semester_planner")
    at.checkbox[0].check().run()
    assert not at.exception and at.success
    at = open_page("about")
    if any(b.label == "Run both engines" for b in at.button):
        button(at, "Run both engines").click().run()
    assert not at.exception

def test_admin_rejects_duplicate_new_code():
    at = open_page("admin", "admin", "admin")
    field(at, "Code").set_value("CS.101")
    button(at, "Add to draft").click().run()
    assert any("already exists" in e.value for e in at.error)
