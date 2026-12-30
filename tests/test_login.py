from playwright.sync_api import expect


def test_t01_valid_login(page, sign_in):
    sign_in()
    expect(page.get_by_role("heading", name="Patient dashboard")).to_be_visible()
    expect(page.get_by_text("Welcome, Alex Demo")).to_be_visible()


def test_t02_invalid_password(page, sign_in):
    sign_in(password="wrong")
    expect(page.get_by_role("status")).to_have_text("Incorrect username or password")
    page.goto("/dashboard")
    expect(page.get_by_role("heading", name="Patient sign in")).to_be_visible()
