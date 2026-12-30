"""Fictional patient portal. Synthetic data only; not affiliated with any real laboratory."""
from functools import wraps

from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "local-practice-only"

PASSWORD = "demo-only-pass"
PATIENTS = {"demo_patient_a": "Alex Demo", "demo_patient_b": "Blair Sample"}
LAB_TESTS = ["Complete Blood Count", "Lipid Panel", "Vitamin D"]
REPORTS = {
    101: {"owner": "demo_patient_a", "test": "Lipid Panel", "result": "FICTIONAL-A-180"},
    202: {"owner": "demo_patient_b", "test": "Vitamin D", "result": "FICTIONAL-B-35"},
}
appointments = []


def reset():
    appointments.clear()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("user") not in PATIENTS:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def own_appointment(appt_id):
    for a in appointments:
        if a["id"] == appt_id and a["owner"] == session["user"]:
            return a
    abort(404)


def own_report(report_id):
    report = REPORTS.get(report_id)
    if not report or report["owner"] != session["user"]:
        abort(404)      # same answer for "missing" and "not yours", so nothing leaks
    return report


@app.context_processor
def patient():
    return {"patient": PATIENTS.get(session.get("user"))}


@app.route("/")
def home():
    return redirect(url_for("dashboard"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username")
        if user in PATIENTS and request.form.get("password") == PASSWORD:
            session["user"] = user
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password")
    return render_template("login.html")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/dashboard")
@login_required
def dashboard():
    mine = [a for a in appointments if a["owner"] == session["user"]]
    return render_template("dashboard.html", appointments=mine, lab_tests=LAB_TESTS)


@app.post("/appointments")
@login_required
def book():
    f = request.form
    if not f.get("date") or not f.get("time") or f.get("test") not in LAB_TESTS:
        flash("Choose a date, a time and a test")
    else:
        appointments.append({"id": len(appointments) + 1, "owner": session["user"], "test": f["test"],
                             "date": f["date"], "time": f["time"], "status": "Booked"})
        flash(f"Booked: {f['test']} on {f['date']} at {f['time']}")
    return redirect(url_for("dashboard"))


@app.post("/appointments/<int:appt_id>/cancel")
@login_required
def cancel(appt_id):
    own_appointment(appt_id)["status"] = "Cancelled"
    flash("Appointment cancelled")
    return redirect(url_for("dashboard"))


@app.route("/appointments/<int:appt_id>/reschedule", methods=["GET", "POST"])
@login_required
def reschedule(appt_id):
    a = own_appointment(appt_id)
    if a["status"] != "Booked":
        abort(409)
    if request.method == "POST":
        if request.form.get("date") and request.form.get("time"):
            a.update(date=request.form["date"], time=request.form["time"])
            flash(f"Rescheduled to {a['date']} at {a['time']}")
            return redirect(url_for("dashboard"))
        flash("Choose a date and a time")
    return render_template("reschedule.html", a=a)


@app.get("/results")
@login_required
def results():
    mine = {i: r for i, r in REPORTS.items() if r["owner"] == session["user"]}
    return render_template("results.html", reports=mine)


@app.get("/results/<int:report_id>")
@login_required
def report(report_id):
    return render_template("report.html", id=report_id, r=own_report(report_id))


@app.get("/results/<int:report_id>/pdf")
@login_required
def report_pdf(report_id):
    r = own_report(report_id)
    text = f"SYNTHETIC REPORT {report_id} | {PATIENTS[r['owner']]} | {r['test']} | {r['result']}"
    return Response(make_pdf(text), mimetype="application/pdf",
                    headers={"Content-Disposition": f"attachment; filename=report-{report_id}.pdf"})


def make_pdf(text):
    """Smallest valid one-line PDF, so the project needs no PDF library."""
    stream = f"BT /F1 12 Tf 50 750 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R"
        b" /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for n, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (n, obj)
    xref = len(out)
    out += b"xref\n0 6\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref


if __name__ == "__main__":
    app.run(port=5051)
