from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import json
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = "your_secret_key_change_this"

# ── Email config (use Gmail or any SMTP) ────
SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT     = 587
EMAIL_ADDRESS = "testsam360@gmail.com"
EMAIL_PASSWORD = "rddwmbynfcbgpywf"   # Gmail App Password
# ────────────────────────────────────────────

# ── DB connection ────────────────────────────
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="timetable_db",
        charset="utf8"
    )

# ── Send email helper ────────────────────────
def send_email(to, subject, message):
    try:
        msg = MIMEText(message)
        msg["Subject"] = subject
        msg["From"]    = EMAIL_ADDRESS
        msg["To"]      = to
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
            s.starttls()
            s.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            s.send_message(msg)
        return True
    except Exception as e:
        print("Email error:", e)
        return False

# ── Save email to notifications table ────────
def log_notification(cursor, sent_to, role, subject, message):
    cursor.execute(
        "INSERT INTO notifications (sent_to, role, subject, message) VALUES (%s, %s, %s, %s)",
        (sent_to, role, subject, message)
    )

# ════════════════════════════════════════════
#  HOME
# ════════════════════════════════════════════
@app.route("/")
def index():
    return render_template("index.html")

# ════════════════════════════════════════════
#  ADMIN
# ════════════════════════════════════════════
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admins WHERE username=%s", (request.form["username"],))
        admin = cursor.fetchone()
        db.close()
        if admin and check_password_hash(admin["password"], request.form["password"]):
            session["admin_id"] = admin["id"]
            return redirect(url_for("admin_dashboard"))
        flash("Wrong username or password", "error")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    return redirect(url_for("index"))

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) AS c FROM departments");  dept_count    = cursor.fetchone()["c"]
    cursor.execute("SELECT COUNT(*) AS c FROM staff");        staff_count   = cursor.fetchone()["c"]
    cursor.execute("SELECT COUNT(*) AS c FROM students");     student_count = cursor.fetchone()["c"]
    cursor.execute("SELECT COUNT(*) AS c FROM subjects");     subject_count = cursor.fetchone()["c"]
    db.close()
    stats = dict(departments=dept_count, staff=staff_count, students=student_count, subjects=subject_count)
    return render_template("admin_dashboard.html", stats=stats)

# ── Departments ──────────────────────────────
@app.route("/admin/departments")
def manage_departments():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    db.close()
    return render_template("departments.html", departments=departments)

@app.route("/admin/departments/add", methods=["POST"])
def add_department():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO departments (name) VALUES (%s)", (request.form["name"],))
        db.commit()
        flash("Department added!", "success")
    except:
        flash("Department already exists.", "error")
    db.close()
    return redirect(url_for("manage_departments"))

@app.route("/admin/departments/delete/<int:id>", methods=["POST"])
def delete_department(id):
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM departments WHERE id=%s", (id,))
    db.commit(); db.close()
    flash("Department deleted.", "success")
    return redirect(url_for("manage_departments"))

# ── Subjects ─────────────────────────────────
@app.route("/admin/subjects")
def manage_subjects():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT s.*, d.name AS dept_name FROM subjects s JOIN departments d ON s.department_id=d.id ORDER BY d.name, s.name")
    subjects = cursor.fetchall()
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    db.close()
    return render_template("subjects.html", subjects=subjects, departments=departments)

@app.route("/admin/subjects/add", methods=["POST"])
def add_subject():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor()
    cursor.execute("INSERT INTO subjects (name, subject_type, department_id) VALUES (%s, %s, %s)",
        (request.form["name"], request.form["subject_type"], request.form["department_id"]))
    db.commit(); db.close()
    flash("Subject added!", "success")
    return redirect(url_for("manage_subjects"))

@app.route("/admin/subjects/delete/<int:id>", methods=["POST"])
def delete_subject(id):
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM subjects WHERE id=%s", (id,))
    db.commit(); db.close()
    flash("Subject deleted.", "success")
    return redirect(url_for("manage_subjects"))

