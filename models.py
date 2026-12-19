"""Model data (OOP): Field, BaseModel, dan model tiap tabel beserta aturan akses."""
import os
from datetime import datetime
from uuid import uuid4

from werkzeug.security import check_password_hash, generate_password_hash

import config
from database import db


# ---------------------------------------------------------------- Field
class Field:
    """Deskripsi satu kolom/input pada form."""
    # pylint: disable=too-many-instance-attributes,too-many-arguments

    def __init__(self, name, label, *, tipe="text", required=False, options=None,
                 default=None, readonly_on_edit=False, virtual=False):
        self.name = name
        self.label = label
        self.type = tipe            # text, number, email, textarea, select, checkbox, password, file
        self.required = required
        self.options = options      # list [(value, label)] atau fungsi yang mengembalikannya
        self.default = default
        self.readonly_on_edit = readonly_on_edit
        self.virtual = virtual      # bukan kolom langsung di DB (mis. password, file)

    def get_options(self):
        return self.options() if callable(self.options) else (self.options or [])

    def read(self, form):
        if self.type == "checkbox":
            return 1 if form.get(self.name) else 0
        value = (form.get(self.name) or "").strip()
        if value == "":
            if self.required:
                raise ValueError(f"{self.label} wajib diisi.")
            return None
        if self.type == "number":
            try:
                return int(value)
            except ValueError as exc:
                raise ValueError(f"{self.label} harus berupa angka.") from exc
        return value


# ---------------------------------------------------------------- BaseModel (abstraksi + CRUD)
class BaseModel:
    key = ""             # dipakai di URL
    title = ""
    table = ""
    pk = ""
    pk_auto = True
    fields: list = []
    list_columns: list = []    # [(kolom, label)]
    search_columns: list = []
    admin_only = False   # True = hanya admin yang boleh membuka tabel ini
    ubah_admin_only = False   # True = semua user boleh melihat & menambah, tetapi edit/hapus hanya admin

    @staticmethod
    def is_admin(user):
        return user is not None and user.get("role") == config.ROLE_OPTIONS[0][0]

    @classmethod
    def scope(cls, user):  # pylint: disable=unused-argument  # noqa: ARG003
        """Pembatas baris yang boleh dilihat user: (kondisi_sql, params). Kosong = semua."""
        return "", ()

    @classmethod
    def boleh(cls, row, user):  # pylint: disable=unused-argument  # noqa: ARG003
        """Apakah user boleh membuka baris ini?"""
        return True

    @classmethod
    def fields_for(cls, user):  # pylint: disable=unused-argument  # noqa: ARG003
        """Field form yang tampil untuk user ini."""
        return cls.fields

    @classmethod
    def list_query(cls):
        return f"SELECT * FROM `{cls.table}`"

    @classmethod
    def all(cls, keyword="", user=None):
        sql, conds, params = cls.list_query(), [], []
        if keyword and cls.search_columns:
            conds.append("(" + " OR ".join(f"`{c}` LIKE %s" for c in cls.search_columns) + ")")
            params += [f"%{keyword}%"] * len(cls.search_columns)
        kondisi, p = cls.scope(user)
        if kondisi:
            conds.append(kondisi)
            params += list(p)
        if conds:
            sql = f"SELECT * FROM ({sql}) AS t WHERE " + " AND ".join(conds)
        return db.fetch_all(f"{sql} ORDER BY `{cls.pk}` DESC", tuple(params))

    @classmethod
    def count(cls, user=None):
        kondisi, p = cls.scope(user)
        sql = f"SELECT COUNT(*) AS n FROM `{cls.table}`" + (f" WHERE {kondisi}" if kondisi else "")
        hasil = db.fetch_one(sql, tuple(p))
        return hasil["n"] if hasil else 0

    @classmethod
    def find(cls, pk_value, user=None):
        row = db.fetch_one(f"SELECT * FROM `{cls.table}` WHERE `{cls.pk}` = %s", (pk_value,))
        if row and user is not None and not cls.boleh(row, user):
            return None
        return row

    @classmethod
    def prepare(cls, form, files=None, old=None, user=None):  # pylint: disable=unused-argument  # noqa: ARG003
        """Ambil & validasi data dari form. Subclass boleh menambah logika (polymorphism)."""
        data = {}
        for f in cls.fields_for(user):
            if f.virtual:
                continue
            if old is not None and f.readonly_on_edit:
                continue
            data[f.name] = f.read(form)
        return data

    @classmethod
    def insert(cls, data):
        cols = ", ".join(f"`{k}`" for k in data)
        marks = ", ".join(["%s"] * len(data))
        return db.execute(f"INSERT INTO `{cls.table}` ({cols}) VALUES ({marks})", tuple(data.values()))

    @classmethod
    def update(cls, pk_value, data):
        data = {k: v for k, v in data.items() if k != cls.pk}
        sets = ", ".join(f"`{k}` = %s" for k in data)
        db.execute(f"UPDATE `{cls.table}` SET {sets} WHERE `{cls.pk}` = %s",
                   tuple(data.values()) + (pk_value,))

    @classmethod
    def delete(cls, pk_value):
        db.execute(f"DELETE FROM `{cls.table}` WHERE `{cls.pk}` = %s", (pk_value,))


