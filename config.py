import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- Sesuaikan dengan MySQL kamu (phpMyAdmin di localhost:3306) ---
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",          # isi jika root kamu memakai password
    "database": "arsip_dokumen",
}

SECRET_KEY = "ganti-dengan-kunci-rahasia"
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXT = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "jpg", "jpeg", "png"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

# --- Sesuaikan dengan isi ENUM/nilai di tabel kamu ---
ROLE_OPTIONS = [("admin", "Admin"), ("mahasiswa", "Mahasiswa")]
STATUS_OPTIONS = [("pending", "Pending"), ("valid", "Valid"), ("ditolak", "Ditolak")]