# ── Staff ─────────────────────────────────────
@app.route("/admin/staff")
def manage_staff():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT s.*, d.name AS dept_name FROM staff s JOIN departments d ON s.department_id=d.id ORDER BY s.name")
    staff_list = cursor.fetchall()
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    db.close()
    return render_template("staff_management.html", staff_list=staff_list, departments=departments)

@app.route("/admin/staff/add", methods=["POST"])
def add_staff():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    name     = request.form["name"]
    email    = request.form["email"]
    password = request.form["password"]
    dept_id  = request.form["department_id"]
    db = get_db(); cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("INSERT INTO staff (name, email, password, department_id) VALUES (%s,%s,%s,%s)",
            (name, email, generate_password_hash(password), dept_id))
        db.commit()
        # Send credentials via email
        msg = f"Hello {name},\n\nYour staff account has been created.\n\nLogin: {email}\nPassword: {password}\n\nPlease login at the staff portal."
        send_email(email, "Your Staff Login Credentials", msg)
        flash(f"Staff '{name}' added and credentials emailed!", "success")
    except Exception as e:
        flash("Email already exists.", "error")
    db.close()
    return redirect(url_for("manage_staff"))

@app.route("/admin/staff/delete/<int:id>", methods=["POST"])
def delete_staff(id):
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM staff WHERE id=%s", (id,))
    db.commit(); db.close()
    flash("Staff deleted.", "success")
    return redirect(url_for("manage_staff"))

# ── Theory Schedule ──────────────────────────
@app.route("/admin/theory", methods=["GET"])
def theory_schedule():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()

    # fetch all theory subjects
    cursor.execute("SELECT id, name, department_id FROM subjects WHERE subject_type='Theory'")
    subjects = cursor.fetchall()
    cursor.execute("SELECT s.id, s.name, s.department_id FROM staff s")
    staff_list = cursor.fetchall()

    # build timetable grid for selected dept
    selected_dept = request.args.get("dept_id")
    timetable_data = {}
    if selected_dept:
        cursor.execute("""
            SELECT tt.id, tt.day, tt.period, s.name AS subject, st.name AS staff
            FROM theory_timetable tt
            JOIN subjects s  ON tt.subject_id=s.id
            JOIN staff    st ON tt.staff_id=st.id
            WHERE tt.department_id=%s
        """, (selected_dept,))
        for row in cursor.fetchall():
            timetable_data.setdefault(row["day"], {})[row["period"]] = row
    db.close()
    return render_template("theory_schedule.html",
        departments=departments, subjects=subjects, staff_list=staff_list,
        timetable_data=timetable_data, selected_dept=selected_dept)

@app.route("/admin/theory/add", methods=["POST"])
def add_theory_slot():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    dept_id    = request.form["department_id"]
    day        = request.form["day"]
    period     = request.form["period"]
    subject_id = request.form["subject_id"]
    staff_id   = request.form["staff_id"]
    db = get_db(); cursor = db.cursor()
    try:
        # Save snapshot to history before adding
        _save_theory_history(cursor, dept_id)
        cursor.execute("""
            INSERT INTO theory_timetable (department_id, day, period, subject_id, staff_id)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE subject_id=%s, staff_id=%s
        """, (dept_id, day, period, subject_id, staff_id, subject_id, staff_id))
        db.commit()
        flash("Theory slot added!", "success")
    except Exception as e:
        flash(f"Error: {e}", "error")
    db.close()
    return redirect(url_for("theory_schedule", dept_id=dept_id))

@app.route("/admin/theory/delete/<int:id>", methods=["POST"])
def delete_theory_slot(id):
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT department_id FROM theory_timetable WHERE id=%s", (id,))
    row = cursor.fetchone()
    dept_id = row["department_id"] if row else None
    if dept_id:
        _save_theory_history(cursor, dept_id)
    cursor.execute("DELETE FROM theory_timetable WHERE id=%s", (id,))
    db.commit(); db.close()
    flash("Slot removed.", "success")
    return redirect(url_for("theory_schedule", dept_id=dept_id))