# ---------------------------------------------------------------- helper opsi select
def _opsi_mahasiswa():
    rows = db.fetch_all("SELECT nim, nama_lengkap FROM mahasiswa ORDER BY nim")
    return [(r["nim"], f'{r["nim"]} - {r["nama_lengkap"]}') for r in rows]


def _opsi_kategori():
    rows = db.fetch_all("SELECT id_kategori, nama_kategori FROM kategori_dokumen ORDER BY nama_kategori")
    return [(r["id_kategori"], r["nama_kategori"]) for r in rows]


# ---------------------------------------------------------------- Mahasiswa
class Mahasiswa(BaseModel):
    admin_only = True
    key, title, table, pk, pk_auto = "mahasiswa", "Data Mahasiswa", "mahasiswa", "nim", False
    fields = [
        Field("nim", "NIM", required=True, readonly_on_edit=True),
        Field("nama_lengkap", "Nama Lengkap", required=True),
        Field("prodi", "Program Studi", required=True),
        Field("angkatan", "Angkatan", tipe="number", required=True),
        Field("email", "Email", tipe="email"),
        Field("no_hp", "No. HP"),
    ]
    list_columns = [("nim", "NIM"), ("nama_lengkap", "Nama"), ("prodi", "Prodi"),
                    ("angkatan", "Angkatan"), ("email", "Email"), ("no_hp", "No. HP")]
    search_columns = ["nim", "nama_lengkap", "prodi"]


# ---------------------------------------------------------------- Kategori
class KategoriDokumen(BaseModel):
    ubah_admin_only = True
    key, title, table, pk = "kategori", "Kategori Dokumen", "kategori_dokumen", "id_kategori"
    fields = [
        Field("nama_kategori", "Nama Kategori", required=True),
        Field("deskripsi", "Deskripsi", tipe="textarea"),
    ]
    list_columns = [("id_kategori", "ID"), ("nama_kategori", "Nama Kategori"), ("deskripsi", "Deskripsi")]
    search_columns = ["nama_kategori", "deskripsi"]


# ---------------------------------------------------------------- User
class User(BaseModel):
    admin_only = True
    key, title, table, pk = "users", "Data Pengguna", "users", "id_user"
    fields = [
        Field("username", "Username", required=True),
        Field("password", "Password", tipe="password", required=True, virtual=True),
        Field("role", "Role", tipe="select", required=True, options=lambda: config.ROLE_OPTIONS),
        Field("nim", "NIM (opsional)", tipe="select", options=_opsi_mahasiswa),
        Field("is_active", "Aktif", tipe="checkbox", default=1),
    ]
    list_columns = [("id_user", "ID"), ("username", "Username"), ("role", "Role"),
                    ("nim", "NIM"), ("is_active", "Aktif"), ("created_at", "Dibuat")]
    search_columns = ["username", "role", "nim"]

    @classmethod
    def list_query(cls):  # password_hash tidak ditampilkan
        return "SELECT id_user, username, role, nim, is_active, created_at FROM users"

    @classmethod
    def prepare(cls, form, files=None, old=None, user=None):
        data = super().prepare(form, files, old, user)
        password = form.get("password", "")
        if password:
            data["password_hash"] = generate_password_hash(password)
        elif old is None:
            raise ValueError("Password wajib diisi.")
        if old is None:
            data["created_at"] = datetime.now()
        return data

    @classmethod
    def authenticate(cls, username, password):
        row = db.fetch_one("SELECT * FROM users WHERE username = %s", (username,))
        if row and row["is_active"] and check_password_hash(row["password_hash"], password):
            return row
        return None


