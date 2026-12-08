from datetime import date
from pathlib import Path
from time import monotonic
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox
import customtkinter as ctk

from proyek_gui import FrameDaftarProyek, FrameDashboard
from kru_gui import FrameKru, rupiah
from models import DIKONFIRMASI
from vendor_services import GUDANG, TIM, VendorEO
from operasional_gui import FrameChecklist, FramePaket, FrameStok

ctk.set_appearance_mode("light")
ctk.set_default_color_theme(str(Path(__file__).with_name("tema_siap_acara.json")))


# =====================================================================
# TAB 1: BUAT PROYEK BARU
# =====================================================================
class FrameBuatProyek(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_proyek_dibuat):
        super().__init__(master, fg_color="transparent")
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
            kiri, text="Data Klien & Jadwal Acara", font=ctk.CTkFont(size=19, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 10))

        ctk.CTkLabel(kiri, text="Nama Klien / Instansi:").grid(row=1, column=0, sticky="w", padx=12)
        self.entry_nama = ctk.CTkEntry(kiri, height=35, placeholder_text="Contoh: PT Maju Jaya")
        self.entry_nama.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Tanggal Acara (YYYY-MM-DD):").grid(row=3, column=0, sticky="w", padx=12)
        self.entry_tgl = ctk.CTkEntry(kiri, height=35)
        self.entry_tgl.insert(0, date.today().isoformat())
        self.entry_tgl.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Lokasi Acara:").grid(row=5, column=0, sticky="w", padx=12)
        self.entry_lokasi = ctk.CTkEntry(kiri, height=35, placeholder_text="Contoh: Gedung Serbaguna")
        self.entry_lokasi.grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Jumlah Peserta (Orang):").grid(row=7, column=0, sticky="w", padx=12)
        self.entry_peserta = ctk.CTkEntry(kiri, height=35, placeholder_text="Contoh: 100")
        self.entry_peserta.grid(row=8, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Pilih Tim Pelaksana EO:").grid(row=9, column=0, sticky="w", padx=12)
        daftar_tim = [f"{kode} - {nama}" for kode, nama in TIM.items()]
        self.menu_tim = ctk.CTkOptionMenu(kiri, height=35, values=daftar_tim)
        self.menu_tim.grid(row=10, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Pagu Anggaran Klien (Rp, 0 = bebas):").grid(row=11, column=0, sticky="w", padx=12)
        self.entry_anggaran = ctk.CTkEntry(kiri, height=35)
        self.entry_anggaran.insert(0, "0")
        self.entry_anggaran.grid(row=12, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="DP / Dibayar Awal (Rp):").grid(row=13, column=0, sticky="w", padx=12)
        self.entry_dp = ctk.CTkEntry(kiri, height=35)
        self.entry_dp.insert(0, "0")
        self.entry_dp.grid(row=14, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(kiri, text="Tenggat Pelunasan (YYYY-MM-DD):").grid(row=15, column=0, sticky="w", padx=12)
        self.entry_tenggat = ctk.CTkEntry(kiri, height=35)
        self.entry_tenggat.insert(0, date.today().isoformat())
        self.entry_tenggat.grid(row=16, column=0, sticky="ew", padx=12, pady=(0, 12))

        # --- KOLOM KANAN: PAKET & PERLENGKAPAN TAMBAHAN ---
        kanan = ctk.CTkFrame(self)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(6, 10), pady=10)
        kanan.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kanan, text="Paket Dasar & Perlengkapan Tambahan", font=ctk.CTkFont(size=19, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 10))

        ctk.CTkLabel(kanan, text="Pilih Paket Dasar:").grid(row=1, column=0, sticky="w", padx=12)
        self.menu_paket = ctk.CTkOptionMenu(
            kanan, height=35, values=["Memuat..."], command=self.update_ringkasan
        )
        self.menu_paket.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 4))

        self.label_fasilitas = ctk.CTkLabel(
            kanan, text="Termasuk: -", text_color="#426176", wraplength=380, justify="left"
        )
        self.label_fasilitas.grid(row=3, column=0, sticky="w", padx=12, pady=(0, 10))

        ctk.CTkLabel(kanan, text="Tambah Perlengkapan / Layanan Gudang:").grid(row=4, column=0, sticky="w", padx=12)
        self.menu_gudang = ctk.CTkOptionMenu(kanan, height=35, values=list(GUDANG.keys()))
        self.menu_gudang.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 6))

        baris_qty = ctk.CTkFrame(kanan, fg_color="transparent")
        baris_qty.grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 6))
        baris_qty.grid_columnconfigure(0, weight=1)

        self.entry_qty = ctk.CTkEntry(baris_qty, height=35, placeholder_text="Jumlah")
        self.entry_qty.insert(0, "1")
        self.entry_qty.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(baris_qty, text="+ Tambah Item", width=120, command=self.tambah_item).grid(row=0, column=1)

        self.box_item = ctk.CTkTextbox(kanan, height=120)
        self.box_item.grid(row=7, column=0, sticky="ew", padx=12, pady=(0, 6))
        self.box_item.configure(state="disabled")

        ctk.CTkButton(
            kanan, text="Reset Item Tambahan", fg_color="#E4ECFB", hover_color="#D3E1FC", text_color="#24477D", command=self.reset_item
        ).grid(row=8, column=0, sticky="ew", padx=12, pady=(0, 12))

        self.label_total = ctk.CTkLabel(
            kanan, text="Total: Rp0", font=ctk.CTkFont(size=20, weight="bold")
        )
        self.label_total.grid(row=9, column=0, sticky="w", padx=12, pady=(4, 10))

        ctk.CTkButton(
            kanan, text="Simpan proyek", height=38,
            command=self.simpan_proyek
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
# TAB 3: DETAIL KEUANGAN & PELUNASAN PROYEK
# =====================================================================
class FrameKeuangan(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_data_berubah):
        super().__init__(master, fg_color="transparent")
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
            bar_pilih, height=35, values=["Belum ada proyek"], command=self.tampilkan_keuangan
        )
        self.menu_proyek.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=10)

        # --- Kolom Kiri: Belanja / Kebutuhan Tambahan Proyek ---
        kiri = ctk.CTkFrame(self)
        kiri.grid(row=1, column=0, sticky="nsew", padx=(10, 6), pady=6)
        kiri.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kiri, text="Kebutuhan / Belanja Tambahan Proyek", font=ctk.CTkFont(size=19, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 6))

        self.list_belanja = ctk.CTkFrame(kiri)
        self.list_belanja.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))
        self.list_belanja.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(kiri, text="Tambah Kebutuhan Baru:").grid(row=2, column=0, sticky="w", padx=12)
        self.entry_barang = ctk.CTkEntry(kiri, height=35, placeholder_text="Nama Barang / Kebutuhan")
        self.entry_barang.grid(row=3, column=0, sticky="ew", padx=12, pady=(2, 6))

        self.entry_jumlah = ctk.CTkEntry(kiri, height=35, placeholder_text="Jumlah (Qty)")
        self.entry_jumlah.insert(0, "1")
        self.entry_jumlah.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 6))

        self.entry_harga = ctk.CTkEntry(kiri, height=35, placeholder_text="Harga Satuan (Rp)")
        self.entry_harga.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkButton(
            kiri, text="+ Tambah ke Tagihan Proyek", command=self.tambah_belanja
        ).grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 12))

        # --- Kolom Kanan: Ringkasan Tagihan & Update Pembayaran ---
        kanan = ctk.CTkFrame(self)
        kanan.grid(row=1, column=1, sticky="nsew", padx=(6, 10), pady=6)
        kanan.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kanan, text="Rincian Tagihan & Status Pembayaran", font=ctk.CTkFont(size=19, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 6))

        self.box_rincian = ctk.CTkTextbox(kanan, height=210, font=ctk.CTkFont(size=16))
        self.box_rincian.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))

        ctk.CTkLabel(kanan, text="Total Uang Masuk / Sudah Dibayar (Rp):").grid(row=2, column=0, sticky="w", padx=12)
        self.entry_dibayar = ctk.CTkEntry(kanan, height=35)
        self.entry_dibayar.grid(row=3, column=0, sticky="ew", padx=12, pady=(2, 8))

        ctk.CTkLabel(kanan, text="Tenggat Bayar Lunas (YYYY-MM-DD):").grid(row=4, column=0, sticky="w", padx=12)
        self.entry_tenggat = ctk.CTkEntry(kanan, height=35)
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
# JENDELA UTAMA APLIKASI
# =====================================================================
class App(ctk.CTk):
    def __init__(self, vendor=None):
        super().__init__()
        families = set(tkfont.families(self))
        self.ui_font = next((name for name in ("Inter", "Plus Jakarta Sans", "Segoe UI")
                             if name in families), "Arial")
        ctk.ThemeManager.theme["CTkFont"]["family"] = self.ui_font
        self.title("Siap Acara")
        self.geometry(f'{min(1280, self.winfo_screenwidth()-35)}x{min(820, self.winfo_screenheight()-90)}')
        self.minsize(970, 600)

        self.vendor = vendor if vendor is not None else VendorEO()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.buat_header()

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)
        self.body = body
        self.sidebar_width = 218
        self.sidebar_x = 0
        self.sidebar_terbuka = True
        self.sidebar_animasi = None
        self.sidebar = ctk.CTkFrame(body, fg_color="#0B3550", corner_radius=0, width=self.sidebar_width)
        self.sidebar.pack_propagate(False)
        self.sidebar.place(x=0, y=0, relheight=1)
        self.bind("<Escape>", lambda _: self.atur_sidebar(False))
        bar = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(bar, text="Menu", text_color="white",
                     font=ctk.CTkFont(size=21, weight="bold")).pack(side="left")
        workspace = ctk.CTkFrame(body, fg_color="transparent")
        self.workspace = workspace
        workspace.grid(row=0, column=0, sticky="nsew", padx=(24 + self.sidebar_width, 24), pady=16)
        workspace.grid_columnconfigure(0, weight=1)
        workspace.grid_rowconfigure(2, weight=1)
        self.judul = ctk.CTkLabel(workspace, font=ctk.CTkFont(size=32, weight="bold"), anchor="w")
        self.judul.grid(row=0, column=0, sticky="ew", padx=8)
        self.deskripsi = ctk.CTkLabel(workspace, text_color="#426176", anchor="w")
        self.deskripsi.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 16))
        area = ctk.CTkFrame(workspace, fg_color="transparent")
        area.grid(row=2, column=0, sticky="nsew")
        area.grid_columnconfigure(0, weight=1)
        area.grid_rowconfigure(0, weight=1)

        self.halaman = {}
        data_halaman = (
            ("Dashboard", "Ringkasan pembayaran, jadwal acara, dan kesiapan operasional."),
            ("Daftar Proyek", "Pantau pembayaran klien dan kesiapan tiap acara."),
            ("Input Proyek Baru", "Lengkapi data acara, paket, dan kebutuhan klien."),
            ("Detail Keuangan", "Periksa tagihan dan catat pembayaran klien."),
            ("Checklist Tugas", "Bagi pekerjaan dan pantau persiapan acara."),
            ("Kru & Lapangan", "Atur penugasan kru dan catat pembayaran honor."),
            ("Kelola Paket", "Atur paket yang tersedia untuk proyek baru."),
            ("Cek Stok Gudang", "Lihat ketersediaan perlengkapan berdasarkan tanggal acara."),
        )
        icons = ("▦", "☷", "+", "◈", "☑", "♧", "▤", "▥")
        for (nama, deskripsi), icon in zip(data_halaman, icons):
            panel = ctk.CTkFrame(area, fg_color="transparent")
            tombol = ctk.CTkButton(self.sidebar, text=f"{icon}   {nama}", anchor="w", height=45,
                                   fg_color="transparent", hover_color="#1A556F",
                                   text_color="#E6F5FB", command=lambda label=nama: self.buka_halaman(label))
            tombol.pack(fill="x", padx=12, pady=2)
            self.halaman[nama] = (panel, tombol, deskripsi)

        dashboard, tab_2, tab_1, tab_3, tab_4, tab_kru, tab_5, tab_6 = (h[0] for h in self.halaman.values())
        for tab in (dashboard, tab_1, tab_2, tab_3, tab_4, tab_5, tab_6, tab_kru):
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

        self.dashboard = FrameDashboard(dashboard, self.vendor)
        self.dashboard.grid(row=0, column=0, sticky="nsew")

        # Buat halaman aplikasi
        self.frame_buat = FrameBuatProyek(tab_1, self.vendor, on_proyek_dibuat=self.setelah_buat_proyek)
        self.frame_buat.grid(row=0, column=0, sticky="nsew")

        self.frame_daftar = FrameDaftarProyek(
            tab_2, self.vendor,
            on_baru=lambda: self.buka_halaman("Input Proyek Baru"),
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

        self.frame_kru = FrameKru(tab_kru, self.vendor, self.perbarui_progres)
        self.frame_kru.grid(row=0, column=0, sticky="nsew")

        # Muat data awal untuk semua tab
        self.refresh_semua()
        self.buka_halaman("Dashboard")

    def buat_header(self):
        header = tk.Canvas(self, height=76, bg="#103752", highlightthickness=0)
        header.grid(row=0, column=0, sticky="ew")
        self.tombol_menu = ctk.CTkButton(
            header, text="Menu", width=88, height=36, corner_radius=8,
            fg_color="#21506B", hover_color="#30637D", bg_color="#103752",
            command=lambda: self.atur_sidebar(not self.sidebar_terbuka))
        header.create_window(24, 38, window=self.tombol_menu, anchor="w")
        header.create_text(132, 38, text="Operasional Event Organizer", anchor="w",
                           fill="#FFFFFF", font=(self.ui_font, -18, "bold"))

        # Semua bagian logo bergerak sebagai satu grup saat jendela diubah ukurannya.
        brand = dict(tags="brand")
        header.create_rectangle(0, 25, 30, 52, outline="#FFFFFF", width=2, **brand)
        for x in (7, 23):
            header.create_line(x, 21, x, 29, width=3, fill="#FFFFFF", capstyle="round", **brand)
        header.create_line(1, 33, 29, 33, width=2, fill="#FFFFFF", **brand)
        header.create_line(8, 42, 13, 46, 22, 37, fill="#DCCBFF", width=3,
                           capstyle="round", joinstyle="round", **brand)
        header.create_text(42, 38, text="Siap Acara", anchor="w", fill="#FFFFFF",
                           font=(self.ui_font, -24, "bold"), **brand)

        def gradasi(event):
            header.move("brand", event.width - 24 - header.bbox("brand")[2], 0)
            header.delete("gradasi")
            awal, akhir = (16, 55, 82), (17, 83, 108)
            for i in range(96):
                t = i / 95
                warna = "#%02x%02x%02x" % tuple(round(a+(b-a)*t) for a, b in zip(awal, akhir))
                header.create_rectangle(i*event.width//96, 0, (i+1)*event.width//96, event.height,
                                        fill=warna, width=0, tags="gradasi")
            header.tag_lower("gradasi")
        header.bind("<Configure>", gradasi)

    def atur_sidebar(self, buka):
        if buka == self.sidebar_terbuka:
            return
        self.sidebar_terbuka = buka
        if self.sidebar_animasi is not None:
            self.after_cancel(self.sidebar_animasi)
        start, awal = monotonic(), self.sidebar_x
        tujuan = 0 if buka else -self.sidebar_width

        def geser():
            progres = min(1, (monotonic() - start) / .23)
            bobot = 1 - (1 - progres)**3
            self.sidebar_x = round(awal + (tujuan - awal)*bobot)
            self.workspace.grid_configure(padx=(24 + self.sidebar_width + self.sidebar_x, 24))
            self.sidebar.place(x=self.sidebar_x, y=0, relheight=1)
            self.sidebar.lift()
            if progres < 1:
                self.sidebar_animasi = self.after(14, geser)
            else:
                self.sidebar_animasi = None
                if not buka:
                    self.sidebar.place_forget()
        geser()

    def buka_halaman(self, nama):
        for label, (panel, tombol, deskripsi) in self.halaman.items():
            aktif = label == nama
            tombol.configure(fg_color="#1F607A" if aktif else "transparent")
            if aktif:
                panel.grid(row=0, column=0, sticky="nsew")
                self.judul.configure(text=label)
                self.deskripsi.configure(text=deskripsi)
            else:
                panel.grid_remove()
        if nama == "Dashboard":
            self.dashboard.refresh()
        if nama == "Kru & Lapangan":
            self.frame_kru.refresh()

    def perbarui_progres(self):
        self.frame_checklist.refresh()
        self.frame_daftar.refresh()

    def refresh_semua(self):
        self.frame_kru.refresh()
        self.frame_daftar.refresh()
        self.frame_keuangan.refresh()
        self.frame_checklist.refresh()

    def setelah_buat_proyek(self, id_proyek_baru):
        self.frame_kru.refresh(pid=id_proyek_baru)
        self.frame_daftar.refresh()
        self.frame_keuangan.refresh(pilih_id=id_proyek_baru)
        self.frame_checklist.refresh(pilih_id=id_proyek_baru)
        self.buka_halaman("Daftar Proyek")

    def buka_tab_keuangan(self, id_proyek):
        self.frame_keuangan.refresh(pilih_id=id_proyek)
        self.buka_halaman("Detail Keuangan")

    def buka_tab_checklist(self, id_proyek):
        self.frame_checklist.refresh(pilih_id=id_proyek)
        self.buka_halaman("Checklist Tugas")


if __name__ == "__main__":
    app = App()
    app.mainloop()
