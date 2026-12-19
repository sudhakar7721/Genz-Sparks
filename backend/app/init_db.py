
from pathlib import Path
import sqlite3
import json

from .config import DB_PATH, UPLOAD_DIR
from .security import hash_password

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
ACCOUNTS_FILE = DB_PATH.parent / "login_accounts.json"

# The supplied Login Details PDF defines the 77 authoritative accounts.
# Passwords are taken from login_accounts.json and must not be replaced by demo passwords.
# 50 students + 20 faculty + 5 HODs + 2 management admins.
LEGACY_MAP = {
    "alexa@example.com": "arun.kumar@stu.com",
    "faculty@edunexa.com": "dr.priya@fac.com",
    "hod@edunexa.com": "dr.anand.kumar@hod.com",
    "admin@edunexa.com": "dr.ravi.chandran@admin.com",
}


def ensure_column(c, table, column, definition):
    cols = {
        r[1] for r in c.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    }

    if column not in cols:
        c.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS assessment_views(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        item_type TEXT NOT NULL CHECK(item_type IN('test','assignment')),
        item_id INTEGER NOT NULL,
        viewed_at TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(student_id,item_type,item_id))""")

    c.execute(
        "CREATE INDEX IF NOT EXISTS idx_assessment_views_item "
        "ON assessment_views(item_type,item_id)"
    )

    ensure_column(c, "classes", "section", "TEXT")
    ensure_column(c, "classes", "class_adviser_id", "INTEGER")
    ensure_column(c, "faculty_profiles", "is_mentor", "INTEGER DEFAULT 0")

    c.execute("""CREATE TABLE IF NOT EXISTS student_staff_assignments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        class_id INTEGER REFERENCES classes(id) ON DELETE SET NULL,
        class_adviser_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
        mentor_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        CHECK(class_adviser_id IS NULL OR mentor_id IS NULL OR class_adviser_id <> mentor_id)
    )""")

    ensure_column(c, "feedbacks", "response", "TEXT")
    ensure_column(c, "feedbacks", "responded_by", "INTEGER")
    ensure_column(c, "feedbacks", "responded_at", "TEXT")

    c.execute("""CREATE TABLE IF NOT EXISTS faculty_attendance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        faculty_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
        date TEXT NOT NULL,
        status TEXT NOT NULL,
        check_in_time TEXT,
        check_out_time TEXT,
        remarks TEXT,
        marked_by INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(faculty_id, date))""")


def load_accounts():
    if not ACCOUNTS_FILE.exists():
        raise FileNotFoundError(
            f"Missing login account seed file: {ACCOUNTS_FILE}"
        )

    accounts = json.loads(
        ACCOUNTS_FILE.read_text(encoding="utf-8")
    )

    if len(accounts) != 77:
        raise RuntimeError(
            f"Expected 77 login accounts, found {len(accounts)}"
        )

    return accounts


def upsert_accounts(c, accounts):
    # Upgrade the four old demo users in-place.
    for old_email, new_email in LEGACY_MAP.items():
        old = c.execute(
            "SELECT id FROM users WHERE email=?",
            (old_email,)
        ).fetchone()

        new = c.execute(
            "SELECT id FROM users WHERE email=?",
            (new_email,)
        ).fetchone()

        if old and not new:
            c.execute(
                "UPDATE users SET email=? WHERE id=?",
                (new_email, old[0])
            )

    for a in accounts:
        existing = c.execute(
            "SELECT id FROM users WHERE email=?",
            (a["email"],)
        ).fetchone()

        # Hash the exact password from the supplied credential file.
        password_hash = hash_password(a["password"])

        if existing:
            c.execute("""UPDATE users SET
                name=?, password_hash=?, role=?, student_id=?, faculty_id=?, hod_id=?,
                department=?, batch=?, is_active=1
                WHERE id=?""",
                (
                    a["name"],
                    password_hash,
                    a["role"],
                    a.get("student_id"),
                    a.get("faculty_id"),
                    a.get("hod_id"),
                    a["department"],
                    a.get("batch"),
                    existing[0]
                )
            )

            uid = existing[0]

        else:
            cur = c.execute("""INSERT INTO users
                (name,email,password_hash,role,student_id,faculty_id,hod_id,
                 department,batch,designation,is_active)
                VALUES(?,?,?,?,?,?,?,?,?,?,1)""",
                (
                    a["name"],
                    a["email"],
                    password_hash,
                    a["role"],
                    a.get("student_id"),
                    a.get("faculty_id"),
                    a.get("hod_id"),
                    a["department"],
                    a.get("batch"),
                    {
                        "student": "Student",
                        "faculty": "Faculty",
                        "hod": "Head of Department",
                        "management": "Management Administrator"
                    }[a["role"]]
                )
            )

            uid = cur.lastrowid

        if a["role"] == "student":
            c.execute(
                "INSERT OR IGNORE INTO student_profiles(user_id) VALUES(?)",
                (uid,)
            )

        elif a["role"] == "faculty":
            c.execute(
                "INSERT OR IGNORE INTO faculty_profiles(user_id) VALUES(?)",
                (uid,)
            )


def seed_departments(c):
    academic = [
        "Data Analytics",
        "Computer Science",
        "Commerce",
        "Artificial Intelligence",
        "Information Technology"
    ]

    for dept in academic:
        hod = c.execute(
            """SELECT id FROM users
               WHERE role='hod' AND department=?
               ORDER BY id LIMIT 1""",
            (dept,)
        ).fetchone()

        c.execute("""INSERT INTO departments(name,hod_user_id,description)
                     VALUES(?,?,?)
                     ON CONFLICT(name) DO UPDATE SET
                     hod_user_id=excluded.hod_user_id""",
                  (
                      dept,
                      hod[0] if hod else None,
                      f"Department of {dept}"
                  )
        )


def seed_demo_data(c):
    # Existing demo account references.
    st = c.execute(
        "SELECT id FROM users WHERE email='arun.kumar@stu.com'"
    ).fetchone()[0]

    fc = c.execute(
        "SELECT id FROM users WHERE email='dr.priya@fac.com'"
    ).fetchone()[0]

    hd = c.execute(
        "SELECT id FROM users WHERE email='dr.anand.kumar@hod.com'"
    ).fetchone()[0]

    # Class Adviser and Mentor assignments.
    role_map = {
        "Data Analytics": (
            "dr.priya@fac.com",
            "priya.devi@fac.com"
        ),
        "Computer Science": (
            "meena.krishnan@fac.com",
            "arun.prakash@fac.com"
        ),
        "Commerce": (
            "naveen.kumar@fac.com",
            "anitha.r@fac.com"
        ),
        "Artificial Intelligence": (
            "vignesh.r@fac.com",
            "swetha.k@fac.com"
        ),
        "Information Technology": (
            "dinesh.kumar@fac.com",
            "pavithra.s@fac.com"
        ),
    }

    for dept_name, (adviser_email, mentor_email) in role_map.items():
        adviser = c.execute(
            "SELECT id FROM users WHERE email=? AND role='faculty'",
            (adviser_email,)
        ).fetchone()

        mentor = c.execute(
            "SELECT id FROM users WHERE email=? AND role='faculty'",
            (mentor_email,)
        ).fetchone()

        if not adviser or not mentor or adviser[0] == mentor[0]:
            continue

        c.execute(
            "INSERT OR IGNORE INTO faculty_profiles(user_id) VALUES(?)",
            (adviser[0],)
        )

        c.execute(
            "INSERT OR IGNORE INTO faculty_profiles(user_id) VALUES(?)",
            (mentor[0],)
        )

        c.execute(
            """UPDATE faculty_profiles
               SET is_class_adviser=0, is_mentor=0
               WHERE user_id IN (
                   SELECT id FROM users
                   WHERE role='faculty' AND department=?
               )""",
            (dept_name,)
        )

        c.execute(
            """UPDATE faculty_profiles
               SET is_class_adviser=1, is_mentor=0, extra_info=?
               WHERE user_id=?""",
            ("Class Adviser for the department", adviser[0])
        )

        c.execute(
            """UPDATE faculty_profiles
               SET is_class_adviser=0, is_mentor=1, extra_info=?
               WHERE user_id=?""",
            ("Mentor faculty; not a Class Adviser", mentor[0])
        )

        did = c.execute(
            "SELECT id FROM departments WHERE name=?",
            (dept_name,)
        ).fetchone()

        if not did:
            continue

        class_name = f"II B.Sc {dept_name}"

        existing_class = c.execute(
            """SELECT id FROM classes
               WHERE department_id=? AND name=?""",
            (did[0], class_name)
        ).fetchone()

        if existing_class:
            class_id = existing_class[0]

            c.execute(
                """UPDATE classes
                   SET batch=?,semester=?,section=?,class_adviser_id=?
                   WHERE id=?""",
                ("2025-2028", "III", "A", adviser[0], class_id)
            )

        else:
            cur = c.execute(
                """INSERT INTO classes
                   (department_id,name,batch,semester,section,class_adviser_id)
                   VALUES(?,?,?,?,?,?)""",
                (
                    did[0],
                    class_name,
                    "2025-2028",
                    "III",
                    "A",
                    adviser[0]
                )
            )

            class_id = cur.lastrowid

        students = c.execute(
            """SELECT id FROM users
               WHERE role='student' AND department=?
               ORDER BY id""",
            (dept_name,)
        ).fetchall()

        for strow in students:
            c.execute(
                """INSERT INTO student_staff_assignments
                   (student_id,class_id,class_adviser_id,mentor_id)
                   VALUES(?,?,?,?)
                   ON CONFLICT(student_id) DO UPDATE SET
                   class_id=excluded.class_id,
                   class_adviser_id=excluded.class_adviser_id,
                   mentor_id=excluded.mentor_id""",
                (strow[0], class_id, adviser[0], mentor[0])
            )

    # Data Analytics faculty profile.
    fc = c.execute(
        "SELECT id FROM users WHERE email='dr.priya@fac.com'"
    ).fetchone()[0]

    c.execute(
        """UPDATE faculty_profiles
           SET classes_handled=?, subjects_handled=?,
           is_class_adviser=1, is_mentor=0, extra_info=?
           WHERE user_id=?""",
        (
            json.dumps([
                "II B.Sc Data Analytics",
                "I B.Sc Data Analytics"
            ]),
            json.dumps([
                "Python",
                "Data Analytics",
                "SQL",
                "Power BI"
            ]),
            "Class Adviser and academic coordinator",
            fc
        )
    )

    dept = c.execute(
        "SELECT id FROM departments WHERE name='Data Analytics'"
    ).fetchone()[0]

    c.execute(
        """UPDATE classes
           SET class_adviser_id=?, batch='2025-2028',
           semester='III', section='A'
           WHERE department_id=?
           AND name='II B.Sc Data Analytics'""",
        (fc, dept)
    )

    # Initial marks.
    for sub, ex, mark in [
        ("Python", "Internal 1", 86),
        ("SQL", "Internal 1", 82),
        ("Power BI", "Internal 1", 91),
        ("Data Analytics", "Internal 1", 88)
    ]:
        c.execute(
            """INSERT OR IGNORE INTO marks
               (student_id,subject,exam,mark,entered_by)
               VALUES(?,?,?,?,?)""",
            (st, sub, ex, mark, fc)
        )

    # Initial fee details.
    c.execute(
        """INSERT OR IGNORE INTO fees
           (student_id,tuition_total,tuition_paid,bus_total,bus_paid,
            hostel_total,hostel_paid,placement_total,placement_paid)
           VALUES(?,?,?,?,?,?,?,?,?)""",
        (st, 75000, 50000, 15000, 10000, 0, 0, 5000, 2500)
    )

    # Initial department achievement.
    c.execute(
        """INSERT OR IGNORE INTO achievements
           (department,title,description,achievement_date,metric,created_by)
           VALUES(?,?,?,?,?,?)""",
        (
            "Data Analytics",
            "Department Achievement",
            "Sample achievement for HOD dashboard",
            "2026-08-20",
            92,
            hd
        )
    )

    # Initial fee structure.
    c.execute(
        """INSERT OR IGNORE INTO fee_structures
           (department,class_name,tuition,bus,hostel,placement)
           VALUES(?,?,?,?,?,?)""",
        (
            "Data Analytics",
            "II B.Sc Data Analytics",
            75000,
            15000,
            0,
            5000
        )
    )

    # Default attendance only when no attendance records exist.
    c.execute(
        """UPDATE users SET attendance=85
           WHERE role='student'
           AND (attendance IS NULL OR attendance=0)
           AND NOT EXISTS (
               SELECT 1 FROM attendance a
               WHERE a.student_id=users.id
           )"""
    )

    # Initial timetable.
    timetable_seed = {
        "Data Analytics": [
            ("Monday", "1", "09:00", "09:50", "Python", "Dr. Priya"),
            ("Monday", "2", "10:00", "10:50", "SQL", "Meena Krishnan"),
            ("Tuesday", "1", "09:00", "09:50", "Power BI", "Dr. Priya"),
            ("Wednesday", "3", "11:00", "11:50", "Data Analytics", "Arun Prakash"),
            ("Thursday", "2", "10:00", "10:50", "Excel", "Anitha R")
        ],
        "Computer Science": [
            ("Monday", "1", "09:00", "09:50", "Python Programming", "Meena Krishnan"),
            ("Tuesday", "2", "10:00", "10:50", "Database Systems", "Arun Prakash"),
            ("Wednesday", "1", "09:00", "09:50", "Web Technology", "Meena Krishnan"),
            ("Thursday", "3", "11:00", "11:50", "Data Structures", "Arun Prakash"),
            ("Friday", "2", "10:00", "10:50", "Computer Networks", "Swetha K")
        ],
        "Commerce": [
            ("Monday", "1", "09:00", "09:50", "Financial Accounting", "Naveen Kumar"),
            ("Tuesday", "2", "10:00", "10:50", "Business Analytics", "Anitha R"),
            ("Wednesday", "1", "09:00", "09:50", "Corporate Accounting", "Naveen Kumar"),
            ("Thursday", "3", "11:00", "11:50", "Marketing Management", "Anitha R"),
            ("Friday", "2", "10:00", "10:50", "Business Law", "Naveen Kumar")
        ],
        "Artificial Intelligence": [
            ("Monday", "1", "09:00", "09:50", "Machine Learning", "Vignesh R"),
            ("Tuesday", "2", "10:00", "10:50", "Python AI", "Swetha K"),
            ("Wednesday", "1", "09:00", "09:50", "Deep Learning", "Vignesh R"),
            ("Thursday", "3", "11:00", "11:50", "Data Mining", "Swetha K"),
            ("Friday", "2", "10:00", "10:50", "AI Fundamentals", "Vignesh R")
        ],
        "Information Technology": [
            ("Monday", "1", "09:00", "09:50", "Web Development", "Dinesh Kumar"),
            ("Tuesday", "2", "10:00", "10:50", "Database Management", "Pavithra S"),
            ("Wednesday", "1", "09:00", "09:50", "Cloud Computing", "Dinesh Kumar"),
            ("Thursday", "3", "11:00", "11:50", "Software Engineering", "Pavithra S"),
            ("Friday", "2", "10:00", "10:50", "Cyber Security", "Dinesh Kumar")
        ]
    }

    for dept_name, entries in timetable_seed.items():
        class_row = c.execute(
            "SELECT name FROM classes WHERE name=?",
            (f"II B.Sc {dept_name}",)
        ).fetchone()

        if not class_row:
            continue

        class_name = class_row[0]

        adviser_row = c.execute(
            "SELECT class_adviser_id FROM classes WHERE name=?",
            (class_name,)
        ).fetchone()

        created_by = adviser_row[0] if adviser_row else None

        for day, period, start_time, end_time, subject, faculty_name in entries:
            c.execute(
                """INSERT OR IGNORE INTO class_timetables
                   (class_name,day,period,start_time,end_time,subject,faculty_name,room,created_by)
                   VALUES(?,?,?,?,?,?,?,?,?)""",
                (
                    class_name,
                    day,
                    period,
                    start_time,
                    end_time,
                    subject,
                    faculty_name,
                    "",
                    created_by
                )
            )


def seed():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")

    try:
        c.executescript(SCHEMA)
        migrate(c)

        # Preserve existing accounts and their password hashes
        # if all 77 accounts already exist.
        existing_count = c.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        hashed_count = c.execute(
            """SELECT COUNT(*) FROM users
               WHERE password_hash IS NOT NULL
               AND TRIM(password_hash) != ''"""
        ).fetchone()[0]

        if existing_count == 77 and hashed_count == 77:
            print(
                "Existing 77 accounts verified; "
                "preserving stored password hashes."
            )
        else:
            accounts = load_accounts()
            upsert_accounts(c, accounts)

        seed_departments(c)
        seed_demo_data(c)

        count = c.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        if count != 77:
            raise RuntimeError(
                f"Database account count is {count}; expected exactly 77"
            )

        c.commit()
        print("EduNexa initialized: 77 login accounts available.")

    except Exception:
        c.rollback()
        raise

    finally:
        c.close()


if __name__ == "__main__":
    seed()
