import os
import sqlite3
import hashlib
import secrets
import json
from datetime import datetime

# Set HOMEEASE_DB to a path on a persistent disk when deploying.
DB_PATH = os.environ.get("HOMEEASE_DB", "homeease.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            full_name TEXT NOT NULL,
            display_name TEXT,
            hostel TEXT,
            year TEXT,
            home_state TEXT,
            interests TEXT DEFAULT '',
            contact TEXT DEFAULT '',
            share_with_warden INTEGER DEFAULT 0,
            open_to_connect INTEGER DEFAULT 0,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            score REAL,
            level TEXT,
            answers TEXT,
            created_at TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id)
        );
        CREATE TABLE IF NOT EXISTS wardens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            name TEXT NOT NULL,
            hostel TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS support_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            preferred TEXT NOT NULL,
            message TEXT DEFAULT '',
            anonymous INTEGER DEFAULT 0,
            status TEXT DEFAULT 'New',
            note TEXT DEFAULT '',
            created_at TEXT,
            updated_at TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id)
        );
        CREATE TABLE IF NOT EXISTS password_resets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            warden_id INTEGER NOT NULL,
            created_at TEXT
        );
        """)
        # Upgrade older databases that do not have the new column yet.
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(students)")]
        if "must_change_password" not in cols:
            conn.execute(
                "ALTER TABLE students "
                "ADD COLUMN must_change_password INTEGER DEFAULT 0"
            )


# ---------------- accounts ----------------

def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 100_000
    ).hex()
    return h, salt


def _profile_values(d):
    return (
        d["full_name"].strip(),
        d["display_name"].strip(),
        d["hostel"],
        d["year"],
        d["home_state"].strip(),
        "|".join(d["interests"]),
        d["contact"].strip(),
        int(d["share_with_warden"]),
        int(d["open_to_connect"]),
    )


def register_student(email, password, d):
    """Returns the new student id, or None if the email already exists."""
    h, salt = _hash_password(password)
    try:
        with get_conn() as conn:
            cur = conn.execute(
                """INSERT INTO students
                (email, password_hash, salt, full_name, display_name, hostel,
                 year, home_state, interests, contact, share_with_warden,
                 open_to_connect, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (email.strip().lower(), h, salt) + _profile_values(d)
                + (datetime.now().isoformat(timespec="seconds"),),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return None


def login(email, password):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE email = ?", (email.strip().lower(),)
        ).fetchone()
    if row is None:
        return None
    h, _ = _hash_password(password, row["salt"])
    return dict(row) if secrets.compare_digest(h, row["password_hash"]) else None


def get_student(student_id):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()
    return dict(row) if row else None


def update_profile(student_id, d):
    with get_conn() as conn:
        conn.execute(
            """UPDATE students SET full_name=?, display_name=?, hostel=?,
               year=?, home_state=?, interests=?, contact=?,
               share_with_warden=?, open_to_connect=? WHERE id=?""",
            _profile_values(d) + (student_id,),
        )


# ---------------- assessments ----------------

def save_assessment(student_id, score, level, answers, created_at=None):
    created_at = created_at or datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO assessments (student_id, score, level, answers, created_at)
               VALUES (?,?,?,?,?)""",
            (student_id, score, level, json.dumps(answers), created_at),
        )


def get_history(student_id):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM assessments WHERE student_id=? ORDER BY id",
            (student_id,),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------- connections ----------------

def find_matches(student_id):
    me = get_student(student_id)
    mine = {i for i in me["interests"].split("|") if i}
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM students WHERE id != ? AND open_to_connect = 1",
            (student_id,),
        ).fetchall()

    matches = []
    for r in rows:
        theirs = {i for i in r["interests"].split("|") if i}
        shared = mine & theirs
        if shared:
            matches.append({
                "name": r["display_name"] or r["full_name"].split()[0],
                "hostel": r["hostel"],
                "year": r["year"],
                "home_state": r["home_state"],
                "contact": r["contact"],
                "shared": sorted(shared),
                "count": len(shared),
                "same_state": r["home_state"].strip().lower()
                              == me["home_state"].strip().lower()
                              and bool(me["home_state"].strip()),
            })
    matches.sort(key=lambda m: (m["count"], m["same_state"]), reverse=True)
    return matches


# ---------------- warden accounts ----------------

def create_warden(username, password, name, hostel):
    """hostel = a hostel name, or "ALL" for an admin who sees every hostel.
    Returns the new warden id, or None if the username already exists."""
    h, salt = _hash_password(password)
    try:
        with get_conn() as conn:
            cur = conn.execute(
                """INSERT INTO wardens (username, password_hash, salt, name, hostel)
                   VALUES (?,?,?,?,?)""",
                (username.strip().lower(), h, salt, name.strip(), hostel),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return None


def warden_login(username, password):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM wardens WHERE username = ?",
            (username.strip().lower(),),
        ).fetchone()
    if row is None:
        return None
    h, _ = _hash_password(password, row["salt"])
    if not secrets.compare_digest(h, row["password_hash"]):
        return None
    return {"id": row["id"], "name": row["name"], "hostel": row["hostel"]}


def list_wardens():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT username, name, hostel FROM wardens ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------- warden data (optionally limited to one hostel) ----------------

def warden_latest(hostel=None):
    """Latest assessment per student. hostel=None means all hostels."""
    sql = """
        SELECT s.id, s.full_name, s.hostel, s.year, s.share_with_warden,
               a.score, a.level, a.created_at
        FROM students s
        JOIN assessments a ON a.id = (
            SELECT id FROM assessments
            WHERE student_id = s.id ORDER BY id DESC LIMIT 1)
    """
    params = ()
    if hostel:
        sql += " WHERE s.hostel = ?"
        params = (hostel,)
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def warden_trend(hostel=None):
    sql = """
        SELECT a.created_at, a.score, s.hostel
        FROM assessments a JOIN students s ON s.id = a.student_id
    """
    params = ()
    if hostel:
        sql += " WHERE s.hostel = ?"
        params = (hostel,)
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def count_students(hostel=None):
    sql = "SELECT COUNT(*) FROM students"
    params = ()
    if hostel:
        sql += " WHERE hostel = ?"
        params = (hostel,)
    with get_conn() as conn:
        return conn.execute(sql, params).fetchone()[0]



# ---------------- warden password ----------------

def change_warden_password(warden_id, old_password, new_password):
    """Returns True if the old password was correct and the change was saved."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM wardens WHERE id = ?", (warden_id,)
        ).fetchone()
        if row is None:
            return False
        h, _ = _hash_password(old_password, row["salt"])
        if not secrets.compare_digest(h, row["password_hash"]):
            return False
        new_h, new_salt = _hash_password(new_password)
        conn.execute(
            "UPDATE wardens SET password_hash=?, salt=? WHERE id=?",
            (new_h, new_salt, warden_id),
        )
    return True


