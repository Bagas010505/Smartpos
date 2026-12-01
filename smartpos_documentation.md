# SmartPOS — Sistem Kasir Lokal Berbasis Flask dan SQLite

## 1. Identitas Aplikasi & Mahasiswa
- **Nama Aplikasi:** SmartPOS
- **Mata Kuliah:** Automation System
- **Teknologi:** Python, Flask, SQLite3 (`sqlite3` murni tanpa ORM), Jinja2, Bootstrap 5, `openpyxl`
- **Repositori:** `https://github.com/Bagas010505/Smartpos`
- **Penyusun:** Bagas (sesuaikan nama dan anggota kelompok jika ada)

## 2. Fitur yang Ditambahkan
- **Filter Produk Berdasarkan Rentang Harga & Pencarian:** Pencarian kata kunci (`LIKE`) pada kode, nama, dan kategori produk serta filter harga minimum dan maksimum (`>=` / `<=`).
- **5 Produk Terlaris:** Menampilkan peringkat 5 produk terlaris beserta jumlah terjual dan omzet menggunakan `SUM()`, `GROUP BY`, `INNER JOIN`, `ORDER BY`, dan `LIMIT 5`.
- **Diskon Transaksi dengan Validasi Backend:** Validasi diskon agar tidak bernilai negatif dan tidak melebihi subtotal, serta validasi kecukupan stok dan pembayaran di backend.
- **Export Excel Multi-Worksheet:** Mengekspor laporan ke file `.xlsx` dengan worksheet **Riwayat Transaksi** dan **Rekap Penjualan Produk**.
- **Backup Database SQLite:** Membuat salinan database secara aman menggunakan `sqlite3.Connection.backup()`.
- **Konfirmasi Hapus, Empty State, & Pesan Flash:** Konfirmasi sebelum menghapus produk, tampilan kosong saat data/filter tidak ditemukan, serta pesan status berhasil atau gagal.

## 3. Perubahan Database
- Tabel `produk`: menyimpan `id`, `kode_produk` (`UNIQUE`), `nama_produk`, `kategori`, `harga`, `stok`, dan `dibuat_pada`.
- Tabel `transaksi`: menyimpan `id`, `kode_transaksi` (`UNIQUE`), `subtotal`, `diskon`, `total_bayar`, `uang_diterima`, `kembalian`, dan `waktu_transaksi`.
- Tabel `detail_transaksi`: menyimpan `id`, `transaksi_id`, `produk_id`, `nama_produk_snapshot`, `harga_satuan_snapshot`, `qty`, dan `subtotal_item` dengan relasi foreign key.

## 4. Query SQL Penting yang Digunakan
- **Pencarian & Filter Produk (Parameterized Query `?`):**
  ```sql
  SELECT id, kode_produk, nama_produk, kategori, harga, stok
  FROM produk
  WHERE 1=1
    AND (kode_produk LIKE ? OR nama_produk LIKE ? OR kategori LIKE ?)
    AND harga >= ?
    AND harga <= ?
  ORDER BY kode_produk ASC;
  ```
- **5 Produk Terlaris (`SUM`, `GROUP BY`, `INNER JOIN`, `ORDER BY`, `LIMIT`):**
  ```sql
  SELECT
      dt.nama_produk_snapshot AS nama_produk,
      SUM(dt.qty) AS total_terjual,
      SUM(dt.subtotal_item) AS total_omzet
  FROM detail_transaksi dt
  INNER JOIN transaksi t ON t.id = dt.transaksi_id
  GROUP BY dt.produk_id, dt.nama_produk_snapshot
  ORDER BY total_terjual DESC, total_omzet DESC
  LIMIT 5;
  ```
- **Transaksi Atomik & Pengurangan Stok:** Menggunakan `BEGIN IMMEDIATE`, `INSERT` ke `transaksi` dan `detail_transaksi`, `UPDATE produk SET stok = stok - ? WHERE id = ?`, serta `commit()` jika sukses atau `rollback()` jika terjadi kegagalan.

