import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "smartpos.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def init_database():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())

        # INSERT OR IGNORE mencegah duplikasi seed data jika init_db.py dijalankan berulang
        seed_produk = [
            ("PRD-001", "Kopi Susu Gula Aren", "Minuman", 18000, 35),
            ("PRD-002", "Matcha Latte Dingin", "Minuman", 22000, 25),
            ("PRD-003", "Roti Bakar Cokelat Keju", "Makanan", 15000, 20),
            ("PRD-004", "Kentang Goreng Original", "Snack", 14000, 30),
            ("PRD-005", "Air Mineral 600ml", "Minuman", 5000, 60),
            ("PRD-006", "Nasi Ayam Teriyaki", "Makanan", 28000, 18),
        ]

        conn.executemany(
            """
            INSERT OR IGNORE INTO produk (kode_produk, nama_produk, kategori, harga, stok)
            VALUES (?, ?, ?, ?, ?)
            """,
            seed_produk,
        )

        conn.commit()
        print("Database 'smartpos.db' siap digunakan tanpa duplikasi data awal.")
    except Exception as exc:
        conn.rollback()
        print(f"Gagal menginisialisasi database: {exc}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_database()