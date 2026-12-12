"""Removes ALL demo data (students whose email looks like demoNN@test.com),
along with their check-ins and support requests. Real students are kept.

Run once before real students use the app:   python reset_demo.py
"""

import db

db.init_db()

with db.get_conn() as conn:
    ids = [r["id"] for r in conn.execute(
        "SELECT id FROM students WHERE email LIKE 'demo%@test.com'"
    ).fetchall()]

    for sid in ids:
        conn.execute("DELETE FROM support_requests WHERE student_id = ?", (sid,))
        conn.execute("DELETE FROM assessments WHERE student_id = ?", (sid,))
        conn.execute("DELETE FROM students WHERE id = ?", (sid,))

print(f"Removed {len(ids)} demo students and their data.")