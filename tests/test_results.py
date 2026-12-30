from pathlib import Path

import pytest
from playwright.sync_api import expect


def test_t06_view_report(page, sign_in):
    sign_in()
    page.get_by_role("link", name="Lab results").click()
    page.get_by_role("link", name="Lipid Panel report").click()
    expect(page.get_by_text("Patient: Alex Demo")).to_be_visible()
    expect(page.get_by_text("FICTIONAL-A-180")).to_be_visible()


def test_t07_download_report(page, sign_in):
    sign_in()
    expect(page.get_by_role("heading", name="Patient dashboard")).to_be_visible()
    page.goto("/results/101")
    with page.expect_download() as info:
        page.get_by_role("link", name="Download PDF").click()
    assert Path(info.value.path()).read_bytes().startswith(b"%PDF-")
    assert info.value.suggested_filename == "report-101.pdf"

def test_t08_patient_separation(page, sign_in):
    sign_in("demo_patient_a")
    expect(page.get_by_role("heading", name="Patient dashboard")).to_be_visible()

    own_report = page.goto("/results/101")
    assert own_report.status == 200

    other_report = page.goto("/results/202")
    assert other_report.status == 404
    expect(page.get_by_text("FICTIONAL-B-35")).to_have_count(0)
    assert page.request.get("/results/202/pdf").status == 404
  
def test_t09_logout(page, sign_in):
    sign_in()
    page.get_by_role("button", name="Sign out").click()
    expect(page.get_by_role("heading", name="Patient sign in")).to_be_visible()
    page.goto("/dashboard")
    expect(page.get_by_role("heading", name="Patient sign in")).to_be_visible()