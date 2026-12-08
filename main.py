from datetime import date
from tkinter import messagebox
import customtkinter as ctk

from models import DIKONFIRMASI
from vendor_services import DIVISI, GUDANG, TIM, VendorEO

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# =====================================================================
# TAB 1: BUAT PROYEK BARU
# =====================================================================
class FrameBuatProyek(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_proyek_dibuat):
        super().__init__(master)
        self.vendor = vendor
        self.on_proyek_dibuat = on_proyek_dibuat
        self.keranjang_item = {}
        self.map_paket = {}

        # Bagi layar menjadi 2 kolom seimbang (Kiri: Data Klien, Kanan: Paket & Item)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- KOLOM KIRI: DATA KLIEN & JADWAL ---
        kiri = ctk.CTkFrame(self)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(10, 6), pady=10)
        kiri.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kiri, text="Data Klien & Jadwal Acara", font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 10))

        ctk.CTkLabel(kiri, text="Nama Klien / Instansi:").grid(row=1, column=0, sticky="w", padx=12)
        self.entry_nama = ctk.CTkEntry(kiri, placeholder_text="Contoh: PT Maju Jaya")
        self.entry_nama.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Tanggal Acara (YYYY-MM-DD):").grid(row=3, column=0, sticky="w", padx=12)
        self.entry_tgl = ctk.CTkEntry(kiri)
        self.entry_tgl.insert(0, date.today().isoformat())
        self.entry_tgl.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Lokasi Acara:").grid(row=5, column=0, sticky="w", padx=12)
        self.entry_lokasi = ctk.CTkEntry(kiri, placeholder_text="Contoh: Gedung Serbaguna")
        self.entry_lokasi.grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Jumlah Peserta (Orang):").grid(row=7, column=0, sticky="w", padx=12)
        self.entry_peserta = ctk.CTkEntry(kiri, placeholder_text="Contoh: 100")
        self.entry_peserta.grid(row=8, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Pilih Tim Pelaksana EO:").grid(row=9, column=0, sticky="w", padx=12)
        daftar_tim = [f"{kode} - {nama}" for kode, nama in TIM.items()]
        self.menu_tim = ctk.CTkOptionMenu(kiri, values=daftar_tim)
        self.menu_tim.grid(row=10, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Pagu Anggaran Klien (Rp, 0 = bebas):").grid(row=11, column=0, sticky="w", padx=12)
        self.entry_anggaran = ctk.CTkEntry(kiri)
        self.entry_anggaran.insert(0, "0")
        self.entry_anggaran.grid(row=12, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="DP / Dibayar Awal (Rp):").grid(row=13, column=0, sticky="w", padx=12)
        self.entry_dp = ctk.CTkEntry(kiri)
        self.entry_dp.insert(0, "0")
        self.entry_dp.grid(row=14, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Tenggat Pelunasan (YYYY-MM-DD):").grid(row=15, column=0, sticky="w", padx=12)
        self.entry_tenggat = ctk.CTkEntry(kiri)
        self.entry_tenggat.insert(0, date.today().isoformat())
        self.entry_tenggat.grid(row=16, column=0, sticky="ew", padx=12, pady=(0, 12))

        # --- KOLOM KANAN: PAKET & PERLENGKAPAN TAMBAHAN ---
        kanan = ctk.CTkFrame(self)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(6, 10), pady=10)
        kanan.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kanan, text="Paket Dasar & Perlengkapan Tambahan", font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 10))

        ctk.CTkLabel(kanan, text="Pilih Paket Dasar:").grid(row=1, column=0, sticky="w", padx=12)
        self.menu_paket = ctk.CTkOptionMenu(
            kanan, values=["Memuat..."], command=self.update_ringkasan
        )
        self.menu_paket.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 4))

        self.label_fasilitas = ctk.CTkLabel(
            kanan, text="Termasuk: -", text_color="gray30", wraplength=380, justify="left"
        )
        self.label_fasilitas.grid(row=3, column=0, sticky="w", padx=12, pady=(0, 10))

        ctk.CTkLabel(kanan, text="Tambah Perlengkapan / Layanan Gudang:").grid(row=4, column=0, sticky="w", padx=12)
        self.menu_gudang = ctk.CTkOptionMenu(kanan, values=list(GUDANG.keys()))
        self.menu_gudang.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 6))

        baris_qty = ctk.CTkFrame(kanan, fg_color="transparent")
        baris_qty.grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 6))
        baris_qty.grid_columnconfigure(0, weight=1)

        self.entry_qty = ctk.CTkEntry(baris_qty, placeholder_text="Jumlah")
        self.entry_qty.insert(0, "1")
        self.entry_qty.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(baris_qty, text="+ Tambah Item", width=120, command=self.tambah_item).grid(row=0, column=1)

        self.box_item = ctk.CTkTextbox(kanan, height=120)
        self.box_item.grid(row=7, column=0, sticky="ew", padx=12, pady=(0, 6))
        self.box_item.configure(state="disabled")

        ctk.CTkButton(
            kanan, text="Reset Item Tambahan", fg_color="gray", command=self.reset_item
        ).grid(row=8, column=0, sticky="ew", padx=12, pady=(0, 12))

        self.label_total = ctk.CTkLabel(
            kanan, text="Total: Rp0", font=ctk.CTkFont(size=16, weight="bold")
        )
        self.label_total.grid(row=9, column=0, sticky="w", padx=12, pady=(4, 10))

        ctk.CTkButton(
            kanan, text="SIMPAN PROYEK", height=38,
            fg_color="green", hover_color="darkgreen", command=self.simpan_proyek
        ).grid(row=10, column=0, sticky="ew", padx=12, pady=(0, 12))

        self.muat_opsi_paket()

    def muat_opsi_paket(self):
        self.map_paket = {
            f"{p.nama} (Maks {p.kapasitas} org | Rp{p.harga:,})": p
            for p in self.vendor.paket.values() if p.aktif
        }
        pilihan = list(self.map_paket.keys())
        if pilihan:
            self.menu_paket.configure(values=pilihan)
            self.menu_paket.set(pilihan[0])
        else:
            self.menu_paket.configure(values=["Tidak ada paket aktif"])
            self.menu_paket.set("Tidak ada paket aktif")
        self.update_ringkasan()

    def update_ringkasan(self, _=None):
        paket = self.map_paket.get(self.menu_paket.get())
        self.label_fasilitas.configure(
            text=f"Termasuk: {paket.fasilitas}" if paket else "Aktifkan paket dulu di tab Kelola Paket."
        )

        self.box_item.configure(state="normal")
        self.box_item.delete("1.0", "end")
        total_item = 0
        for nama, qty in self.keranjang_item.items():
            subtotal = GUDANG[nama][0] * qty
            total_item += subtotal
            self.box_item.insert("end", f"- {nama} ({qty}x) = Rp{subtotal:,}\n")
        if not self.keranjang_item:
            self.box_item.insert("end", "(Belum ada item tambahan)")
        self.box_item.configure(state="disabled")

        total = (paket.harga if paket else 0) + total_item
        self.label_total.configure(text=f"Total Penawaran: Rp{total:,}")

    def tambah_item(self):
        try:
            qty = int(self.entry_qty.get())
            if qty < 1:
                raise ValueError("Jumlah minimal 1.")
            nama = self.menu_gudang.get()
            self.keranjang_item[nama] = self.keranjang_item.get(nama, 0) + qty
            self.update_ringkasan()
        except ValueError as err:
            messagebox.showerror("Input Salah", str(err))

    def reset_item(self):
        self.keranjang_item.clear()
        self.update_ringkasan()

    def simpan_proyek(self):
        try:
            paket = self.map_paket.get(self.menu_paket.get())
            if paket is None:
                raise ValueError("Pilih paket aktif terlebih dahulu.")

            proyek = self.vendor.terima_proyek(
                self.entry_nama.get().strip(),
                self.entry_tgl.get().strip(),
                self.entry_lokasi.get().strip(),
                int(self.entry_peserta.get()),
                paket.id,
                self.menu_tim.get().split(" - ")[0],
                int(self.entry_anggaran.get() or "0"),
                int(self.entry_dp.get() or "0"),
                self.entry_tenggat.get().strip(),
                self.keranjang_item,
            )

            messagebox.showinfo("Berhasil", f"Proyek '{proyek.nama_pelanggan}' berhasil disimpan!")
            self.entry_nama.delete(0, "end")
            self.entry_lokasi.delete(0, "end")
            self.entry_peserta.delete(0, "end")
            self.keranjang_item.clear()
            self.update_ringkasan()
            self.on_proyek_dibuat(proyek.id_pesanan)
        except ValueError as err:
            messagebox.showerror("Gagal Menyimpan", str(err))


