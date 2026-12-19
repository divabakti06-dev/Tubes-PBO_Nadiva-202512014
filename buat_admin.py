"""Buat atau reset akun admin:  py buat_admin.py"""
from datetime import datetime

from werkzeug.security import generate_password_hash

import config
from database import db

username = input("Username admin: ").strip()
password = input("Password (terlihat saat diketik): ").strip()

if not username or not password:
    raise SystemExit("Username dan password tidak boleh kosong.")

hash_baru = generate_password_hash(password)
ada = db.fetch_one("SELECT id_user FROM users WHERE username = %s", (username,))

if ada:
    db.execute(
        "UPDATE users SET password_hash = %s, is_active = 1 WHERE username = %s",
        (hash_baru, username),
    )
    print("Akun sudah ada, password berhasil di-reset.")
else:
    db.execute(
        "INSERT INTO users (username, password_hash, role, nim, is_active, created_at) "
        "VALUES (%s, %s, %s, NULL, 1, %s)",
        (username, hash_baru, config.ROLE_OPTIONS[0][0], datetime.now()),
    )
    print("Admin berhasil dibuat.")

print("Silakan login di http://127.0.0.1:5000")