## 5. Cara Instalasi dan Menjalankan Aplikasi
1. Buka terminal di folder proyek `smartpos`.
2. Buat dan aktifkan virtual environment:
   - Windows:
     ```powershell
     python -m venv .venv
     .venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
3. Instal dependensi:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Inisialisasi database dan seed data awal (aman dijalankan berulang tanpa duplikasi):
   ```bash
   python init_db.py
   ```
5. Jalankan aplikasi Flask:
   ```bash
   python app.py
   ```
6. Buka browser pada alamat `http://127.0.0.1:5000`.

## 6. Cara Menguji Fitur Utama & Bukti Pengujian
Jalankan seluruh skenario berikut pada aplikasi lokal `http://127.0.0.1:5000`:

| No | Skenario Pengujian | Langkah / Input Singkat | Hasil Diharapkan | Status | Bukti |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | Database dibuat dari awal | Hapus `smartpos.db` lama lalu jalankan `python init_db.py` | File `smartpos.db` dan tabel (`produk`, `transaksi`, `detail_transaksi`) terbentuk | Berhasil | Output terminal `init_db.py` |
| 2 | Seed data berulang tanpa duplikasi | Jalankan `python init_db.py` lebih dari sekali | Jumlah produk awal tetap 8 item, tidak ada baris ganda | Berhasil | `Screenshot (2252).png` |
| 3 | CRUD produk | Tambah produk baru, ubah harga/stok, lalu hapus dengan konfirmasi | Data tersimpan, terbarui, dan terhapus di tabel produk | Berhasil | `Screenshot (2252).png` |
| 4 | Kode produk duplikat ditolak | Input kode produk yang sudah ada pada form tambah/edit | Ditolak dengan pesan gagal, data duplikat tidak masuk | Berhasil | Flash message gagal di `/produk` |
| 5 | Pencarian & filter bekerja | Isi kata kunci `q` dan rentang `min_harga` / `max_harga`, klik `Filter` | Tabel hanya menampilkan produk yang sesuai kriteria | Berhasil | `Screenshot (2252).png` |
| 6 | Transaksi > 1 produk berhasil | Tambah baris produk di `/kasir`, isi `Qty` & pembayaran cukup | Transaksi tersimpan beserta seluruh item di `detail_transaksi` | Berhasil | `Screenshot (2253).png`, `Screenshot (2254).png` |
| 7 | Stok berkurang sesuai pembelian | Cek stok produk di `/produk` sebelum dan sesudah transaksi | Stok berkurang tepat sejumlah `Qty` yang dibeli | Berhasil | `Screenshot (2252).png` & `Screenshot (2254).png` |
| 8 | Stok tidak mencukupi ditolak | Masukkan `Qty` melebihi stok produk yang tersedia | Transaksi ditolak, pesan gagal tampil, stok tidak berubah | Berhasil | Flash message gagal di `/kasir` |
| 9 | Pembayaran kurang ditolak | Isi `Uang Diterima` lebih kecil dari `Total Bayar` | Transaksi ditolak, pesan gagal tampil, transaksi batal | Berhasil | Flash message gagal di `/kasir` |
| 10 | Rollback saat proses gagal | Picu kegagalan/validasi gagal di tengah transaksi kasir | Perubahan di-`rollback()`, tidak ada data setengah jadi | Berhasil | Log / flash message di `/kasir` |
| 11 | Riwayat simpan nama & harga saat transaksi | Buka `/riwayat` setelah transaksi & migrasi `waktu_transaksi` | Nama dan harga snapshot transaksi tampil sesuai saat transaksi | Berhasil | `Screenshot (2254).png` & uji `/riwayat` |
| 12 | Export Excel dapat dibuka | Klik `Export Excel` lalu buka file `.xlsx` yang terunduh | File Excel terbuka normal berisi sheet riwayat & rekap produk | Berhasil | `laporan_smartpos_20261201_212154.xlsx` |
| 13 | Backup DB dibuat & diunduh | Klik `Backup DB` lalu periksa file `.db` hasil unduhan | File backup SQLite valid terbentuk dan bisa diunduh | Berhasil | `backup_smartpos_20261201_212246.db` |
| 14 | Semua menu utama tanpa error | Akses `/`, `/produk`, `/kasir`, `/riwayat`, `/export/excel`, `/backup/db` | Seluruh halaman dan fitur merespons normal tanpa error | Berhasil | `Screenshot (2251).png`–`Screenshot (2254).png` |

