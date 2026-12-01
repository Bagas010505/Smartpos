# SmartPOS — Sistem Kasir Lokal Berbasis Flask dan SQLite

## 1. Identitas Aplikasi & Mahasiswa
- **Nama Aplikasi:** SmartPOS
- **Mata Kuliah:** Automation System
- **Penyusun:** Bagas Prihantoro Putra (NIM: 312310599, Kelas: I231C)
- **Program Studi / Peminatan:** Teknik Informatika — Rekayasa Perangkat Lunak
- **Institusi:** Universitas Pelita Bangsa, Cikarang
- **Teknologi:** Python, Flask (`3.0.3`), SQLite3 (tanpa ORM), `openpyxl` (`3.1.5`), HTML/CSS/Bootstrap

## 2. Pengembangan / Fitur Tambahan yang Dibangun
1. **Filter Produk Berdasarkan Rentang Harga:** Menyaring daftar produk menggunakan kombinasi kata kunci (`LIKE`) dan batas harga minimum serta maksimum (`harga >= ?` dan `harga <= ?`) berbasis *parameterized query*.
2. **Dashboard 5 Produk Terlaris:** Menampilkan peringkat 5 produk dengan kuantitas terjual tertinggi beserta total omzet menggunakan agregasi `SUM()`, `GROUP BY`, `ORDER BY`, dan `LIMIT 5`.
3. **Diskon Transaksi dengan Validasi Backend:** Memvalidasi nominal diskon di sisi server agar berupa bilangan bulat non-negatif dan tidak melebihi `subtotal` sebelum transaksi di-`commit()`.
4. **Export Excel Multi-Worksheet:** Menghasilkan berkas `.xlsx` dengan dua *worksheet*, yaitu `Riwayat Transaksi` dan `Rekap Penjualan Produk`.

## 3. Perubahan / Desain Database (`schema.sql` & `init_db.py`)
- **Tipe Nominal Rupiah:** Seluruh kolom harga, subtotal, diskon, total bayar, uang diterima, dan kembalian menggunakan tipe `INTEGER` dengan batas `CHECK (... >= 0)` untuk menjaga presisi angka bulat Rupiah.
- **Snapshot Detail Transaksi:** Tabel `detail_transaksi` menyimpan `nama_produk_snapshot` dan `harga_satuan_snapshot` saat transaksi berlangsung agar histori penjualan tidak berubah jika data master produk diedit di kemudian hari.
- **Integritas Relasi:** `PRAGMA foreign_keys = ON;` diaktifkan di setiap koneksi; `detail_transaksi.transaksi_id` memakai `ON DELETE CASCADE` dan `detail_transaksi.produk_id` memakai `ON DELETE RESTRICT` agar produk yang sudah tercatat pada riwayat transaksi tidak terhapus sembarangan.
- **Idempotensi Inisialisasi:** `init_db.py` menjalankan `schema.sql` dan mengisi data awal menggunakan `INSERT OR IGNORE` sehingga aman dijalankan berulang tanpa menggandakan data.

## 4. Query SQL Penting
- **Pencarian dan Filter Rentang Harga (`app.py`):**
  ```sql
  SELECT * FROM produk
  WHERE 1=1
    AND (kode_produk LIKE ? OR nama_produk LIKE ? OR kategori LIKE ?)
    AND harga >= ?
    AND harga <= ?
  ORDER BY nama_produk ASC;

Hasil dokumentasi websitenya
# Dashboard
![gambar](Screenshot/SS1.png)
# Data Produk
![gambar](Screenshot/SS2.png)
# Transaksi
![gambar](Screenshot/SS3.png)
# Riwayat Transaksi
![gambar](Screenshot/SS4.png)


