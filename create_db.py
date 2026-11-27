import mysql.connector
from werkzeug.security import generate_password_hash

# ── change these to match your MySQL setup ──
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = ""
DB_NAME = "timetable_db"
# ────────────────────────────────────────────

conn   = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, charset='utf8')
cursor = conn.cursor()

# Create database with utf8
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8 COLLATE utf8_general_ci")
cursor.execute(f"USE {DB_NAME}")

print("Creating tables...")

# 1. Admins
cursor.execute("""
CREATE TABLE IF NOT EXISTS admins (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50)  NOT NULL UNIQUE,
    password VARCHAR(200) NOT NULL
) CHARACTER SET utf8
""")

# 2. Departments
cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) CHARACTER SET utf8
""")

# 3. Subjects  (Theory or Lab)
cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    subject_type  ENUM('Theory','Lab') NOT NULL DEFAULT 'Theory',
    department_id INT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) CHARACTER SET utf8
""")

# 4. Staff  (created by admin)
cursor.execute("""
CREATE TABLE IF NOT EXISTS staff (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password      VARCHAR(200) NOT NULL,
    department_id INT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) CHARACTER SET utf8
""")

# 5. Students  (self register)
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password      VARCHAR(200) NOT NULL,
    department_id INT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) CHARACTER SET utf8
""")

# 6. Theory Timetable
#    One row = one period slot for a theory subject
cursor.execute("""
CREATE TABLE IF NOT EXISTS theory_timetable (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    department_id INT NOT NULL,
    day           ENUM('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
    period        INT NOT NULL COMMENT 'Period number 1 to 8',
    subject_id    INT NOT NULL,
    staff_id      INT NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY no_double_booking (department_id, day, period),
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id)    REFERENCES subjects(id)    ON DELETE CASCADE,
    FOREIGN KEY (staff_id)      REFERENCES staff(id)       ON DELETE CASCADE
) CHARACTER SET utf8
""")

# 7. Lab Timetable
#    Labs span multiple consecutive periods  (start_period to end_period)
#    e.g. start_period=3  end_period=5  means periods 3, 4, 5 are blocked
cursor.execute("""
CREATE TABLE IF NOT EXISTS lab_timetable (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    department_id  INT NOT NULL,
    day            ENUM('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
    start_period   INT NOT NULL COMMENT 'Lab starts at this period',
    end_period     INT NOT NULL COMMENT 'Lab ends at this period inclusive',
    subject_id     INT NOT NULL,
    staff_id       INT NOT NULL,
    lab_room       VARCHAR(50) DEFAULT NULL COMMENT 'e.g. Lab 1, Computer Lab',
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id)    REFERENCES subjects(id)    ON DELETE CASCADE,
    FOREIGN KEY (staff_id)      REFERENCES staff(id)       ON DELETE CASCADE
) CHARACTER SET utf8
""")

# 8. Timetable History
#    Every time admin saves timetable, old version is stored here as JSON
cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable_history (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    department_id  INT NOT NULL,
    timetable_type ENUM('Theory','Lab') NOT NULL,
    snapshot       TEXT NOT NULL COMMENT 'JSON snapshot of the timetable at that time',
    changed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) CHARACTER SET utf8
""")

# 9. Notifications  (email log — keeps record of every email sent)
cursor.execute("""
CREATE TABLE IF NOT EXISTS notifications (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    sent_to  VARCHAR(150) NOT NULL COMMENT 'email address',
    role     ENUM('staff','student') NOT NULL,
    subject  VARCHAR(200) NOT NULL,
    message  TEXT NOT NULL,
    sent_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) CHARACTER SET utf8
""")

# ── Seed default admin ───────────────────────
hashed = generate_password_hash("admin123")
cursor.execute("""
    INSERT IGNORE INTO admins (username, password)
    VALUES (%s, %s)
""", ("admin", hashed))

conn.commit()
cursor.close()
conn.close()

print("Done! All tables created successfully.")
print("Default Admin  ->  username: admin  |  password: admin123")