## 7. Screenshot Hasil Aplikasi
- **Dashboard (`/`):** `Screenshot (2251).png` — menampilkan ringkasan jumlah produk, jumlah transaksi, pendapatan bersih, dan tabel 5 produk terlaris.
- **Manajemen Produk (`/produk`):** `Screenshot (2252).png` — menampilkan pencarian, filter harga minimum/maksimum, tombol tambah/filter/reset, serta tabel daftar produk.
- **Transaksi Kasir (`/kasir`):** `Screenshot (2253).png` — menampilkan pemilihan produk, jumlah (`Qty`), tambah baris produk, diskon transaksi, dan uang diterima.
- **Riwayat Transaksi (`/riwayat`):** `Screenshot (2254).png` — menampilkan rincian item transaksi, subtotal, diskon, total bayar, uang diterima, dan kembalian.

## 8. Kendala yang Ditemukan dan Solusinya
- **Error `no such column: waktu_transaksi` pada `/riwayat`:** Database SQLite lama belum memiliki kolom `waktu_transaksi` pada tabel `transaksi` karena `CREATE TABLE IF NOT EXISTS` tidak mengubah tabel yang sudah ada. Solusinya adalah menjalankan skrip migrasi untuk menambahkan kolom `waktu_transaksi` dan mengisi nilai default-nya, atau membuat ulang database menggunakan `init_db.py`.
- **SyntaxError tanda kutip saat menjalankan perintah satu baris di PowerShell:** Karakter kutip pada argumen baris perintah terpotong oleh parser PowerShell. Solusinya adalah menjalankan skrip Python melalui file atau heredoc/skrip terpisah tanpa escaping kutip yang rumit.

## 9. Pembagian Tugas Anggota Kelompok
- **Bagas:** Pengembangan backend Flask & query SQLite, perancangan skema database, pembuatan antarmuka HTML/Bootstrap, pengujian skenario aplikasi, serta penyusunan dokumentasi dan unggahan repositori GitHub.

## 10. Pertanyaan Refleksi
1. **Mengapa harga pada `detail_transaksi` perlu disimpan ulang?** Agar riwayat transaksi dan laporan omzet tetap akurat sesuai harga saat transaksi terjadi meskipun harga pada tabel `produk` diubah di kemudian hari.
2. **Apa perbedaan `commit()` dan `rollback()`?** `commit()` menyimpan permanen seluruh perubahan dalam transaksi ke database, sedangkan `rollback()` membatalkan seluruh perubahan yang belum di-commit apabila terjadi error atau validasi gagal.
3. **Mengapa input pengguna harus menggunakan parameterized query?** Agar nilai input dipisahkan dari struktur perintah SQL sehingga mencegah SQL injection dan menangani karakter khusus secara aman.
4. **Mengapa stok harus diperiksa ulang di backend?** Karena nilai stok di tampilan browser bisa sudah berubah atau dimanipulasi pengguna; validasi ulang di backend mencegah transaksi melebihi stok aktual di database.
5. **Apa manfaat `INNER JOIN` pada aplikasi ini?** Menghubungkan data antara `detail_transaksi` dan `transaksi` agar agregasi penjualan dan laporan merujuk pada transaksi yang valid dan saling berelasi.
6. **Apa risiko menyalin database aktif menggunakan copy file biasa?** Menyalin file `.db` secara langsung saat penulisan atau transaksi berlangsung berisiko menghasilkan salinan yang tidak konsisten atau rusak; `sqlite3.Connection.backup()` menyalin data melalui API SQLite secara aman.
7. **Fitur apa yang paling sulit dibuat dan mengapa?** Proses transaksi kasir multi-item dengan validasi stok, diskon, perhitungan pembayaran, pengurangan stok, dan `rollback()` atomik karena seluruh langkah harus gagal atau berhasil bersamaan tanpa meninggalkan data setengah jadi.
8. **Jika aplikasi dikembangkan untuk banyak kasir, apa yang perlu diperbaiki?** Menambahkan pencatatan identitas kasir/pengguna per transaksi, penanganan konkurensi/locking transaksi yang lebih matang, serta audit log perubahan data.