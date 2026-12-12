"""Adds a few demo support requests so the Warden Portal has something to show.

Run after seed.py:   python seed_requests.py
"""

import random
import sqlite3

import db

db.init_db()

with db.get_conn() as conn:
    ids = [r["id"] for r in conn.execute(
        "SELECT id FROM students WHERE email LIKE 'demo%@test.com' "
        "AND id NOT IN (SELECT student_id FROM support_requests)"
    ).fetchall()]

messages = [
    "I miss home a lot and find it hard to sleep.",
    "I would like to talk to someone about feeling lonely.",
    "",
    "Finding it hard to focus on studies lately.",
    "Would love to meet people from my state.",
]

random.shuffle(ids)
for sid in ids[:10]:
    db.create_support_request(
        sid,
        random.choice(["Hostel warden", "Hostel warden", "College counsellor"]),
        random.choice(messages),
        random.random() < 0.4,
    )

print(f"Added {len(ids[:10])} demo support requests.")