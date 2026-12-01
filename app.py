import io
import sqlite3
from datetime import datetime
from pathlib import Path
from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from openpyxl import Workbook
from openpyxl.styles import Font

app = Flask(__name__)
app.config["SECRET_KEY"] = "smartpos-lokal-secret-key"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "smartpos.db"


def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.template_filter("rupiah")
def format_rupiah(value):
    try:
        return f"Rp {int(value):,}".replace(",", ".")
    except (ValueError, TypeError):
        return "Rp 0"


# ============================================================
# DASHBOARD & 5 PRODUK TERLARIS
# ============================================================
@app.route("/")
def index():
    db = get_db()

    # Ringkasan jumlah transaksi dan total pendapatan bersih
    ringkasan = db.execute(
        """
        SELECT
            COUNT(*) AS total_transaksi,
            COALESCE(SUM(total_bayar), 0) AS total_pendapatan
        FROM transaksi
        """
    ).fetchone()

    total_produk = db.execute(
        "SELECT COUNT(*) AS jumlah FROM produk"
    ).fetchone()["jumlah"]

    # Agregasi 5 produk terlaris menggunakan SUM(), GROUP BY, ORDER BY, dan LIMIT
    produk_terlaris = db.execute(
        """
        SELECT
            nama_produk_snapshot AS nama_produk,
            SUM(qty) AS total_terjual,
            SUM(subtotal_item) AS total_omzet
        FROM detail_transaksi
        GROUP BY nama_produk_snapshot
        ORDER BY total_terjual DESC, total_omzet DESC
        LIMIT 5
        """
    ).fetchall()

    return render_template(
        "index.html",
        ringkasan=ringkasan,
        total_produk=total_produk,
        produk_terlaris=produk_terlaris,
    )


# ============================================================
# CRUD PRODUK, PENCARIAN & FILTER RENTANG HARGA
# ============================================================
@app.route("/produk")
def daftar_produk():
    db = get_db()
    q = request.args.get("q", "").strip()
    min_harga = request.args.get("min_harga", "").strip()
    max_harga = request.args.get("max_harga", "").strip()

    # Filter dinamis dengan parameterized query (?) untuk pencarian dan rentang harga
    sql = "SELECT * FROM produk WHERE 1=1"
    params = []

    if q:
        sql += " AND (kode_produk LIKE ? OR nama_produk LIKE ? OR kategori LIKE ?)"
        pola = f"%{q}%"
        params.extend([pola, pola, pola])

    if min_harga.isdigit():
        sql += " AND harga >= ?"
        params.append(int(min_harga))

    if max_harga.isdigit():
        sql += " AND harga <= ?"
        params.append(int(max_harga))

    sql += " ORDER BY nama_produk ASC"
    produk_list = db.execute(sql, params).fetchall()

    return render_template(
        "produk.html",
        produk_list=produk_list,
        q=q,
        min_harga=min_harga,
        max_harga=max_harga,
    )


@app.route("/produk/tambah", methods=["GET", "POST"])
def tambah_produk():
    if request.method == "POST":
        kode = request.form.get("kode_produk", "").strip().upper()
        nama = request.form.get("nama_produk", "").strip()
        kategori = request.form.get("kategori", "").strip() or "Umum"
        harga_raw = request.form.get("harga", "").strip()
        stok_raw = request.form.get("stok", "").strip()

        if not kode or not nama or not harga_raw.isdigit() or not stok_raw.isdigit():
            flash("Lengkapi kode, nama, harga, dan stok dengan angka bulat yang valid.", "danger")
            return render_template("produk_form.html", mode="Tambah", produk=request.form)

        db = get_db()
        try:
            db.execute(
                """
                INSERT INTO produk (kode_produk, nama_produk, kategori, harga, stok)
                VALUES (?, ?, ?, ?, ?)
                """,
                (kode, nama, kategori, int(harga_raw), int(stok_raw)),
            )
            db.commit()
            flash(f"Produk '{nama}' berhasil ditambahkan.", "success")
            return redirect(url_for("daftar_produk"))
        except sqlite3.IntegrityError:
            db.rollback()
            flash(f"Kode produk '{kode}' sudah digunakan.", "danger")
            return render_template("produk_form.html", mode="Tambah", produk=request.form)

    return render_template("produk_form.html", mode="Tambah", produk={})


