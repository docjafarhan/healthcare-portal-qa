# Healthcare Portal Test Automation

Automated browser tests for a fictional patient portal, written in Python with Playwright and Pytest.
They cover sign-in, appointments, lab reports and keeping one patient's records private from another.

> The portal and all patient data are made up. This project is not connected to any real laboratory, clinic or patient.

![Patient dashboard with a booked appointment](docs/app.png)

## Results

9 of 9 tests pass in Chromium (December 30, 2026).

| ID | Test | What it confirms | Result |
|---|---|---|---|
| T01 | Valid login | The dashboard opens for the right patient | Pass |
| T02 | Wrong password | An error appears and the dashboard stays locked | Pass |
| T03 | Book an appointment | The confirmation shows the chosen test, date and time | Pass |
| T04 | Cancel an appointment | The status changes to Cancelled | Pass |
| T05 | Reschedule an appointment | The new date and time appear, and the old time is gone | Pass |
| T06 | View a lab report | The right patient and result appear | Pass |
| T07 | Download a lab report | The file is a real PDF with the expected name | Pass |
| T08 | Patient separation | Another patient's page and PDF are refused with a 404 | Pass |
| T09 | Logout | The dashboard cannot be reopened by its address | Pass |

T08 matters most. It signs in as one patient and requests another patient's report by its direct address.
It also confirms the patient can still open their own report, so a portal that refused everyone would not pass.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
pytest -v
```

The tests start the portal themselves. To watch them in a browser, run `pytest -v --headed --slowmo 500`.

To open the portal yourself, run `python app.py` and go to http://127.0.0.1:5051.
Sign in as `demo_patient_a` with the password `demo-only-pass`.

## Files

| Path | Contents |
|---|---|
| `app.py`, `templates/` | The fictional portal, built with Flask |
| `tests/` | The nine tests |
| `conftest.py` | Starts the portal and clears bookings before each test |
| `.github/workflows/tests.yml` | Runs the tests on GitHub after each change |

## About this project

I completed this as guided training in test automation. The portal, the test setup and tests T01, T02, T03 and T06
were prepared with an AI assistant (Claude). I completed T04, T05, T07, T08 and T09 with step-by-step guidance.

Next step: run the same tests in Firefox and WebKit.

Jafar Al Sharab (Doc J)
