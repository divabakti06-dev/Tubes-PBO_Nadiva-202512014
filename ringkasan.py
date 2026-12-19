from datetime import date, datetime, timedelta

from database import db

HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def _ke_tanggal(nilai):
    return nilai.date() if isinstance(nilai, datetime) else nilai


class Ringkasan:
    """Menyiapkan data tambahan untuk halaman dashboard."""

    def dokumen_terbaru(self, limit=4, nim=None):
        where, params = ("WHERE nim = %s ", (nim,)) if nim is not None else ("", ())
        rows = db.fetch_all(
            "SELECT judul_dokumen, tipe_file, tanggal_upload FROM arsip_dokumen " + where +
            "ORDER BY tanggal_upload DESC, id_arsip DESC LIMIT %s", params + (limit,))
        for r in rows:
            tgl = _ke_tanggal(r["tanggal_upload"])
            if tgl and (date.today() - tgl).days <= 7:
                r["label"] = "Baru"
            else:
                r["label"] = f"{tgl.day} {BULAN[tgl.month - 1]}" if tgl else "-"
        return rows

    def aktivitas_unggahan(self, hari=7, nim=None):
        mulai = date.today() - timedelta(days=hari - 1)
        tambahan, params = (" AND nim = %s", (mulai, nim)) if nim is not None else ("", (mulai,))
        rows = db.fetch_all(
            "SELECT DATE(tanggal_upload) AS tgl, COUNT(*) AS n FROM arsip_dokumen "
            "WHERE DATE(tanggal_upload) >= %s" + tambahan + " GROUP BY DATE(tanggal_upload)", params)
        per_hari = {_ke_tanggal(r["tgl"]): r["n"] for r in rows}
        hasil = []
        for i in range(hari):
            d = mulai + timedelta(days=i)
            hasil.append({"label": HARI[d.weekday()], "n": per_hari.get(d, 0)})
        return hasil
