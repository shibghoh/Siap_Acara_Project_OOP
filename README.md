# Siap Acara V4

Siap Acara adalah aplikasi desktop untuk membantu pemilik dan tim event organizer (EO) mengelola jadwal acara, paket, perlengkapan, pembayaran klien, dan pekerjaan kru. Aplikasi ini dikembangkan untuk proyek UAS Pemrograman Berorientasi Objek.

**Anggota kelompok**  
Moch Alfin Nabiha · Shibghoh Robbani

## Instalasi dan cara menjalankan

Gunakan Windows dengan Python yang menyertakan Tkinter. Langkah berikut menggunakan PowerShell dan virtual environment agar semua paket terpasang pada interpreter yang sama.

1. Clone repositori, lalu buka folder proyek. Jika sudah memiliki folder proyek, buka terminal di folder yang berisi `main.py`.

   ```powershell
   git clone https://github.com/shibghoh/Siap_Acara.git
   cd Siap_Acara
   ```

2. Buat virtual environment dan pasang dependensi.

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install customtkinter pandas
   ```

3. Jalankan aplikasi.

   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```

Untuk pemakaian berikutnya, cukup jalankan perintah pada langkah ketiga. Di VS Code, pilih `.venv\Scripts\python.exe` melalui perintah **Python: Select Interpreter**.

## Panduan penggunaan

Aplikasi dibuka di **Dashboard** dengan sidebar terlihat. Klik **Menu** di kiri atas untuk menyembunyikan atau memunculkan sidebar. Sidebar tetap terbuka saat pengguna berpindah halaman.

| Menu | Cara menggunakan |
| --- | --- |
| **Dashboard** | Lihat proyek aktif, pembayaran yang diterima, sisa tagihan, dan kesiapan acara. Klik tanggal pada kalender untuk melihat jadwal, tim yang tersedia, kru terdaftar, dan sisa stok pada hari tersebut. |
| **Daftar Proyek** | Cari nama klien atau gunakan filter tanggal, pembayaran, status proyek, dan tim. Pilih **Keuangan** atau **Checklist** pada baris proyek yang sudah dikonfirmasi. Geser tabel secara horizontal jika kolom tindakan berada di luar layar. |
| **Input Proyek Baru** | Buka dari sidebar atau tombol **+ Proyek Baru**. Isi data klien dan acara, pilih tim serta paket, lalu tambahkan item gudang jika diperlukan. Periksa total penawaran sebelum klik **Simpan proyek**. |
| **Detail Keuangan** | Pilih proyek terkonfirmasi. Tambahkan belanja eksternal ke tagihan jika diperlukan. Isi total pembayaran yang sudah diterima dan tenggat pelunasan, lalu klik **Simpan Perubahan Pembayaran**. |
| **Checklist Tugas** | Pilih proyek, isi deskripsi tugas, pilih divisi yang bertanggung jawab, lalu klik **+ Tambahkan Tugas**. Gunakan **Ubah Status** untuk memperbarui progres. |
| **Kru & Lapangan** | Pada **Kelola Kru & Honor**, tambahkan kru beserta divisi dan honor, lalu simpan penugasan dengan jam dan instruksi. Gunakan **Catat pembayaran** untuk menandai honor yang sudah dibayarkan. Pada **Tugas Saya**, pilih anggota untuk melihat dan menyelesaikan tugasnya. |
| **Kelola Paket** | Isi nama, harga, kapasitas, dan fasilitas paket. Gunakan **Nonaktifkan** atau **Aktifkan** untuk mengatur paket yang bisa dipilih pada proyek baru. |
| **Cek Stok Gudang** | Masukkan tanggal acara, lalu klik **Cek Sisa Stok**. Stok dihitung berdasarkan pemakaian perlengkapan dari proyek terkonfirmasi pada tanggal tersebut. |

### Contoh alur kerja

1. Buka **Daftar Proyek** dan pilih **+ Proyek Baru**.
2. Isi tanggal acara dalam format `YYYY-MM-DD`, misalnya `2027-01-09`. Isi nominal rupiah dengan angka saja, misalnya `5000000`. Masukkan `0` pada pagu anggaran jika klien belum menetapkan batas.
3. Pilih paket sesuai kapasitas peserta dan tim yang tersedia. Saat menyimpan, aplikasi memeriksa kapasitas, anggaran, bentrok jadwal tim, dan stok untuk tanggal acara.
4. Buka **Keuangan** dari baris proyek. Jika DP Rp2.000.000 disusul cicilan Rp1.000.000, isi kolom **Total Uang Masuk / Sudah Dibayar** dengan `3000000`. Kolom tersebut menyimpan total akumulasi pembayaran.
5. Tambahkan checklist, tugaskan kru, lalu tandai pekerjaan yang selesai. Daftar Proyek menampilkan persentase kesiapan berdasarkan checklist proyek.

Status **pembayaran** menunjukkan pelunasan klien. Status **proyek** menunjukkan hasil konfirmasi pesanan. Pencatatan honor kru dilakukan terpisah dari pembayaran klien.

## Struktur proyek

| Berkas atau folder | Fungsi |
| --- | --- |
| `main.py` | Titik masuk aplikasi, navigasi, formulir proyek, dan keuangan. |
| `proyek_gui.py` | Dashboard, kalender, tabel proyek, pencarian, dan filter. |
| `operasional_gui.py` | Checklist tugas, kelola paket, dan cek stok gudang. |
| `kru_gui.py` | Pengelolaan kru, honor, penugasan, dan tampilan tugas anggota. |
| `vendor_services.py` | Aturan aplikasi, termasuk validasi proyek, jadwal, stok, dan transaksi. |
| `models.py` | Model pesanan, paket, kru, tugas, dan item tambahan. |
| `penyimpanan_csv.py` | Membaca dan menyimpan data lokal dalam format CSV menggunakan pandas. |
| `tema_siap_acara.json` | Konfigurasi tampilan CustomTkinter. |
| `data_vendor/` | Data paket, pesanan, tugas, dan kru. Berkas `kru.csv` dibuat saat data kru disimpan. |

Antarmuka mengirim tindakan pengguna ke `VendorEO`. Layanan ini memvalidasi tindakan, memperbarui objek proyek, lalu menyimpannya melalui `PenyimpananCSV`. Sistem memakai data lokal di `data_vendor/`.

## Jika aplikasi gagal berjalan

- **`ModuleNotFoundError: No module named 'customtkinter'` atau `'pandas'`**  
  Ulangi langkah pemasangan dependensi, lalu jalankan aplikasi dengan Python dari `.venv`.
- **`py` tidak dikenali**  
  Jika perintah `python` tersedia dan mengarah ke Python yang menyertakan Tkinter, gunakan `python -m venv .venv`.
- **Ingin memeriksa Tkinter**  
  Jalankan `.\.venv\Scripts\python.exe -m tkinter`. Instalasi yang berfungsi akan membuka jendela uji Tkinter.
- **Tombol Keuangan atau Checklist abu-abu**  
  Kedua tindakan tersedia untuk proyek berstatus **Dikonfirmasi**.
