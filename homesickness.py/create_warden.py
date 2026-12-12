"""Create warden accounts.

Run once:   python create_warden.py

Edit the WARDENS list below: use your real hostel names (they must match
the HOSTELS list in app.py exactly) and change the passwords.
Use "ALL" as the hostel for an admin/counsellor who can see every hostel.
"""

import db

db.init_db()

WARDENS = [
    # (username, password, display name, hostel)
    ("warden_boys_a", "BoysA@123", "Warden - Boys Hostel A", "Boys Hostel A"),
    ("warden_boys_b", "BoysB@123", "Warden - Boys Hostel B", "Boys Hostel B"),
    ("warden_girls_a", "GirlsA@123", "Warden - Girls Hostel A", "Girls Hostel A"),
    ("warden_girls_b", "GirlsB@123", "Warden - Girls Hostel B", "Girls Hostel B"),
    ("counsellor", "Counsel@123", "College Counsellor", "ALL"),
]

for username, password, name, hostel in WARDENS:
    new_id = db.create_warden(username, password, name, hostel)
    status = "created" if new_id else "already exists, skipped"
    print(f"{username:16} -> {hostel:16} {status}")

print("\nDone. Current wardens:")
for w in db.list_wardens():
    print(f"  {w['username']:16} {w['hostel']}")