# =====================================================================
# TAB 2: DAFTAR PROYEK MASUK
# =====================================================================
class FrameDaftarProyek(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_buka_keuangan, on_buka_checklist):
        super().__init__(master)
        self.vendor = vendor
        self.on_buka_keuangan = on_buka_keuangan
        self.on_buka_checklist = on_buka_checklist
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self, text="Daftar Seluruh Proyek Masuk", font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 8))

        self.wadah_list = ctk.CTkFrame(self)
        self.wadah_list.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.wadah_list.grid_columnconfigure(0, weight=1)

    def refresh(self):
        for widget in self.wadah_list.winfo_children():
            widget.destroy()

        daftar = list(self.vendor.pesanan.values())
        if not daftar:
            ctk.CTkLabel(self.wadah_list, text="Belum ada proyek tercatat.").grid(
                row=0, column=0, padx=12, pady=12
            )
            return

        for baris, p in enumerate(daftar):
            progres = p.get_todo_list().hitung_progres()
            info = (
                f"#{p.id_pesanan} | {p.nama_pelanggan} ({p.tanggal_acara} - {p.lokasi})\n"
                f"Paket: {p.nama_paket} | Tim: {p.tim} | Total: Rp{p.total_tagihan:,} "
                f"| Bayar: {p.status_bayar} | Kesiapan: {progres:.0f}%"
            )
            ctk.CTkLabel(self.wadah_list, text=info, justify="left").grid(
                row=baris, column=0, sticky="w", padx=12, pady=8
            )

            # Tombol pintas untuk langsung lompat ke Tab Keuangan atau Tab Checklist
            ctk.CTkButton(
                self.wadah_list, text="Detail Keuangan", width=120,
                command=lambda pid=p.id_pesanan: self.on_buka_keuangan(pid)
            ).grid(row=baris, column=1, padx=4, pady=8)

            ctk.CTkButton(
                self.wadah_list, text="Checklist Tugas", width=120, fg_color="#16a34a",
                command=lambda pid=p.id_pesanan: self.on_buka_checklist(pid)
            ).grid(row=baris, column=2, padx=(4, 12), pady=8)