def _save_theory_history(cursor, dept_id):
    cursor.execute("""
        SELECT tt.day, tt.period, s.name AS subject, st.name AS staff
        FROM theory_timetable tt
        JOIN subjects s  ON tt.subject_id=s.id
        JOIN staff    st ON tt.staff_id=st.id
        WHERE tt.department_id=%s
    """, (dept_id,))
    snapshot = json.dumps(cursor.fetchall(), default=str)
    cursor.execute(
        "INSERT INTO timetable_history (department_id, timetable_type, snapshot) VALUES (%s,'Theory',%s)",
        (dept_id, snapshot)
    )

# ── Lab Schedule ──────────────────────────────
@app.route("/admin/lab", methods=["GET"])
def lab_schedule():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    cursor.execute("SELECT id, name, department_id FROM subjects WHERE subject_type='Lab'")
    subjects = cursor.fetchall()
    cursor.execute("SELECT id, name, department_id FROM staff")
    staff_list = cursor.fetchall()

    selected_dept = request.args.get("dept_id")
    lab_slots = []
    if selected_dept:
        cursor.execute("""
            SELECT lt.id, lt.day, lt.start_period, lt.end_period, lt.lab_room,
                   s.name AS subject, st.name AS staff
            FROM lab_timetable lt
            JOIN subjects s  ON lt.subject_id=s.id
            JOIN staff    st ON lt.staff_id=st.id
            WHERE lt.department_id=%s
            ORDER BY FIELD(lt.day,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'), lt.start_period
        """, (selected_dept,))
        lab_slots = cursor.fetchall()
    db.close()
    return render_template("lab_schedule.html",
        departments=departments, subjects=subjects, staff_list=staff_list,
        lab_slots=lab_slots, selected_dept=selected_dept)

