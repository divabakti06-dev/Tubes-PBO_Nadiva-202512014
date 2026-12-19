import os
from functools import wraps

import mysql.connector
from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_from_directory, session, url_for)

import config
from models import MODELS, ArsipDokumen, BaseModel, User
from ringkasan import Ringkasan

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = config.MAX_CONTENT_LENGTH
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


class ModelView:
    """Pembungkus model untuk satu request: field form disesuaikan dengan user yang login."""

    def __init__(self, model, user):
        self._model, self._user = model, user

    @property
    def fields(self):
        return self._model.fields_for(self._user)

    def __getattr__(self, nama):
        return getattr(self._model, nama)


def get_model(name):
    model = MODELS.get(name)
    if not model:
        abort(404)
    if model.admin_only and not BaseModel.is_admin(session.get("user")):
        abort(403)
    return model


def pastikan_boleh_ubah(model):
    """Tabel bertanda ubah_admin_only: edit & hapus hanya untuk admin."""
    if model.ubah_admin_only and not BaseModel.is_admin(session.get("user")):
        abort(403)


@app.context_processor
def inject_globals():
    user = session.get("user")
    admin = BaseModel.is_admin(user)
    menu = {k: m for k, m in MODELS.items() if admin or not m.admin_only}
    return {"menu": menu, "current_user": user, "is_admin": admin}


# ------------------------------------------------------------ error handler
@app.errorhandler(403)
def forbidden(e):
    """Akses ditolak: tampilkan notifikasi lalu kembali ke dashboard,
    bukan halaman error putih polos bawaan Flask."""
    flash("Anda tidak memiliki izin untuk mengakses halaman tersebut.", "danger")
    return redirect(url_for("dashboard"))


# ------------------------------------------------------------ auth
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        row = User.authenticate(request.form["username"], request.form["password"])
        if row:
            session["user"] = {"id_user": row["id_user"], "username": row["username"],
                               "role": row["role"], "nim": row["nim"]}
            return redirect(url_for("dashboard"))
        flash("Username/password salah atau akun tidak aktif.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ------------------------------------------------------------ dashboard
@app.route("/")
@login_required
def dashboard():
    user = session["user"]
    nim = None if BaseModel.is_admin(user) else (user.get("nim") or "")
    ringkas = Ringkasan()
    return render_template(
        "dashboard.html",
        counts={key: m.count(user) for key, m in MODELS.items()},
        terbaru=ringkas.dokumen_terbaru(4, nim),
        aktivitas=ringkas.aktivitas_unggahan(7, nim),
    )


# ------------------------------------------------------------ CRUD generik
@app.route("/<model_name>")
@login_required
def index(model_name):
    model = get_model(model_name)
    q = request.args.get("q", "").strip()
    return render_template("list.html", model=model, key=model_name, rows=model.all(q, session["user"]), q=q)


@app.route("/<model_name>/tambah", methods=["GET", "POST"])
@login_required
def tambah(model_name):
    model = get_model(model_name)
    if request.method == "POST":
        try:
            data = model.prepare(request.form, request.files, None, session["user"])
            model.insert(data)
            flash("Data berhasil ditambahkan.", "success")
            return redirect(url_for("index", model_name=model_name))
        except (ValueError, mysql.connector.Error) as e:
            flash(str(e), "danger")
            return render_template("form.html", model=ModelView(model, session["user"]), key=model_name, row=request.form.to_dict() or None, is_edit=False)
    return render_template("form.html", model=ModelView(model, session["user"]), key=model_name, row=None, is_edit=False)


@app.route("/<model_name>/<pk>/edit", methods=["GET", "POST"])
@login_required
def edit(model_name, pk):
    model = get_model(model_name)
    pastikan_boleh_ubah(model)
    old = model.find(pk, session["user"])
    if not old:
        abort(404)
    if request.method == "POST":
        try:
            data = model.prepare(request.form, request.files, old, session["user"])
            model.update(pk, data)
            flash("Data berhasil diperbarui.", "success")
            return redirect(url_for("index", model_name=model_name))
        except (ValueError, mysql.connector.Error) as e:
            flash(str(e), "danger")
    return render_template("form.html", model=ModelView(model, session["user"]), key=model_name, row=old, is_edit=True)


@app.route("/<model_name>/<pk>/hapus", methods=["POST"])
@login_required
def hapus(model_name, pk):
    model = get_model(model_name)
    pastikan_boleh_ubah(model)
    if not model.find(pk, session["user"]):
        abort(404)
    try:
        model.delete(pk)
        flash("Data berhasil dihapus.", "success")
    except mysql.connector.Error as e:
        flash(f"Tidak bisa menghapus (kemungkinan masih dipakai data lain): {e}", "danger")
    return redirect(url_for("index", model_name=model_name))


@app.route("/arsip/<pk>/unduh")
@login_required
def unduh(pk):
    row = ArsipDokumen.find(pk, session["user"])
    if not row:
        abort(404)
    return send_from_directory(config.UPLOAD_FOLDER, row["nama_file_server"],
                               as_attachment=True, download_name=row["nama_file_asli"])


if __name__ == "__main__":
    app.run(debug=True)