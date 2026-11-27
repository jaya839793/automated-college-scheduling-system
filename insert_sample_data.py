"""
insert_sample_data.py
──────────────────────────────────────────────────────────────
Inserts sample BCA timetable data with Tamil names.
Run AFTER create_db.py

Usage:  python insert_sample_data.py

Default passwords:
    All Staff    →  staff@123
    All Students →  student@123
──────────────────────────────────────────────────────────────
"""

import mysql.connector
from werkzeug.security import generate_password_hash

# ── change to match your setup ──────────────────
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = ""
DB_NAME = "timetable_db"
# ────────────────────────────────────────────────

db     = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME, charset="utf8")
cursor = db.cursor()

print("Inserting sample data...\n")

# ════════════════════════════════════════════════
# 1. DEPARTMENT
# ════════════════════════════════════════════════
cursor.execute("INSERT IGNORE INTO departments (id, name) VALUES (1, 'BCA - Bachelor of Computer Applications')")
print("✓ Department added")

# ════════════════════════════════════════════════
# 2. SUBJECTS
# ════════════════════════════════════════════════
subjects = [
    # (id, name, type)
    (1,  'Problem Solving Techniques',         'Theory'),
    (2,  'C Programming',                      'Theory'),
    (3,  'Data Structures',                    'Theory'),
    (4,  'Database Management System',         'Theory'),
    (5,  'Computer Networks',                  'Theory'),
    (6,  'Operating Systems',                  'Theory'),
    (7,  'Object Oriented Programming (Java)', 'Theory'),
    (8,  'Web Technology',                     'Theory'),
    (9,  'Software Engineering',               'Theory'),
    (10, 'Mathematics for Computing',          'Theory'),
    (11, 'C Programming Lab',                  'Lab'),
    (12, 'Data Structures Lab',                'Lab'),
    (13, 'DBMS Lab',                           'Lab'),
    (14, 'Java Lab',                           'Lab'),
    (15, 'Web Technology Lab',                 'Lab'),
]
for s in subjects:
    cursor.execute(
        "INSERT IGNORE INTO subjects (id, name, subject_type, department_id) VALUES (%s, %s, %s, 1)",
        s
    )
print("✓ 15 subjects added (10 Theory + 5 Lab)")

# ════════════════════════════════════════════════
# 3. STAFF  (Tamil Names)
# ════════════════════════════════════════════════
staff_pwd = generate_password_hash("staff@123")

staff_list = [
    # (id, name, email)
    (1,  'Dr. Murugesan Ramasamy',      'murugesan.r@bca.edu'),
    (2,  'Dr. Kavitha Sundaram',        'kavitha.s@bca.edu'),
    (3,  'Mr. Senthilkumar Pillai',     'senthil.p@bca.edu'),
    (4,  'Mrs. Deepa Krishnamurthy',    'deepa.k@bca.edu'),
    (5,  'Mr. Rajasekar Venkatesh',     'rajasekar.v@bca.edu'),
    (6,  'Mrs. Priya Annamalai',        'priya.a@bca.edu'),
    (7,  'Mr. Karthikeyan Subramani',   'karthikeyan.s@bca.edu'),
    (8,  'Mrs. Sumathi Natarajan',      'sumathi.n@bca.edu'),
    (9,  'Mr. Arunachalam Pandian',     'arunachalam.p@bca.edu'),
    (10, 'Mrs. Meenakshi Balakrishnan', 'meenakshi.b@bca.edu'),
]
for s in staff_list:
    cursor.execute(
        "INSERT IGNORE INTO staff (id, name, email, password, department_id) VALUES (%s, %s, %s, %s, 1)",
        (s[0], s[1], s[2], staff_pwd)
    )
print("✓ 10 staff members added")
print("  Staff names:")
for s in staff_list:
    print(f"    {s[0]:>2}. {s[1]:<35}  email: {s[2]}")