# ---------------- support requests ----------------

def create_support_request(student_id, preferred, message, anonymous):
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO support_requests
               (student_id, preferred, message, anonymous, status, note,
                created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (student_id, preferred, (message or "").strip(),
             int(anonymous), "New", "", now, now),
        )


def get_student_requests(student_id):
    """What a student may see about their own requests (never the private note)."""
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT id, preferred, status, created_at, updated_at
               FROM support_requests WHERE student_id = ? ORDER BY id DESC""",
            (student_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def warden_requests(hostel=None, preferred=None):
    """Requests visible to a warden. Anonymous requests never include a name."""
    sql = """
        SELECT r.id, r.preferred, r.message, r.anonymous, r.status, r.note,
               r.created_at, s.full_name, s.hostel, s.year,
               (SELECT level FROM assessments
                WHERE student_id = s.id ORDER BY id DESC LIMIT 1) AS level
        FROM support_requests r JOIN students s ON s.id = r.student_id
    """
    conds, params = [], []
    if hostel:
        conds.append("s.hostel = ?")
        params.append(hostel)
    if preferred:
        conds.append("r.preferred = ?")
        params.append(preferred)
    if conds:
        sql += " WHERE " + " AND ".join(conds)
    sql += """ ORDER BY CASE r.status WHEN 'New' THEN 0
                                      WHEN 'Contacted' THEN 1 ELSE 2 END,
                        r.id DESC"""
    with get_conn() as conn:
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    for r in rows:
        if r["anonymous"]:
            r["display"] = "Anonymous student"
            r["full_name"] = None
        else:
            r["display"] = r["full_name"]
    return rows


def update_request(request_id, status, note):
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            "UPDATE support_requests SET status=?, note=?, updated_at=? WHERE id=?",
            (status, (note or "").strip(), now, request_id),
        )


# ---------------- password reset ----------------

def generate_temp_password(length=8):
    """Random password without look-alike characters (no 0/O, 1/l/I)."""
    alphabet = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def find_student_for_reset(email, hostel=None):
    """Finds a student by email. hostel=None searches every hostel; a hostel
    name limits the search to that hostel (used for hostel wardens)."""
    sql = "SELECT id, full_name, email, hostel, year FROM students WHERE email = ?"
    params = [email.strip().lower()]
    if hostel:
        sql += " AND hostel = ?"
        params.append(hostel)
    with get_conn() as conn:
        row = conn.execute(sql, params).fetchone()
    return dict(row) if row else None


def reset_student_password(student_id, temp_password, warden_id, warden_hostel):
    """Sets a temporary password and forces the student to change it at next
    sign-in. Returns False if this warden is not allowed to reset that student."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT hostel FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        if row is None:
            return False
        if warden_hostel != "ALL" and row["hostel"] != warden_hostel:
            return False
        h, salt = _hash_password(temp_password)
        conn.execute(
            """UPDATE students SET password_hash=?, salt=?, must_change_password=1
               WHERE id=?""",
            (h, salt, student_id),
        )
        conn.execute(
            "INSERT INTO password_resets (student_id, warden_id, created_at) VALUES (?,?,?)",
            (student_id, warden_id, datetime.now().isoformat(timespec="seconds")),
        )
    return True


def change_student_password(student_id, old_password, new_password):
    """Returns True if the old password was correct and the change was saved."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        if row is None:
            return False
        h, _ = _hash_password(old_password, row["salt"])
        if not secrets.compare_digest(h, row["password_hash"]):
            return False
        new_h, new_salt = _hash_password(new_password)
        conn.execute(
            """UPDATE students SET password_hash=?, salt=?, must_change_password=0
               WHERE id=?""",
            (new_h, new_salt, student_id),
        )
    return True