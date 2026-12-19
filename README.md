# Tubes-PBO_Nadiva-202512014
<div align="center">
  <h1>📁 Aplikasi Arsip Dokumen</h1>
  <p>
    <strong>Sistem Manajemen Pengarsipan Dokumen Mahasiswa Berbasis Web dengan Konsep Object-Oriented Programming (OOP)</strong>
  </p>

  <!-- Tech Stack Badges -->
  <p>
    <img src="https://shields.io" alt="Python 3.12.7" />
    <img src="https://shields.io" alt="Flask" />
    <img src="https://shields.io" alt="MySQL" />
    <img src="https://shields.io" alt="Bootstrap 5" />
    <img src="https://shields.io" alt="OOP" />
  </p>
</div>

<hr />

## 📑 Daftar Isi

- [Tentang Proyek](#-tentang-proyek)
- [Fitur Utama](#-fitur-utama)
- [Penerapan Konsep OOP](#-penerapan-konsep-oop)
- [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
- [Preview Aplikasi](#-preview-aplikasi)
- [Arsitektur dan Struktur Proyek](#-arsitektur-dan-struktur-proyek)
- [Persyaratan Sistem](#-persyaratan-sistem)
- [Instalasi dan Konfigurasi](#-instalasi-dan-konfigurasi)
- [Cara Menjalankan Aplikasi](#-cara-menjalankan-aplikasi)
- [Dokumentasi](#-dokumentasi)
- [Pengembang](#-pengembang)
- [Lisensi](#-lisensi)

---

## 📖 Tentang Proyek

**Aplikasi Arsip Dokumen** adalah aplikasi berbasis web yang dikembangkan menggunakan bahasa pemrograman **Python**, framework **Flask**, dan database **MySQL** dengan menerapkan paradigma **Object-Oriented Programming (OOP)**.

### Latar Belakang
Dalam kegiatan perkuliahan, dokumen mahasiswa (seperti tugas, materi kuliah, catatan, dan berkas kelompok) sering kali tersebar di berbagai perangkat dan platform sehingga sulit dicari, rentan hilang atau tertimpa versi lain, serta tidak memiliki pencatatan kepemilikan yang terpusat. Selain itu, dokumen mahasiswa bersifat pribadi sehingga memerlukan pembatasan hak akses agar tidak dapat dilihat atau diubah oleh pihak yang tidak berkepentingan.

### Tujuan dan Manfaat
* **Pengelolaan Terpusat:** Menyimpan dan mengelola dokumen mahasiswa dalam satu sistem yang terintegrasi dengan database.
* **Pengelompokan Kategori:** Mempermudah pencarian dokumen berdasarkan kategori tertentu.
* **Privasi & Hak Akses:** Membatasi akses sehingga setiap mahasiswa hanya dapat melihat dan mengelola dokumen miliknya sendiri.
* **Kode Terstruktur (OOP):** Menerapkan 4 pilar OOP (*Abstraction, Encapsulation, Inheritance, Polymorphism*) agar kode mudah dirawat dan dikembangkan.

---

## ✨ Fitur Utama

### 🔐 Autentikasi & Otorisasi
* **Login & Logout Berbasis Session:** Autentikasi pengguna menggunakan verifikasi *password hash* (`werkzeug.security`) dan pengecekan status aktif akun (`is_active`).
* **Pembatasan Hak Akses (Role-Based Access Control):** Pemisahan menu dan izin akses antara peran **Admin** dan **Mahasiswa**, dilengkapi penanganan error HTTP `403 Forbidden` yang mengarahkan pengguna kembali ke dashboard dengan notifikasi peringatan.

### 👨‍💼 Peran Admin
* **Dashboard Ringkasan Global:** Menampilkan total arsip dokumen, jumlah data mahasiswa, jumlah kategori, grafik aktivitas unggahan 7 hari terakhir, dan daftar dokumen terbaru dari seluruh mahasiswa.
* **Manajemen Arsip Dokumen:** Melihat, mencari, mengunggah (atas nama mahasiswa tertentu), mengubah, menghapus, serta mengunduh seluruh dokumen mahasiswa.
* **Manajemen Kategori Dokumen:** Menambah, mengubah, dan menghapus kategori dokumen (dilindungi `ON DELETE RESTRICT` jika kategori masih digunakan).
* **Manajemen Data Mahasiswa:** Menambah, mengubah, dan menghapus data profil mahasiswa (NIM, Nama Lengkap, Prodi, Angkatan, Email, No. HP).
* **Manajemen Data Pengguna:** Mengelola akun pengguna (`username`, *hashing password*, penetapan `role`, penghubungan `NIM`, dan status aktif).

### 🎓 Peran Mahasiswa
* **Dashboard Pribadi:** Menampilkan ringkasan total arsip, grafik aktivitas unggahan 7 hari terakhir, dan dokumen terbaru khusus milik mahasiswa yang sedang login.
* **Manajemen Arsip Dokumen Pribadi:** Mengunggah, mencari, mengubah, menghapus, dan mengunduh dokumen milik sendiri dengan pengisian `NIM` otomatis sesuai akun yang login.
* **Akses Kategori Dokumen:** Melihat daftar kategori dan menambahkan kategori baru (akses ubah/hapus dibatasi khusus Admin).

> **Catatan Pengunggahan File:** Format file yang diizinkan meliputi `pdf`, `doc`, `docx`, `xls`, `xlsx`, `ppt`, `pptx`, `jpg`, `jpeg`, dan `png` dengan ukuran maksimal **10 MB** per file.

---

## 🧩 Penerapan Konsep OOP

Aplikasi ini dirancang secara modular menggunakan 4 konsep utama Object-Oriented Programming:

| Konsep OOP | Implementasi pada Kode |
| :--- | :--- |
| **Abstraction** | Class `Database` (`database.py`) menyembunyikan kompleksitas koneksi MySQL lewat method `fetch_all()`, `fetch_one()`, dan `execute()`. Class `BaseModel` (`models.py`) menyembunyikan query SQL CRUD generik. |
| **Encapsulation** | Konfigurasi database disimpan dalam atribut `_config` dengan method internal `_connect()`. Aturan hak akses dan penghapusan file dienkapsulasi di dalam class `ArsipDokumen` melalui `scope()`, `boleh()`, dan `_hapus_file()`. |
| **Inheritance** | Class `Mahasiswa`, `KategoriDokumen`, `User`, dan `ArsipDokumen` mewarisi atribut dan method CRUD dasar dari class induk `BaseModel`. |
| **Polymorphism** | Method `prepare()` pada `BaseModel` di-*override* oleh class `User` (untuk melakukan *password hashing*) dan `ArsipDokumen` (untuk validasi serta penyimpanan file unggahan) dengan pemanggilan seragam `model.prepare()` di `app.py`. |

---

## 🛠️ Teknologi yang Digunakan

* **Bahasa Pemrograman:** Python 3.12.7
* **Web Framework:** Flask (`>=3.0`)
* **Database & Driver:** MySQL 8.4.3, `mysql-connector-python` (`>=8.4`)
* **Keamanan & Utilitas:** Werkzeug (Password Hashing & File Handling)
* **Frontend:** HTML5, CSS3, Bootstrap 5
* **Lingkungan Pengembangan:** Laragon, phpMyAdmin 5.2.3, Visual Studio Code

---

## 🖼️ Preview Aplikasi

### 1. Halaman Autentikasi
<div align="center">
  <img src="docs/screenshots/01-login.png" alt="Halaman Login" width="75%" /><br />
  <sub><b>Halaman Login</b> — Autentikasi pengguna Admin dan Mahasiswa</sub>
</div>

### 2. Antarmuka Peran Admin
<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/02-dashboard-admin.png" alt="Dashboard Admin" /><br />
      <sub><b>Dashboard Admin</b> — Ringkasan global, grafik unggahan 7 hari, & dokumen terbaru</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/03-arsip-admin.png" alt="Daftar Arsip Dokumen Admin" /><br />
      <sub><b>Arsip Dokumen (Admin)</b> — Kelola, cari, unduh, edit, & hapus semua dokumen</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/04-tambah-arsip-admin.png" alt="Form Tambah Arsip Dokumen" /><br />
      <sub><b>Tambah Arsip Dokumen</b> — Admin dapat memilih mahasiswa pemilik dokumen</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/05-kategori-admin.png" alt="Kategori Dokumen Admin" /><br />
      <sub><b>Kategori Dokumen (Admin)</b> — Pengelolaan daftar kategori dokumen</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/06-data-mahasiswa.png" alt="Data Mahasiswa" /><br />
      <sub><b>Data Mahasiswa (Admin)</b> — Pengelolaan data profil mahasiswa</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/07-data-pengguna.png" alt="Data Pengguna" /><br />
      <sub><b>Data Pengguna (Admin)</b> — Pengelolaan akun, role, NIM, & status aktif</sub>
    </td>
  </tr>
</table>

### 3. Antarmuka Peran Mahasiswa
<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/08-dashboard-mahasiswa.png" alt="Dashboard Mahasiswa" /><br />
      <sub><b>Dashboard Mahasiswa</b> — Ringkasan arsip pribadi & grafik unggahan</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/09-arsip-mahasiswa.png" alt="Arsip Dokumen Mahasiswa" /><br />
      <sub><b>Arsip Dokumen (Mahasiswa)</b> — Hanya menampilkan dokumen milik sendiri</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/10-kategori-mahasiswa.png" alt="Kategori Dokumen Mahasiswa" /><br />
      <sub><b>Kategori Dokumen (Mahasiswa)</b> — Melihat dan menambahkan kategori baru</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/11-pembatasan-akses.png" alt="Halaman Pembatasan Akses" /><br />
      <sub><b>Pembatasan Akses (403)</b> — Notifikasi saat mahasiswa mengakses halaman khusus Admin</sub>
    </td>
  </tr>
</table>

---

## 🏗️ Arsitektur dan Struktur Proyek

### Alur Arsitektur Sistem
```text
Browser (Pengguna) ──► Flask Routes (app.py) ──► Model OOP (models.py) ──► Class Database (database.py) ──► MySQL
                            │                           │
                            ▼                           ▼
                   HTML Templates               Folder uploads/
                    (templates/)               (Berkas Dokumen)
```

### Struktur Direktori
```text
Tubes-PBO_Nadiva-202512014/
├── app.py                # Entry point aplikasi, konfigurasi Flask, routing auth, dashboard, & CRUD generik
├── buat_admin.py         # Script CLI untuk membuat atau mereset akun Admin awal
├── config.py             # Konfigurasi database, secret key, batas ukuran & ekstensi file, serta opsi role
├── database.py           # Class Database (encapsulation & abstraction koneksi MySQL)
├── models.py             # Class Field, BaseModel, dan model turunan (Mahasiswa, KategoriDokumen, User, ArsipDokumen)