# =====================================================================
# TAB 3: DETAIL KEUANGAN & PELUNASAN PROYEK
# =====================================================================
class FrameKeuangan(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_data_berubah):
        super().__init__(master)
        self.vendor = vendor
        self.on_data_berubah = on_data_berubah
        self.map_proyek = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Baris Atas: Dropdown Pilih Proyek ---
        bar_pilih = ctk.CTkFrame(self)
        bar_pilih.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 6))
        bar_pilih.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            bar_pilih, text="Pilih Proyek:", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, padx=12, pady=10)

        self.menu_proyek = ctk.CTkOptionMenu(
            bar_pilih, values=["Belum ada proyek"], command=self.tampilkan_keuangan
        )
        self.menu_proyek.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=10)

        # --- Kolom Kiri: Belanja / Kebutuhan Tambahan Proyek ---
        kiri = ctk.CTkFrame(self)
        kiri.grid(row=1, column=0, sticky="nsew", padx=(10, 6), pady=6)
        kiri.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kiri, text="Kebutuhan / Belanja Tambahan Proyek", font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 6))

        self.list_belanja = ctk.CTkFrame(kiri)
        self.list_belanja.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))
        self.list_belanja.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(kiri, text="Tambah Kebutuhan Baru:").grid(row=2, column=0, sticky="w", padx=12)
        self.entry_barang = ctk.CTkEntry(kiri, placeholder_text="Nama Barang / Kebutuhan")
        self.entry_barang.grid(row=3, column=0, sticky="ew", padx=12, pady=(2, 6))

        self.entry_jumlah = ctk.CTkEntry(kiri, placeholder_text="Jumlah (Qty)")
        self.entry_jumlah.insert(0, "1")
        self.entry_jumlah.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 6))

        self.entry_harga = ctk.CTkEntry(kiri, placeholder_text="Harga Satuan (Rp)")
        self.entry_harga.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkButton(
            kiri, text="+ Tambah ke Tagihan Proyek", command=self.tambah_belanja
        ).grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 12))

        # --- Kolom Kanan: Ringkasan Tagihan & Update Pembayaran ---
        kanan = ctk.CTkFrame(self)
        kanan.grid(row=1, column=1, sticky="nsew", padx=(6, 10), pady=6)
        kanan.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kanan, text="Rincian Tagihan & Status Pembayaran", font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 6))

        self.box_rincian = ctk.CTkTextbox(kanan, height=160, font=ctk.CTkFont(family="Consolas", size=13))
        self.box_rincian.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))

        ctk.CTkLabel(kanan, text="Total Uang Masuk / Sudah Dibayar (Rp):").grid(row=2, column=0, sticky="w", padx=12)
        self.entry_dibayar = ctk.CTkEntry(kanan)
        self.entry_dibayar.grid(row=3, column=0, sticky="ew", padx=12, pady=(2, 8))

        ctk.CTkLabel(kanan, text="Tenggat Bayar Lunas (YYYY-MM-DD):").grid(row=4, column=0, sticky="w", padx=12)
        self.entry_tenggat = ctk.CTkEntry(kanan)
        self.entry_tenggat.grid(row=5, column=0, sticky="ew", padx=12, pady=(2, 10))

        ctk.CTkButton(
            kanan, text="Simpan Perubahan Pembayaran", fg_color="green", hover_color="darkgreen",
            command=self.simpan_pembayaran
        ).grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 12))

    def refresh(self, pilih_id=None):
        self.map_proyek = {
            f"#{p.id_pesanan} - {p.nama_pelanggan} ({p.tanggal_acara})": p
            for p in self.vendor.pesanan.values()
            if p.get_status() == DIKONFIRMASI
        }
        pilihan = list(self.map_proyek.keys())

        if not pilihan:
            self.menu_proyek.configure(values=["Belum ada proyek dikonfirmasi"])
            self.menu_proyek.set("Belum ada proyek dikonfirmasi")
            self.tampilkan_keuangan()
            return

        self.menu_proyek.configure(values=pilihan)
        if pilih_id is not None:
            for label, p in self.map_proyek.items():
                if p.id_pesanan == pilih_id:
                    self.menu_proyek.set(label)
                    break
        elif self.menu_proyek.get() not in self.map_proyek:
            self.menu_proyek.set(pilihan[0])

        self.tampilkan_keuangan()

    def proyek_terpilih(self):
        return self.map_proyek.get(self.menu_proyek.get())

    def tampilkan_keuangan(self, _=None):
        for widget in self.list_belanja.winfo_children():
            widget.destroy()

        p = self.proyek_terpilih()
        self.box_rincian.configure(state="normal")
        self.box_rincian.delete("1.0", "end")

        if not p:
            self.box_rincian.insert("end", "Belum ada proyek yang dipilih.")
            self.box_rincian.configure(state="disabled")
            return

        # Tampilkan daftar belanja tambahan
        if not p.pembelian:
            ctk.CTkLabel(self.list_belanja, text="(Belum ada belanja tambahan)").grid(
                row=0, column=0, padx=8, pady=6
            )
        else:
            for baris, item in enumerate(p.pembelian):
                teks = f"{item.nama} ({item.jumlah_unit} x Rp{item.harga_satuan:,}) = Rp{item.hitung_biaya():,}"
                ctk.CTkLabel(self.list_belanja, text=teks).grid(row=baris, column=0, sticky="w", padx=8, pady=4)
                ctk.CTkButton(
                    self.list_belanja, text="Hapus", width=60, fg_color="#dc2626",
                    command=lambda iid=item.id: self.hapus_belanja(iid)
                ).grid(row=baris, column=1, padx=8, pady=4)

        # Tampilkan rincian angka
        biaya_gudang = sum(i.hitung_biaya() for i in p.item_gudang)
        biaya_beli = sum(i.hitung_biaya() for i in p.pembelian)
        rincian = (
            f"Paket Dasar ({p.nama_paket})\n"
            f"  Harga Paket       : Rp{p.harga_paket:,}\n"
            f"  Item Gudang/Jasa  : Rp{biaya_gudang:,}\n"
            f"  Belanja Tambahan  : Rp{biaya_beli:,}\n"
            f"--------------------------------------\n"
            f"  TOTAL TAGIHAN     : Rp{p.total_tagihan:,}\n"
            f"  Sudah Dibayar     : Rp{p.dibayar:,}\n"
            f"  SISA TAGIHAN      : Rp{p.sisa_tagihan:,}\n"
            f"  Status Pembayaran : {p.status_bayar}"
        )
        self.box_rincian.insert("end", rincian)
        self.box_rincian.configure(state="disabled")

        self.entry_dibayar.delete(0, "end")
        self.entry_dibayar.insert(0, str(p.dibayar))
        self.entry_tenggat.delete(0, "end")
        self.entry_tenggat.insert(0, str(p.tenggat_lunas or p.tanggal_acara))

    def tambah_belanja(self):
        p = self.proyek_terpilih()
        if not p:
            return
        try:
            self.vendor.tambah_pembelian(
                p.id_pesanan,
                self.entry_barang.get(),
                int(self.entry_jumlah.get()),
                int(self.entry_harga.get()),
            )
            self.entry_barang.delete(0, "end")
            self.entry_jumlah.delete(0, "end")
            self.entry_jumlah.insert(0, "1")
            self.entry_harga.delete(0, "end")
            self.tampilkan_keuangan()
            self.on_data_berubah()
        except ValueError as err:
            messagebox.showerror("Gagal", str(err))

    def hapus_belanja(self, item_id):
        p = self.proyek_terpilih()
        if not p:
            return
        try:
            self.vendor.hapus_pembelian(p.id_pesanan, item_id)
            self.tampilkan_keuangan()
            self.on_data_berubah()
        except ValueError as err:
            messagebox.showerror("Tidak Bisa Dihapus", str(err))

    def simpan_pembayaran(self):
        p = self.proyek_terpilih()
        if not p:
            return
        try:
            self.vendor.simpan_pembayaran(
                p.id_pesanan,
                int(self.entry_dibayar.get()),
                self.entry_tenggat.get().strip(),
            )
            messagebox.showinfo("Sukses", "Pembayaran berhasil diperbarui.")
            self.tampilkan_keuangan()
            self.on_data_berubah()
        except ValueError as err:
            messagebox.showerror("Gagal", str(err))