@app.route("/produk/edit/<int:produk_id>", methods=["GET", "POST"])
def edit_produk(produk_id):
    db = get_db()
    produk = db.execute("SELECT * FROM produk WHERE id = ?", (produk_id,)).fetchone()
    if not produk:
        flash("Produk tidak ditemukan.", "danger")
        return redirect(url_for("daftar_produk"))

    if request.method == "POST":
        kode = request.form.get("kode_produk", "").strip().upper()
        nama = request.form.get("nama_produk", "").strip()
        kategori = request.form.get("kategori", "").strip() or "Umum"
        harga_raw = request.form.get("harga", "").strip()
        stok_raw = request.form.get("stok", "").strip()

        if not kode or not nama or not harga_raw.isdigit() or not stok_raw.isdigit():
            flash("Input tidak valid. Pastikan harga dan stok berupa bilangan bulat.", "danger")
            return render_template("produk_form.html", mode="Edit", produk=request.form)

        try:
            db.execute(
                """
                UPDATE produk
                SET kode_produk = ?, nama_produk = ?, kategori = ?, harga = ?, stok = ?
                WHERE id = ?
                """,
                (kode, nama, kategori, int(harga_raw), int(stok_raw), produk_id),
            )
            db.commit()
            flash("Data produk berhasil diperbarui.", "success")
            return redirect(url_for("daftar_produk"))
        except sqlite3.IntegrityError:
            db.rollback()
            flash(f"Kode produk '{kode}' sudah dipakai produk lain.", "danger")

    return render_template("produk_form.html", mode="Edit", produk=produk)


@app.route("/produk/hapus/<int:produk_id>", methods=["POST"])
def hapus_produk(produk_id):
    db = get_db()
    try:
        db.execute("DELETE FROM produk WHERE id = ?", (produk_id,))
        db.commit()
        flash("Produk berhasil dihapus.", "success")
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Produk tidak dapat dihapus karena sudah tercatat pada riwayat transaksi.", "danger")
    return redirect(url_for("daftar_produk"))


# ============================================================
# KASIR & TRANSAKSI ATOMIK (COMMIT / ROLLBACK)
# ============================================================
@app.route("/kasir", methods=["GET", "POST"])
def kasir():
    db = get_db()
    produk_tersedia = db.execute(
        "SELECT * FROM produk WHERE stok > 0 ORDER BY nama_produk ASC"
    ).fetchall()

    if request.method == "POST":
        produk_ids = request.form.getlist("produk_id[]")
        qtys = request.form.getlist("qty[]")
        diskon_raw = request.form.get("diskon", "0").strip() or "0"
        uang_raw = request.form.get("uang_diterima", "0").strip()

        if not diskon_raw.isdigit() or not uang_raw.isdigit():
            flash("Diskon dan uang diterima harus berupa angka bulat.", "danger")
            return render_template("kasir.html", produk_list=produk_tersedia)

        diskon = int(diskon_raw)
        uang_diterima = int(uang_raw)

        keranjang = {}
        for pid_str, qty_str in zip(produk_ids, qtys):
            if pid_str.isdigit() and qty_str.isdigit() and int(qty_str) > 0:
                pid = int(pid_str)
                keranjang[pid] = keranjang.get(pid, 0) + int(qty_str)

        if not keranjang:
            flash("Pilih minimal satu produk dengan jumlah minimal 1.", "danger")
            return render_template("kasir.html", produk_list=produk_tersedia)

        try:
            db.execute("BEGIN IMMEDIATE")

            subtotal = 0
            items_valid = []

            # Periksa stok dan harga aktual di backend sebelum melakukan perubahan data
            for pid, qty in keranjang.items():
                row = db.execute(
                    "SELECT id, nama_produk, harga, stok FROM produk WHERE id = ?",
                    (pid,),
                ).fetchone()

                if not row:
                    raise ValueError(f"Produk dengan ID {pid} tidak ditemukan.")
                if row["stok"] < qty:
                    raise ValueError(
                        f"Stok '{row['nama_produk']}' tidak mencukupi (tersedia: {row['stok']}, diminta: {qty})."
                    )

                sub_item = row["harga"] * qty
                subtotal += sub_item
                items_valid.append(
                    {
                        "produk_id": row["id"],
                        "nama_snapshot": row["nama_produk"],
                        "harga_snapshot": row["harga"],
                        "qty": qty,
                        "subtotal_item": sub_item,
                    }
                )

            if diskon < 0 or diskon > subtotal:
                raise ValueError("Diskon tidak boleh negatif atau melebihi subtotal.")

            total_bayar = subtotal - diskon
            if uang_diterima < total_bayar:
                raise ValueError(
                    f"Pembayaran kurang ({format_rupiah(uang_diterima)} dari total {format_rupiah(total_bayar)})."
                )

            kembalian = uang_diterima - total_bayar
            kode_trx = f"TRX-{datetime.now().strftime('%Y%m%d%H%M%S%f')[:17]}"

            cur = db.execute(
                """
                INSERT INTO transaksi (kode_transaksi, subtotal, diskon, total_bayar, uang_diterima, kembalian)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (kode_trx, subtotal, diskon, total_bayar, uang_diterima, kembalian),
            )
            transaksi_id = cur.lastrowid

            for item in items_valid:
                db.execute(
                    """
                    INSERT INTO detail_transaksi
                        (transaksi_id, produk_id, nama_produk_snapshot, harga_satuan_snapshot, qty, subtotal_item)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        transaksi_id,
                        item["produk_id"],
                        item["nama_snapshot"],
                        item["harga_snapshot"],
                        item["qty"],
                        item["subtotal_item"],
                    ),
                )
                db.execute(
                    "UPDATE produk SET stok = stok - ? WHERE id = ?",
                    (item["qty"], item["produk_id"]),
                )

            db.commit()
            flash(
                f"Transaksi {kode_trx} berhasil. Kembalian: {format_rupiah(kembalian)}",
                "success",
            )
            return redirect(url_for("riwayat_transaksi"))

        except Exception as exc:
            db.rollback()
            flash(f"Transaksi dibatalkan: {exc}", "danger")

    return render_template("kasir.html", produk_list=produk_tersedia)


