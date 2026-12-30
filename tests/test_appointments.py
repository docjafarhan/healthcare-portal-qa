import pytest
from playwright.sync_api import expect


def book(page, test="Lipid Panel", date="2027-03-15", time="09:30"):
    page.get_by_label("Lab test").select_option(test)
    page.get_by_label("Date").fill(date)
    page.get_by_label("Time").fill(time)
    page.get_by_role("button", name="Book").click()


def test_t03_book_appointment(page, sign_in):
    sign_in()
    book(page)
    expect(page.get_by_role("status")).to_have_text("Booked: Lipid Panel on 2027-03-15 at 09:30")
    row = page.get_by_role("table", name="Appointments").get_by_role("row").filter(has_text="Lipid Panel")
    expect(row).to_contain_text("Booked")


def test_t04_cancel_appointment(page, sign_in):
    sign_in()
    book(page)
    row = page.get_by_role("table", name="Appointments").get_by_role("row").filter(has_text="Lipid Panel")
    row.get_by_role("button", name="Cancel").click()
    expect(row).to_contain_text("Cancelled")


def test_t05_reschedule_appointment(page, sign_in):
    sign_in()
    book(page)
    row = page.get_by_role("table", name="Appointments").get_by_role("row").filter(has_text="Lipid Panel")
    row.get_by_role("link", name="Reschedule").click()
    expect(page.get_by_role("heading", name="Reschedule Lipid Panel")).to_be_visible()
    page.get_by_label("Date").fill("2027-04-02")
    page.get_by_label("Time").fill("14:00")
    page.get_by_role("button", name="Save new time").click()
    expect(row).to_contain_text("2027-04-02")
    expect(row).to_contain_text("14:00")
    expect(row).not_to_contain_text("09:30")