# =====================================================================
# TAB 4: CHECKLIST TUGAS MULTI-DIVISI
# =====================================================================
class FrameChecklist(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_data_berubah):
        super().__init__(master)
        self.vendor = vendor
        self.on_data_berubah = on_data_berubah
        self.map_proyek = {}
        self.grid_columnconfigure(0, weight=1)

        # --- Baris Atas: Dropdown Pilih Proyek ---
        bar_pilih = ctk.CTkFrame(self)
        bar_pilih.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        bar_pilih.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            bar_pilih, text="Pilih Proyek:", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, padx=12, pady=10)

        self.menu_proyek = ctk.CTkOptionMenu(
            bar_pilih, values=["Belum ada proyek"], command=self.tampilkan_checklist
        )
        self.menu_proyek.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=10)

        # --- Indikator Progres ---
        self.label_progres = ctk.CTkLabel(
            self, text="Progres Kesiapan: 0%", font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_progres.grid(row=1, column=0, sticky="w", padx=12, pady=(4, 2))

        self.progressbar = ctk.CTkProgressBar(self)
        self.progressbar.set(0)
        self.progressbar.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 10))

        # --- Daftar Tugas ---
        self.list_tugas = ctk.CTkFrame(self)
        self.list_tugas.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 10))
        self.list_tugas.grid_columnconfigure(0, weight=1)

        # --- Form Tambah Tugas Baru ---
        form_tugas = ctk.CTkFrame(self)
        form_tugas.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 12))
        form_tugas.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            form_tugas, text="Tambah Tugas Persiapan Baru", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=12, pady=(10, 4))

        self.entry_tugas = ctk.CTkEntry(form_tugas, placeholder_text="Ketik deskripsi tugas baru...")
        self.entry_tugas.grid(row=1, column=0, columnspan=3, sticky="ew", padx=12, pady=(0, 8))

        self.check_divisi = {}
        for i, nama_divisi in enumerate(DIVISI):
            cb = ctk.CTkCheckBox(form_tugas, text=nama_divisi)
            cb.grid(row=2 + (i // 3), column=i % 3, sticky="w", padx=12, pady=4)
            self.check_divisi[nama_divisi] = cb

        ctk.CTkButton(
            form_tugas, text="+ Tambahkan Tugas", command=self.tambah_tugas
        ).grid(row=4, column=0, columnspan=3, sticky="ew", padx=12, pady=10)

    def refresh(self, pilih_id=None):
        self.map_proyek = {
            f"#{p.id_pesanan} - {p.nama_pelanggan} ({p.tanggal_acara})": p
            for p in self.vendor.pesanan.values()
            if p.get_status() == DIKONFIRMASI
        }
        pilihan = list(self.map_proyek.keys())

        if not pilihan:
            self.menu_proyek.configure(values=["Belum ada proyek dikonfirmasi"])
            self.menu_proyek.set("Belum ada proyek dikonfirmasi")
            self.tampilkan_checklist()
            return

        self.menu_proyek.configure(values=pilihan)
        if pilih_id is not None:
            for label, p in self.map_proyek.items():
                if p.id_pesanan == pilih_id:
                    self.menu_proyek.set(label)
                    break
        elif self.menu_proyek.get() not in self.map_proyek:
            self.menu_proyek.set(pilihan[0])

        self.tampilkan_checklist()

    def proyek_terpilih(self):
        return self.map_proyek.get(self.menu_proyek.get())

    def tampilkan_checklist(self, _=None):
        for widget in self.list_tugas.winfo_children():
            widget.destroy()

        p = self.proyek_terpilih()
        if not p:
            self.label_progres.configure(text="Progres Kesiapan: 0%")
            self.progressbar.set(0)
            ctk.CTkLabel(self.list_tugas, text="Belum ada proyek dipilih.").grid(row=0, column=0, padx=10, pady=8)
            return

        todo = p.get_todo_list()
        persen = todo.hitung_progres()
        self.label_progres.configure(text=f"Progres Kesiapan ({p.nama_pelanggan}): {persen:.0f}%")
        self.progressbar.set(persen / 100)

        daftar = todo.get_daftar_tugas()
        if not daftar:
            ctk.CTkLabel(self.list_tugas, text="Belum ada tugas persiapan untuk proyek ini.").grid(
                row=0, column=0, padx=10, pady=8
            )
            return

        for baris, t in enumerate(daftar):
            status = "[SELESAI]" if t.selesai else "[BELUM]"
            divisi = ", ".join(t.divisi)
            ctk.CTkLabel(
                self.list_tugas, text=f"{status} {t.judul}  —  Divisi: {divisi}", justify="left"
            ).grid(row=baris, column=0, sticky="w", padx=10, pady=6)

            ctk.CTkButton(
                self.list_tugas, text="Ubah Status", width=95,
                command=lambda tid=t.id: self.toggle_tugas(tid)
            ).grid(row=baris, column=1, padx=4, pady=6)

            ctk.CTkButton(
                self.list_tugas, text="Hapus", width=65, fg_color="#dc2626",
                command=lambda tid=t.id: self.hapus_tugas(tid)
            ).grid(row=baris, column=2, padx=(4, 10), pady=6)

    def tambah_tugas(self):
        p = self.proyek_terpilih()
        if not p:
            return
        try:
            divisi_terpilih = tuple(nama for nama, cb in self.check_divisi.items() if cb.get() == 1)
            if not divisi_terpilih:
                raise ValueError("Centang minimal 1 divisi bertugas.")
            self.vendor.tambah_tugas(
                p.id_pesanan, self.entry_tugas.get().strip(), p.tanggal_acara, "", divisi_terpilih
            )
            self.entry_tugas.delete(0, "end")
            for cb in self.check_divisi.values():
                cb.deselect()
            self.tampilkan_checklist()
            self.on_data_berubah()
        except ValueError as err:
            messagebox.showerror("Gagal", str(err))

    def toggle_tugas(self, tugas_id):
        p = self.proyek_terpilih()
        if not p:
            return
        self.vendor.ubah_tugas(p.id_pesanan, tugas_id, hapus=False)
        self.tampilkan_checklist()
        self.on_data_berubah()

    def hapus_tugas(self, tugas_id):
        p = self.proyek_terpilih()
        if not p:
            return
        self.vendor.ubah_tugas(p.id_pesanan, tugas_id, hapus=True)
        self.tampilkan_checklist()
        self.on_data_berubah()


# =====================================================================
# TAB 5: KELOLA KATALOG PAKET
# =====================================================================
class FramePaket(ctk.CTkFrame):
    def __init__(self, master, vendor, on_paket_berubah):
        super().__init__(master)
        self.vendor = vendor
        self.on_paket_berubah = on_paket_berubah
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        kiri = ctk.CTkFrame(self)
        kiri.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        ctk.CTkLabel(kiri, text="Tambah Paket Baru", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=12, pady=10
        )
        self.entry_nama = ctk.CTkEntry(kiri, placeholder_text="Nama Paket", width=250)
        self.entry_nama.pack(padx=12, pady=5)

        self.entry_harga = ctk.CTkEntry(kiri, placeholder_text="Harga (Rp)", width=250)
        self.entry_harga.pack(padx=12, pady=5)

        self.entry_kapasitas = ctk.CTkEntry(kiri, placeholder_text="Kapasitas (Orang)", width=250)
        self.entry_kapasitas.pack(padx=12, pady=5)

        self.entry_fasilitas = ctk.CTkEntry(kiri, placeholder_text="Fasilitas (pisah koma)", width=250)
        self.entry_fasilitas.pack(padx=12, pady=5)

        ctk.CTkButton(kiri, text="Simpan Paket", width=250, command=self.simpan_paket).pack(
            padx=12, pady=12
        )

        self.kanan = ctk.CTkScrollableFrame(self)
        self.kanan.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        self.kanan.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self):
        for widget in self.kanan.winfo_children():
            widget.destroy()

        for baris, p in enumerate(self.vendor.paket.values()):
            status = "AKTIF" if p.aktif else "NONAKTIF"
            teks = f"[{status}] {p.nama} | Rp{p.harga:,} | Maks {p.kapasitas} org\nFasilitas: {p.fasilitas}"
            ctk.CTkLabel(self.kanan, text=teks, justify="left", wraplength=480).grid(
                row=baris, column=0, sticky="w", padx=10, pady=6
            )
            ctk.CTkButton(
                self.kanan, text="Nonaktifkan" if p.aktif else "Aktifkan", width=105,
                command=lambda pid=p.id, st=not p.aktif: self.ubah_status(pid, st)
            ).grid(row=baris, column=1, padx=10, pady=6)

    def simpan_paket(self):
        try:
            self.vendor.simpan_paket(
                self.entry_nama.get(),
                int(self.entry_harga.get()),
                int(self.entry_kapasitas.get()),
                self.entry_fasilitas.get(),
            )
            for e in (self.entry_nama, self.entry_harga, self.entry_kapasitas, self.entry_fasilitas):
                e.delete(0, "end")
            self.refresh()
            self.on_paket_berubah()
            messagebox.showinfo("Sukses", "Paket baru berhasil ditambahkan.")
        except ValueError as err:
            messagebox.showerror("Gagal", str(err))

    def ubah_status(self, id_paket, status_baru):
        self.vendor.atur_status_paket(id_paket, status_baru)
        self.refresh()
        self.on_paket_berubah()


# =====================================================================
# TAB 6: CEK SISA STOK GUDANG
# =====================================================================
class FrameStok(ctk.CTkFrame):
    def __init__(self, master, vendor):
        super().__init__(master)
        self.vendor = vendor
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        atas = ctk.CTkFrame(self, fg_color="transparent")
        atas.grid(row=0, column=0, sticky="w", padx=12, pady=12)

        ctk.CTkLabel(atas, text="Tanggal Acara (YYYY-MM-DD):").pack(side="left", padx=(0, 8))
        self.entry_tgl = ctk.CTkEntry(atas, width=140)
        self.entry_tgl.insert(0, date.today().isoformat())
        self.entry_tgl.pack(side="left", padx=(0, 8))

        ctk.CTkButton(atas, text="Cek Sisa Stok", command=self.cek).pack(side="left")

        self.box_stok = ctk.CTkTextbox(self, font=ctk.CTkFont(family="Consolas", size=13))
        self.box_stok.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.cek()

    def cek(self):
        try:
            tgl = self.entry_tgl.get().strip()
            hasil = self.vendor.sisa_stok(tgl)
            self.box_stok.delete("1.0", "end")
            self.box_stok.insert("end", f"Sisa Stok Gudang pada Tanggal {tgl}:\n" + "-" * 45 + "\n")
            for nama, sisa in hasil.items():
                info = "Layanan Jasa (Selalu Tersedia)" if sisa is None else f"Sisa {sisa} / {GUDANG[nama][1]} unit"
                self.box_stok.insert("end", f"- {nama:18} : {info}\n")
        except ValueError as err:
            messagebox.showerror("Tanggal Salah", str(err))


# =====================================================================
# JENDELA UTAMA APLIKASI (6 TAB TERPISAH)
# =====================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Siap Acara")
        self.geometry("1080x660")

        self.vendor = VendorEO()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="SIAP ACARA",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))

        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

        tab_1 = self.tabview.add("Input Proyek Baru")
        tab_2 = self.tabview.add("Daftar Proyek")
        tab_3 = self.tabview.add("Detail Keuangan")
        tab_4 = self.tabview.add("Checklist Tugas")
        tab_5 = self.tabview.add("Kelola Paket")
        tab_6 = self.tabview.add("Cek Stok Gudang")

        for tab in (tab_1, tab_2, tab_3, tab_4, tab_5, tab_6):
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

        # Inisialisasi ke-6 Halaman
        self.frame_buat = FrameBuatProyek(tab_1, self.vendor, on_proyek_dibuat=self.setelah_buat_proyek)
        self.frame_buat.grid(row=0, column=0, sticky="nsew")

        self.frame_daftar = FrameDaftarProyek(
            tab_2, self.vendor,
            on_buka_keuangan=self.buka_tab_keuangan,
            on_buka_checklist=self.buka_tab_checklist,
        )
        self.frame_daftar.grid(row=0, column=0, sticky="nsew")

        self.frame_keuangan = FrameKeuangan(tab_3, self.vendor, on_data_berubah=self.frame_daftar.refresh)
        self.frame_keuangan.grid(row=0, column=0, sticky="nsew")

        self.frame_checklist = FrameChecklist(tab_4, self.vendor, on_data_berubah=self.frame_daftar.refresh)
        self.frame_checklist.grid(row=0, column=0, sticky="nsew")

        self.frame_paket = FramePaket(tab_5, self.vendor, on_paket_berubah=self.frame_buat.muat_opsi_paket)
        self.frame_paket.grid(row=0, column=0, sticky="nsew")

        self.frame_stok = FrameStok(tab_6, self.vendor)
        self.frame_stok.grid(row=0, column=0, sticky="nsew")

        # Muat data awal untuk semua tab
        self.refresh_semua()

    def refresh_semua(self):
        self.frame_daftar.refresh()
        self.frame_keuangan.refresh()
        self.frame_checklist.refresh()

    def setelah_buat_proyek(self, id_proyek_baru):
        self.frame_daftar.refresh()
        self.frame_keuangan.refresh(pilih_id=id_proyek_baru)
        self.frame_checklist.refresh(pilih_id=id_proyek_baru)
        self.tabview.set("Daftar Proyek")  # Otomatis pindah ke tab Daftar Proyek

    def buka_tab_keuangan(self, id_proyek):
        self.frame_keuangan.refresh(pilih_id=id_proyek)
        self.tabview.set("Detail Keuangan")  # Otomatis pindah ke tab Detail Keuangan

    def buka_tab_checklist(self, id_proyek):
        self.frame_checklist.refresh(pilih_id=id_proyek)
        self.tabview.set("Checklist Tugas")  # Otomatis pindah ke tab Checklist Tugas


if __name__ == "__main__":
    app = App()
    app.mainloop()