@app.route("/admin/lab/add", methods=["POST"])
def add_lab_slot():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    dept_id      = request.form["department_id"]
    day          = request.form["day"]
    start_period = int(request.form["start_period"])
    end_period   = int(request.form["end_period"])
    subject_id   = request.form["subject_id"]
    staff_id     = request.form["staff_id"]
    lab_room     = request.form.get("lab_room", "")

    if end_period < start_period:
        flash("End period must be >= start period.", "error")
        return redirect(url_for("lab_schedule", dept_id=dept_id))

    db = get_db(); cursor = db.cursor()
    _save_lab_history(cursor, dept_id)
    cursor.execute("""
        INSERT INTO lab_timetable (department_id, day, start_period, end_period, subject_id, staff_id, lab_room)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (dept_id, day, start_period, end_period, subject_id, staff_id, lab_room))
    db.commit(); db.close()
    flash("Lab session added!", "success")
    return redirect(url_for("lab_schedule", dept_id=dept_id))

@app.route("/admin/lab/delete/<int:id>", methods=["POST"])
def delete_lab_slot(id):
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT department_id FROM lab_timetable WHERE id=%s", (id,))
    row = cursor.fetchone()
    dept_id = row["department_id"] if row else None
    if dept_id:
        _save_lab_history(cursor, dept_id)
    cursor.execute("DELETE FROM lab_timetable WHERE id=%s", (id,))
    db.commit(); db.close()
    flash("Lab slot removed.", "success")
    return redirect(url_for("lab_schedule", dept_id=dept_id))

def _save_lab_history(cursor, dept_id):
    cursor.execute("""
        SELECT lt.day, lt.start_period, lt.end_period, lt.lab_room,
               s.name AS subject, st.name AS staff
        FROM lab_timetable lt
        JOIN subjects s  ON lt.subject_id=s.id
        JOIN staff    st ON lt.staff_id=st.id
        WHERE lt.department_id=%s
    """, (dept_id,))
    snapshot = json.dumps(cursor.fetchall(), default=str)
    cursor.execute(
        "INSERT INTO timetable_history (department_id, timetable_type, snapshot) VALUES (%s,'Lab',%s)",
        (dept_id, snapshot)
    )

# ── Staff Availability ────────────────────────
@app.route("/admin/availability")
def staff_availability():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM staff ORDER BY name")
    staff_list = cursor.fetchall()

    selected_staff      = request.args.get("staff_id")
    selected_day        = request.args.get("day", "")
    selected_staff_name = ""
    availability        = None
    free_periods        = ""

    if selected_staff:
        cursor.execute("SELECT name FROM staff WHERE id=%s", (selected_staff,))
        r = cursor.fetchone()
        selected_staff_name = r["name"] if r else ""

        slots = []
        # Theory slots
        q = "SELECT tt.day, tt.period, s.name AS subject, 'Theory' AS type, NULL AS start_period, NULL AS end_period FROM theory_timetable tt JOIN subjects s ON tt.subject_id=s.id WHERE tt.staff_id=%s"
        params = [selected_staff]
        if selected_day:
            q += " AND tt.day=%s"; params.append(selected_day)
        cursor.execute(q, params)
        slots += cursor.fetchall()

        # Lab slots
        q2 = "SELECT lt.day, lt.start_period, lt.end_period, s.name AS subject, 'Lab' AS type, NULL AS period FROM lab_timetable lt JOIN subjects s ON lt.subject_id=s.id WHERE lt.staff_id=%s"
        params2 = [selected_staff]
        if selected_day:
            q2 += " AND lt.day=%s"; params2.append(selected_day)
        cursor.execute(q2, params2)
        slots += cursor.fetchall()
        availability = slots

        # Calculate free periods (for theory)
        busy_periods = set()
        for sl in slots:
            if sl["type"] == "Theory":
                busy_periods.add((sl["day"], sl["period"]))
        free = []
        days = [selected_day] if selected_day else ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
        for d in days:
            for p in range(1, 9):
                if (d, p) not in busy_periods:
                    free.append(f"{d} P{p}")
        free_periods = ", ".join(free) if free else "None"

    db.close()
    return render_template("staff_availability.html",
        staff_list=staff_list, selected_staff=selected_staff,
        selected_day=selected_day, selected_staff_name=selected_staff_name,
        availability=availability, free_periods=free_periods)

# ── Notifications ─────────────────────────────
@app.route("/admin/notifications", methods=["GET", "POST"])
def send_notification():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        send_to  = request.form["send_to"]
        subject  = request.form["subject"]
        message  = request.form["message"]
        emails   = []  # list of (email, role)

        if send_to == "all_staff":
            cursor.execute("SELECT email FROM staff")
            emails = [(r["email"], "staff") for r in cursor.fetchall()]
        elif send_to == "all_students":
            cursor.execute("SELECT email FROM students")
            emails = [(r["email"], "student") for r in cursor.fetchall()]
        elif send_to == "all":
            cursor.execute("SELECT email FROM staff");    emails += [(r["email"], "staff")   for r in cursor.fetchall()]
            cursor.execute("SELECT email FROM students"); emails += [(r["email"], "student") for r in cursor.fetchall()]
        elif send_to.startswith("staff_"):
            sid = send_to.split("_")[1]
            cursor.execute("SELECT email FROM staff WHERE id=%s", (sid,))
            r = cursor.fetchone()
            if r: emails = [(r["email"], "staff")]
        elif send_to.startswith("dept_"):
            did = send_to.split("_")[1]
            cursor.execute("SELECT email FROM staff    WHERE department_id=%s", (did,)); emails += [(r["email"], "staff")   for r in cursor.fetchall()]
            cursor.execute("SELECT email FROM students WHERE department_id=%s", (did,)); emails += [(r["email"], "student") for r in cursor.fetchall()]

        count = 0
        for email, role in emails:
            if send_email(email, subject, message):
                log_notification(cursor, email, role, subject, message)
                count += 1
        db.commit()
        flash(f"Notification sent to {count} recipient(s)!", "success")

    cursor.execute("SELECT * FROM notifications ORDER BY sent_at DESC LIMIT 30")
    notifications = cursor.fetchall()
    cursor.execute("SELECT * FROM staff ORDER BY name")
    staff_list = cursor.fetchall()
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    db.close()
    return render_template("notifications.html",
        notifications=notifications, staff_list=staff_list, departments=departments)

# ── History ───────────────────────────────────
@app.route("/admin/history")
def timetable_history():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT h.*, d.name AS dept_name
        FROM timetable_history h JOIN departments d ON h.department_id=d.id
        ORDER BY h.changed_at DESC
    """)
    history = cursor.fetchall()
    db.close()
    return render_template("history.html", history=history)