# ---------------------------------------------------------------- Arsip Dokumen
class ArsipDokumen(BaseModel):
    key, title, table, pk = "arsip", "Arsip Dokumen", "arsip_dokumen", "id_arsip"
    fields = [
        Field("nim", "Mahasiswa", tipe="select", required=True, options=_opsi_mahasiswa),
        Field("id_kategori", "Kategori", tipe="select", required=True, options=_opsi_kategori),
        Field("judul_dokumen", "Judul Dokumen", required=True),
        Field("file", "File Dokumen", tipe="file", required=True, virtual=True),
    ]
    list_columns = [("id_arsip", "ID"), ("nim", "NIM"), ("nama_lengkap", "Mahasiswa"),
                    ("nama_kategori", "Kategori"), ("judul_dokumen", "Judul"),
                    ("tipe_file", "Tipe"), ("tanggal_upload", "Tanggal Upload")]
    search_columns = ["judul_dokumen", "nim", "nama_lengkap", "nama_kategori"]

    @classmethod
    def scope(cls, user):
        if cls.is_admin(user):
            return "", ()
        return "`nim` = %s", ((user or {}).get("nim"),)

    @classmethod
    def boleh(cls, row, user):
        if cls.is_admin(user):
            return True
        nim = (user or {}).get("nim")
        return bool(nim) and str(row.get("nim")) == str(nim)

    @classmethod
    def fields_for(cls, user):
        if cls.is_admin(user):
            return cls.fields
        return [f for f in cls.fields if f.name != "nim"]   # mahasiswa tidak memilih pemilik

    @classmethod
    def list_query(cls):
        return ("SELECT a.*, m.nama_lengkap, k.nama_kategori FROM arsip_dokumen a "
                "LEFT JOIN mahasiswa m ON a.nim = m.nim "
                "LEFT JOIN kategori_dokumen k ON a.id_kategori = k.id_kategori")

    @classmethod
    def prepare(cls, form, files=None, old=None, user=None):
        data = super().prepare(form, files, old, user)
        if not cls.is_admin(user):
            if not (user and user.get("nim")):
                raise ValueError("Akun ini belum dihubungkan ke data mahasiswa. Hubungi admin.")
            data["nim"] = user["nim"]
        now = datetime.now()

        upload = files.get("file") if files else None
        if upload and upload.filename:
            ext = upload.filename.rsplit(".", 1)[-1].lower() if "." in upload.filename else ""
            if ext not in config.ALLOWED_EXT:
                raise ValueError("Tipe file tidak diizinkan: " + ", ".join(sorted(config.ALLOWED_EXT)))
            server_name = f"{uuid4().hex}.{ext}"
            upload.save(os.path.join(config.UPLOAD_FOLDER, server_name))
            data.update(
                nama_file_asli=upload.filename,
                nama_file_server=server_name,
                tipe_file=ext,
                ukuran_file=os.path.getsize(os.path.join(config.UPLOAD_FOLDER, server_name)),
            )
            if old:
                cls._hapus_file(old["nama_file_server"])
        elif old is None:
            raise ValueError("File dokumen wajib diunggah.")

        if old is None:
            data["tanggal_upload"] = now
        data["updated_at"] = now
        return data

    @classmethod
    def delete(cls, pk_value):
        old = cls.find(pk_value)
        super().delete(pk_value)
        if old:
            cls._hapus_file(old["nama_file_server"])

    @staticmethod
    def _hapus_file(nama):
        try:
            os.remove(os.path.join(config.UPLOAD_FOLDER, nama))
        except (OSError, TypeError):
            pass


MODELS = {m.key: m for m in (ArsipDokumen, Mahasiswa, KategoriDokumen, User)}