theory_slots = [
    # (day, period, subject_id, staff_id)
    # ── MONDAY ───────────────────────────────
    ('Monday', 1, 10, 10),   # Maths            Meenakshi
    ('Monday', 2, 10, 10),   # Maths            Meenakshi
    ('Monday', 3,  2,  2),   # C Programming    Kavitha
    ('Monday', 4,  3,  3),   # Data Structures  Senthilkumar
    ('Monday', 5,  3,  3),   # Data Structures  Senthilkumar
    ('Monday', 6,  4,  4),   # DBMS             Deepa
    ('Monday', 7,  7,  7),   # OOP Java         Karthikeyan
    ('Monday', 8,  1,  1),   # Problem Solving  Murugesan

    # ── TUESDAY ──────────────────────────────
    ('Tuesday', 1,  2,  2),  # C Programming    Kavitha
    ('Tuesday', 2,  1,  1),  # Problem Solving  Murugesan
    ('Tuesday', 3,  5,  5),  # Networks         Rajasekar
    ('Tuesday', 4,  5,  5),  # Networks         Rajasekar
    ('Tuesday', 5,  6,  6),  # OS               Priya
    ('Tuesday', 6,  8,  8),  # Web Tech         Sumathi
    ('Tuesday', 7,  9,  9),  # Soft Engg        Arunachalam
    ('Tuesday', 8,  4,  4),  # DBMS             Deepa

    # ── WEDNESDAY ────────────────────────────
    ('Wednesday', 1,  3,  3),  # Data Structures  Senthilkumar
    ('Wednesday', 2,  7,  7),  # OOP Java         Karthikeyan
    ('Wednesday', 3,  7,  7),  # OOP Java         Karthikeyan
    ('Wednesday', 4,  6,  6),  # OS               Priya
    ('Wednesday', 5, 10, 10),  # Maths            Meenakshi
    ('Wednesday', 6,  9,  9),  # Soft Engg        Arunachalam
    ('Wednesday', 7,  2,  2),  # C Programming    Kavitha
    ('Wednesday', 8,  8,  8),  # Web Tech         Sumathi

    # ── THURSDAY ─────────────────────────────
    ('Thursday', 1,  6,  6),  # OS               Priya
    ('Thursday', 2,  4,  4),  # DBMS             Deepa
    ('Thursday', 3,  4,  4),  # DBMS             Deepa
    ('Thursday', 4,  1,  1),  # Problem Solving  Murugesan
    ('Thursday', 5,  8,  8),  # Web Tech         Sumathi
    ('Thursday', 6,  5,  5),  # Networks         Rajasekar
    ('Thursday', 7, 10, 10),  # Maths            Meenakshi
    ('Thursday', 8,  3,  3),  # Data Structures  Senthilkumar

    # ── FRIDAY ───────────────────────────────
    ('Friday', 1,  8,  8),   # Web Tech         Sumathi
    ('Friday', 2,  9,  9),   # Soft Engg        Arunachalam
    ('Friday', 3,  9,  9),   # Soft Engg        Arunachalam
    ('Friday', 4,  2,  2),   # C Programming    Kavitha
    ('Friday', 5,  1,  1),   # Problem Solving  Murugesan
    ('Friday', 6,  7,  7),   # OOP Java         Karthikeyan
    ('Friday', 7,  5,  5),   # Networks         Rajasekar
    ('Friday', 8,  6,  6),   # OS               Priya

    # ── SATURDAY  (half day — 4 periods) ─────
    ('Saturday', 1,  1,  1), # Problem Solving  Murugesan
    ('Saturday', 2,  3,  3), # Data Structures  Senthilkumar
    ('Saturday', 3,  9,  9), # Soft Engg        Arunachalam
    ('Saturday', 4, 10, 10), # Maths            Meenakshi
]

for slot in theory_slots:
    cursor.execute("""
        INSERT IGNORE INTO theory_timetable (department_id, day, period, subject_id, staff_id)
        VALUES (1, %s, %s, %s, %s)
    """, slot)
print(f"\n✓ {len(theory_slots)} theory slots added")

# ════════════════════════════════════════════════
# 6. LAB TIMETABLE
#    Each lab = 3 consecutive periods
#    Lab staff:
#    C Lab       → Staff 2  Kavitha
#    DS Lab      → Staff 3  Senthilkumar
#    DBMS Lab    → Staff 4  Deepa
#    Java Lab    → Staff 7  Karthikeyan
#    Web Lab     → Staff 8  Sumathi
# ════════════════════════════════════════════════

lab_slots = [
    # (day, start, end, subject_id, staff_id, lab_room)
    ('Monday',    6, 8, 12, 3,  'Data Structures Lab'),  # DS Lab       Mon  P6–P8
    ('Tuesday',   6, 8, 13, 4,  'DBMS Lab'),             # DBMS Lab     Tue  P6–P8
    ('Wednesday', 1, 3, 11, 2,  'C Programming Lab'),    # C Lab        Wed  P1–P3
    ('Thursday',  6, 8, 14, 7,  'Java Lab'),             # Java Lab     Thu  P6–P8
    ('Friday',    6, 8, 15, 8,  'Web Technology Lab'),   # Web Lab      Fri  P6–P8
    ('Saturday',  5, 7, 12, 3,  'Data Structures Lab'),  # DS Lab Batch Sat  P5–P7
]

for slot in lab_slots:
    cursor.execute("""
        INSERT IGNORE INTO lab_timetable (department_id, day, start_period, end_period, subject_id, staff_id, lab_room)
        VALUES (1, %s, %s, %s, %s, %s, %s)
    """, slot)
print(f"✓ {len(lab_slots)} lab sessions added")

db.commit()
cursor.close()
db.close()

# ════════════════════════════════════════════════
print("\n" + "="*55)
print("  SAMPLE DATA INSERTED SUCCESSFULLY!")
print("="*55)
print("""
  BCA Timetable Summary:
  ─────────────────────────────────────────────
  Department  : BCA - Bachelor of Computer Applications
  Subjects    : 10 Theory + 5 Lab = 15 total
  Staff       : 10 teachers (Tamil names)
  Students    : 25 students (Tamil names)
  Theory Slots: 44 slots (Mon–Sat)
  Lab Sessions: 6 sessions (3 periods each)
  ─────────────────────────────────────────────

  LOGIN CREDENTIALS:
  ─────────────────────────────────────────────
  Admin    →  username: admin       password: admin123
  Staff    →  email: (staff email)  password: staff@123
  Students →  email: (student email) password: student@123

  Example Staff Login:
    kavitha.s@bca.edu   /  staff@123
    senthil.p@bca.edu   /  staff@123
""")