@app.route("/admin/history/<int:id>")
def view_history_snapshot(id):
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT h.*, d.name AS dept_name
        FROM timetable_history h JOIN departments d ON h.department_id=d.id
        WHERE h.id=%s
    """, (id,))
    snapshot = cursor.fetchone()
    db.close()
    return render_template("history_snapshot.html", snapshot=snapshot)

# ── Reports ───────────────────────────────────
@app.route("/admin/reports")
def report():
    if not session.get("admin_id"): return redirect(url_for("admin_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)

    def count(q): cursor.execute(q); return cursor.fetchone()["c"]

    stats = dict(
        departments   = count("SELECT COUNT(*) AS c FROM departments"),
        staff         = count("SELECT COUNT(*) AS c FROM staff"),
        students      = count("SELECT COUNT(*) AS c FROM students"),
        subjects      = count("SELECT COUNT(*) AS c FROM subjects"),
        theory_slots  = count("SELECT COUNT(*) AS c FROM theory_timetable"),
        lab_slots     = count("SELECT COUNT(*) AS c FROM lab_timetable"),
        notifications = count("SELECT COUNT(*) AS c FROM notifications"),
    )

    cursor.execute("""
        SELECT s.id, s.name, d.name AS dept_name,
            (SELECT COUNT(*) FROM theory_timetable t WHERE t.staff_id=s.id) AS theory_count,
            (SELECT COUNT(*) FROM lab_timetable   l WHERE l.staff_id=s.id) AS lab_count
        FROM staff s JOIN departments d ON s.department_id=d.id
        ORDER BY d.name, s.name
    """)
    staff_workload = cursor.fetchall()

    cursor.execute("""
        SELECT d.id, d.name,
            (SELECT COUNT(*) FROM subjects s        WHERE s.department_id=d.id)  AS subject_count,
            (SELECT COUNT(*) FROM staff    st       WHERE st.department_id=d.id) AS staff_count,
            (SELECT COUNT(*) FROM students stu      WHERE stu.department_id=d.id)AS student_count,
            (SELECT COUNT(*) FROM theory_timetable t WHERE t.department_id=d.id) AS theory_count,
            (SELECT COUNT(*) FROM lab_timetable    l WHERE l.department_id=d.id) AS lab_count
        FROM departments d ORDER BY d.name
    """)
    dept_summary = cursor.fetchall()
    db.close()
    return render_template("report.html", stats=stats, staff_workload=staff_workload, dept_summary=dept_summary)

# ════════════════════════════════════════════
#  STAFF
# ════════════════════════════════════════════
@app.route("/staff/login", methods=["GET", "POST"])
def staff_login():
    if request.method == "POST":
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM staff WHERE email=%s", (request.form["email"],))
        staff = cursor.fetchone(); db.close()
        if staff and check_password_hash(staff["password"], request.form["password"]):
            session["staff_id"] = staff["id"]
            return redirect(url_for("staff_dashboard"))
        flash("Wrong email or password", "error")
    return render_template("staff_login.html")

@app.route("/staff/logout")
def staff_logout():
    session.pop("staff_id", None)
    return redirect(url_for("index"))

@app.route("/staff/dashboard")
def staff_dashboard():
    if not session.get("staff_id"): return redirect(url_for("staff_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT s.*, d.name AS dept_name FROM staff s JOIN departments d ON s.department_id=d.id WHERE s.id=%s", (session["staff_id"],))
    staff = cursor.fetchone()

    # Theory timetable grid
    cursor.execute("""
        SELECT tt.day, tt.period, s.name AS subject, d.name AS dept
        FROM theory_timetable tt
        JOIN subjects     s ON tt.subject_id=s.id
        JOIN departments  d ON tt.department_id=d.id
        WHERE tt.staff_id=%s
    """, (session["staff_id"],))
    theory_data = {}
    for row in cursor.fetchall():
        theory_data.setdefault(row["day"], {})[row["period"]] = row

    # Lab slots
    cursor.execute("""
        SELECT lt.day, lt.start_period, lt.end_period, lt.lab_room, s.name AS subject
        FROM lab_timetable lt JOIN subjects s ON lt.subject_id=s.id
        WHERE lt.staff_id=%s
        ORDER BY FIELD(lt.day,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'), lt.start_period
    """, (session["staff_id"],))
    lab_slots = cursor.fetchall()

    # Notifications (emails sent to this staff)
    cursor.execute("SELECT * FROM notifications WHERE sent_to=%s ORDER BY sent_at DESC LIMIT 20", (staff["email"],))
    notifications = cursor.fetchall()
    db.close()
    return render_template("staff_dashboard.html", staff=staff, theory_data=theory_data, lab_slots=lab_slots, notifications=notifications)

# ════════════════════════════════════════════
#  STUDENT
# ════════════════════════════════════════════
@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    if request.method == "POST":
        try:
            cursor.execute("INSERT INTO students (name, email, password, department_id) VALUES (%s,%s,%s,%s)",
                (request.form["name"], request.form["email"],
                 generate_password_hash(request.form["password"]), request.form["department_id"]))
            db.commit(); db.close()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("student_login"))
        except:
            flash("Email already registered.", "error")
    db.close()
    return render_template("student_register.html", departments=departments)

@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students WHERE email=%s", (request.form["email"],))
        student = cursor.fetchone(); db.close()
        if student and check_password_hash(student["password"], request.form["password"]):
            session["student_id"] = student["id"]
            return redirect(url_for("student_dashboard"))
        flash("Wrong email or password", "error")
    return render_template("student_login.html")

@app.route("/student/logout")
def student_logout():
    session.pop("student_id", None)
    return redirect(url_for("index"))

@app.route("/student/dashboard")
def student_dashboard():
    if not session.get("student_id"): return redirect(url_for("student_login"))
    db = get_db(); cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT s.*, d.name AS dept_name FROM students s JOIN departments d ON s.department_id=d.id WHERE s.id=%s", (session["student_id"],))
    student = cursor.fetchone()
    dept_id = student["department_id"]

    # Theory timetable for student's department
    cursor.execute("""
        SELECT tt.day, tt.period, s.name AS subject, st.name AS staff
        FROM theory_timetable tt
        JOIN subjects s  ON tt.subject_id=s.id
        JOIN staff    st ON tt.staff_id=st.id
        WHERE tt.department_id=%s
    """, (dept_id,))
    theory_data = {}
    for row in cursor.fetchall():
        theory_data.setdefault(row["day"], {})[row["period"]] = row

    # Lab slots for student's department
    cursor.execute("""
        SELECT lt.day, lt.start_period, lt.end_period, lt.lab_room,
               s.name AS subject, st.name AS staff
        FROM lab_timetable lt
        JOIN subjects s  ON lt.subject_id=s.id
        JOIN staff    st ON lt.staff_id=st.id
        WHERE lt.department_id=%s
        ORDER BY FIELD(lt.day,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'), lt.start_period
    """, (dept_id,))
    lab_slots = cursor.fetchall()

    # Notifications
    cursor.execute("SELECT * FROM notifications WHERE sent_to=%s ORDER BY sent_at DESC LIMIT 20", (student["email"],))
    notifications = cursor.fetchall()
    db.close()
    return render_template("student_dashboard.html", student=student, theory_data=theory_data, lab_slots=lab_slots, notifications=notifications)

# ════════════════════════════════════════════
if __name__ == "__main__":
    app.run(debug=True)