# ============================================================
# RIWAYAT TRANSAKSI (INNER JOIN)
# ============================================================
@app.route("/riwayat")
def riwayat_transaksi():
    db = get_db()

    # INNER JOIN menghubungkan header transaksi dengan detail item yang terjual
    rows = db.execute(
        """
        SELECT
            t.id AS transaksi_id,
            t.kode_transaksi,
            t.tanggal,
            t.subtotal,
            t.diskon,
            t.total_bayar,
            t.uang_diterima,
            t.kembalian,
            d.nama_produk_snapshot,
            d.harga_satuan_snapshot,
            d.qty,
            d.subtotal_item
        FROM transaksi t
        INNER JOIN detail_transaksi d ON t.id = d.transaksi_id
        ORDER BY t.id DESC, d.id ASC
        """
    ).fetchall()

    transaksi_map = {}
    for r in rows:
        tid = r["transaksi_id"]
        if tid not in transaksi_map:
            transaksi_map[tid] = {
                "kode_transaksi": r["kode_transaksi"],
                "tanggal": r["tanggal"],
                "subtotal": r["subtotal"],
                "diskon": r["diskon"],
                "total_bayar": r["total_bayar"],
                "uang_diterima": r["uang_diterima"],
                "kembalian": r["kembalian"],
                "items": [],
            }
        transaksi_map[tid]["items"].append(
            {
                "nama": r["nama_produk_snapshot"],
                "harga": r["harga_satuan_snapshot"],
                "qty": r["qty"],
                "subtotal": r["subtotal_item"],
            }
        )

    return render_template("riwayat.html", transaksi_list=list(transaksi_map.values()))


# ============================================================
# EXPORT EXCEL MULTI-WORKSHEET
# ============================================================
@app.route("/export/excel")
def export_excel():
    db = get_db()
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "Riwayat Transaksi"
    headers1 = [
        "Kode Transaksi",
        "Tanggal",
        "Subtotal (Rp)",
        "Diskon (Rp)",
        "Total Bayar (Rp)",
        "Uang Diterima (Rp)",
        "Kembalian (Rp)",
    ]
    ws1.append(headers1)
    for cell in ws1[1]:
        cell.font = Font(bold=True)

    trx_rows = db.execute(
        """
        SELECT kode_transaksi, tanggal, subtotal, diskon, total_bayar, uang_diterima, kembalian
        FROM transaksi
        ORDER BY id DESC
        """
    ).fetchall()
    for r in trx_rows:
        ws1.append(list(r))

    # Worksheet kedua untuk rekap penjualan per produk
    ws2 = wb.create_sheet(title="Rekap Penjualan Produk")
    headers2 = ["Nama Produk", "Total Terjual (Qty)", "Total Omzet (Rp)"]
    ws2.append(headers2)
    for cell in ws2[1]:
        cell.font = Font(bold=True)

    rekap_rows = db.execute(
        """
        SELECT
            nama_produk_snapshot,
            SUM(qty) AS total_qty,
            SUM(subtotal_item) AS total_omzet
        FROM detail_transaksi
        GROUP BY nama_produk_snapshot
        ORDER BY total_qty DESC
        """
    ).fetchall()
    for r in rekap_rows:
        ws2.append(list(r))

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    filename = f"laporan_smartpos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


# ============================================================
# BACKUP DATABASE AMAN (sqlite3.Connection.backup)
# ============================================================
@app.route("/backup")
def backup_database():
    source_conn = get_db()
    filename = f"backup_smartpos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    temp_path = BASE_DIR / filename

    dest_conn = sqlite3.connect(temp_path)
    try:
        source_conn.backup(dest_conn)
    finally:
        dest_conn.close()

    with open(temp_path, "rb") as f:
        data = io.BytesIO(f.read())

    temp_path.unlink(missing_ok=True)
    data.seek(0)

    return send_file(
        data,
        as_attachment=True,
        download_name=filename,
        mimetype="application/x-sqlite3",
    )


if __name__ == "__main__":
    if not DB_PATH.exists():
        from init_db import init_database
        init_database()
    app.run(host="127.0.0.1", port=5000, debug=True)