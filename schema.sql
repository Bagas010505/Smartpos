PRAGMA foreign_keys = ON;

-- Tabel master produk: harga disimpan sebagai INTEGER Rupiah dan kode_produk unik
CREATE TABLE IF NOT EXISTS produk (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_produk TEXT NOT NULL UNIQUE,
    nama_produk TEXT NOT NULL,
    kategori TEXT NOT NULL DEFAULT 'Umum',
    harga INTEGER NOT NULL CHECK (harga >= 0),
    stok INTEGER NOT NULL DEFAULT 0 CHECK (stok >= 0),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Tabel header transaksi: menyimpan subtotal, diskon, total bayar, dan pembayaran
CREATE TABLE IF NOT EXISTS transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_transaksi TEXT NOT NULL UNIQUE,
    tanggal TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    subtotal INTEGER NOT NULL CHECK (subtotal >= 0),
    diskon INTEGER NOT NULL DEFAULT 0 CHECK (diskon >= 0),
    total_bayar INTEGER NOT NULL CHECK (total_bayar >= 0),
    uang_diterima INTEGER NOT NULL CHECK (uang_diterima >= 0),
    kembalian INTEGER NOT NULL CHECK (kembalian >= 0)
);

-- Tabel detail transaksi: menyimpan snapshot nama dan harga satuan saat transaksi terjadi
CREATE TABLE IF NOT EXISTS detail_transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaksi_id INTEGER NOT NULL,
    produk_id INTEGER NOT NULL,
    nama_produk_snapshot TEXT NOT NULL,
    harga_satuan_snapshot INTEGER NOT NULL CHECK (harga_satuan_snapshot >= 0),
    qty INTEGER NOT NULL CHECK (qty > 0),
    subtotal_item INTEGER NOT NULL CHECK (subtotal_item >= 0),
    FOREIGN KEY (transaksi_id) REFERENCES transaksi(id) ON DELETE CASCADE,
    FOREIGN KEY (produk_id) REFERENCES produk(id) ON DELETE RESTRICT
);