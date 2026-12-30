"""Starts the app once on a free port and resets its data before every test."""
import threading

import pytest
from werkzeug.serving import make_server

import app as portal


@pytest.fixture(scope="session")
def base_url():
    server = make_server("127.0.0.1", 0, portal.app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(autouse=True)
def clean_data():
    portal.reset()


@pytest.fixture
def sign_in(page):
    """Call sign_in() for patient A, or sign_in("demo_patient_b")."""
    def _sign_in(username="demo_patient_a", password="demo-only-pass"):
        page.goto("/login")
        page.get_by_label("Username").fill(username)
        page.get_by_label("Password").fill(password)
        page.get_by_role("button", name="Sign in").click()
    return _sign_in
