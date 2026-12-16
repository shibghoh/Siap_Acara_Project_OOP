from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox
import customtkinter as ctk

from ui.proyek_gui import FrameDaftarProyek, FrameDashboard
from ui.kru_gui import FrameKru, rupiah
from models.models import DIKONFIRMASI
from services.vendor_services import GUDANG, TIM, VendorEO
from ui.operasional_gui import FrameChecklist, FramePaket, FrameStok

ctk.set_appearance_mode("light")
ctk.set_default_color_theme(str(Path(__file__).with_name("tema_siap_acara.json")))


class FrameBuatProyek(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_proyek_dibuat):
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.on_proyek_dibuat = on_proyek_dibuat
        self.keranjang_item = {}
        self.map_paket = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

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
            kanan, text="Reset Item Tambahan", fg_color="#E4ECFB", hover_color="#D3E1FC",
            text_color="#24477D", command=self.reset_item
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


class FrameKeuangan(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_data_berubah):
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.on_data_berubah = on_data_berubah
        self.map_proyek = {}

        self.grid_columnconfigure(0, weight=1, uniform="keuangan_col")
        self.grid_columnconfigure(1, weight=1, uniform="keuangan_col")

        # Bar Pilih Proyek
        bar_pilih = ctk.CTkFrame(self, border_width=1, border_color="#CADDE8")
        bar_pilih.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 8))
        bar_pilih.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            bar_pilih, text="Pilih Proyek Aktif:", font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, padx=14, pady=12)

        self.menu_proyek = ctk.CTkOptionMenu(
            bar_pilih, height=36, values=["Belum ada proyek"], command=self.tampilkan_keuangan
        )
        self.menu_proyek.grid(row=0, column=1, sticky="ew", padx=(0, 14), pady=12)

        # ================= KOLOM KIRI: BELANJA TAMBAHAN =================
        kiri = ctk.CTkFrame(self, border_width=1, border_color="#CADDE8")
        kiri.grid(row=1, column=0, sticky="nsew", padx=(10, 6), pady=4)
        kiri.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kiri, text="Kebutuhan / Belanja Tambahan Proyek",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 2))
        ctk.CTkLabel(
            kiri, text="Item di bawah ini otomatis ditambahkan ke tagihan klien.",
            text_color="#426176", font=ctk.CTkFont(size=13)
        ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 10))

        self.list_belanja = ctk.CTkFrame(
            kiri, fg_color="#F4F9FC", corner_radius=8, border_width=1, border_color="#CADDE8"
        )
        self.list_belanja.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))
        self.list_belanja.grid_columnconfigure(0, weight=1)

        form_beli = ctk.CTkFrame(kiri, fg_color="#F8FBFD", corner_radius=8, border_width=1, border_color="#E2EEF4")
        form_beli.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 14))
        form_beli.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            form_beli, text="+ Tambah Item Kebutuhan Baru", font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(10, 6))

        self.entry_barang = ctk.CTkEntry(form_beli, height=36, placeholder_text="Nama Barang / Kebutuhan")
        self.entry_barang.grid(row=1, column=0, columnspan=2, sticky="ew", padx=12, pady=(0, 6))

        self.entry_jumlah = ctk.CTkEntry(form_beli, height=36, placeholder_text="Jumlah (Qty)")
        self.entry_jumlah.insert(0, "1")
        self.entry_jumlah.grid(row=2, column=0, sticky="ew", padx=(12, 4), pady=(0, 8))

        self.entry_harga = ctk.CTkEntry(form_beli, height=36, placeholder_text="Harga Satuan (Rp)")
        self.entry_harga.grid(row=2, column=1, sticky="ew", padx=(4, 12), pady=(0, 8))

        ctk.CTkButton(
            form_beli, text="+ Masukkan ke Tagihan Proyek", height=36,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.tambah_belanja
        ).grid(row=3, column=0, columnspan=2, sticky="ew", padx=12, pady=(0, 12))

        # ================= KOLOM KANAN: RINCIAN TAGIHAN VISUAL =================
        kanan = ctk.CTkFrame(self, border_width=1, border_color="#CADDE8")
        kanan.grid(row=1, column=1, sticky="nsew", padx=(6, 10), pady=4)
        kanan.grid_columnconfigure(0, weight=1)

        header_tagihan = ctk.CTkFrame(kanan, fg_color="transparent")
        header_tagihan.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
        header_tagihan.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_tagihan, text="Rincian Tagihan & Status Pembayaran",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        self.badge_status = ctk.CTkLabel(
            header_tagihan, text="—", fg_color="#E2F0F6", text_color="#102E42",
            corner_radius=6, padx=10, pady=3, font=ctk.CTkFont(size=13, weight="bold")
        )
        self.badge_status.grid(row=0, column=1, sticky="e")

        self.wadah_rincian = ctk.CTkFrame(kanan, fg_color="transparent")
        self.wadah_rincian.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        self.wadah_rincian.grid_columnconfigure(0, weight=1)

        form_bayar = ctk.CTkFrame(kanan, fg_color="#F8FBFD", corner_radius=8, border_width=1, border_color="#E2EEF4")
        form_bayar.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 14))
        form_bayar.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            form_bayar, text="Perbarui Pembayaran Klien", font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(10, 6))

        ctk.CTkLabel(form_bayar, text="Total Uang Masuk (Rp):", font=ctk.CTkFont(size=13)).grid(
            row=1, column=0, sticky="w", padx=(12, 4)
        )
        self.entry_dibayar = ctk.CTkEntry(form_bayar, height=36)
        self.entry_dibayar.grid(row=2, column=0, sticky="ew", padx=(12, 4), pady=(2, 10))

        ctk.CTkLabel(form_bayar, text="Tenggat Lunas (YYYY-MM-DD):", font=ctk.CTkFont(size=13)).grid(
            row=1, column=1, sticky="w", padx=(4, 12)
        )
        self.entry_tenggat = ctk.CTkEntry(form_bayar, height=36)
        self.entry_tenggat.grid(row=2, column=1, sticky="ew", padx=(4, 12), pady=(2, 10))

        ctk.CTkButton(
            form_bayar, text="Simpan Perubahan Pembayaran", height=38,
            fg_color="#16803D", hover_color="#126630",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.simpan_pembayaran
        ).grid(row=3, column=0, columnspan=2, sticky="ew", padx=12, pady=(0, 12))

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
        for widget in self.wadah_rincian.winfo_children():
            widget.destroy()

        p = self.proyek_terpilih()
        if not p:
            self.badge_status.configure(text="TIDAK ADA PROYEK", fg_color="#EBEDEF", text_color="#464E57")
            ctk.CTkLabel(self.list_belanja, text="Pilih proyek terlebih dahulu.", text_color="#426176").grid(
                row=0, column=0, padx=12, pady=14
            )
            ctk.CTkLabel(self.wadah_rincian, text="Belum ada proyek yang dipilih.", text_color="#426176").grid(
                row=0, column=0, pady=20
            )
            return

        if not p.pembelian:
            ctk.CTkLabel(
                self.list_belanja, text="Belum ada belanja tambahan pada proyek ini.",
                text_color="#426176", font=ctk.CTkFont(size=13)
            ).grid(row=0, column=0, padx=12, pady=14)
        else:
            for baris, item in enumerate(p.pembelian):
                row_card = ctk.CTkFrame(self.list_belanja, fg_color="#FFFFFF", corner_radius=6)
                row_card.grid(
                    row=baris, column=0, sticky="ew", padx=8,
                    pady=(8 if baris == 0 else 3, 8 if baris == len(p.pembelian) - 1 else 3)
                )
                row_card.grid_columnconfigure(0, weight=1)

                ctk.CTkLabel(
                    row_card, text=item.nama, anchor="w", font=ctk.CTkFont(size=14, weight="bold")
                ).grid(row=0, column=0, sticky="w", padx=10, pady=(6, 0))

                ctk.CTkLabel(
                    row_card,
                    text=f"{item.jumlah_unit} unit × {rupiah(item.harga_satuan)}  =  {rupiah(item.hitung_biaya())}",
                    anchor="w", text_color="#096788", font=ctk.CTkFont(size=13, weight="bold")
                ).grid(row=1, column=0, sticky="w", padx=10, pady=(0, 6))

                ctk.CTkButton(
                    row_card, text="Hapus", width=64, height=28,
                    fg_color="#FEE2E2", hover_color="#FECACA", text_color="#991B1B",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    command=lambda iid=item.id: self.hapus_belanja(iid)
                ).grid(row=0, column=1, rowspan=2, padx=10)

        warna_badge = {
            "LUNAS": ("#DCFCE7", "#166534"),
            "DP / CICILAN": ("#FEF3C7", "#92400E"),
            "BELUM BAYAR": ("#FEE2E2", "#991B1B"),
        }
        bg_b, fg_b = warna_badge.get(p.status_bayar, ("#E2F0F6", "#102E42"))
        self.badge_status.configure(text=p.status_bayar, fg_color=bg_b, text_color=fg_b)

        kartu_3 = ctk.CTkFrame(self.wadah_rincian, fg_color="transparent")
        kartu_3.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        kartu_3.grid_columnconfigure((0, 1, 2), weight=1, uniform="kpi_fin")

        sisa_bg, sisa_fg = ("#DCFCE7", "#166534") if p.sisa_tagihan == 0 else ("#FEF3C7", "#92400E")
        for idx, (judul_k, nilai_k, bg_k, fg_k) in enumerate((
            ("TOTAL TAGIHAN", rupiah(p.total_tagihan), "#E6F3FA", "#096788"),
            ("SUDAH DIBAYAR", rupiah(p.dibayar), "#DCFCE7", "#166534"),
            ("SISA TAGIHAN", rupiah(p.sisa_tagihan), sisa_bg, sisa_fg),
        )):
            box = ctk.CTkFrame(kartu_3, fg_color=bg_k, corner_radius=8)
            box.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 4, 0))
            ctk.CTkLabel(
                box, text=judul_k, text_color=fg_k, font=ctk.CTkFont(size=11, weight="bold")
            ).pack(anchor="w", padx=10, pady=(7, 0))
            ctk.CTkLabel(
                box, text=nilai_k, text_color=fg_k, font=ctk.CTkFont(size=16, weight="bold")
            ).pack(anchor="w", padx=10, pady=(1, 7))

        rasio = (p.dibayar / p.total_tagihan) if p.total_tagihan > 0 else 1.0
        prog_box = ctk.CTkFrame(self.wadah_rincian, fg_color="#F4F9FC", corner_radius=8)
        prog_box.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        prog_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            prog_box,
            text=f"Progres Pembayaran: {rasio * 100:.0f}%   (Tenggat: {p.tenggat_lunas or p.tanggal_acara})",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#102E42"
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(6, 4))

        bar_lunas = ctk.CTkProgressBar(prog_box, height=8, progress_color="#16803D" if rasio >= 1 else "#096788")
        bar_lunas.set(min(1.0, max(0.0, rasio)))
        bar_lunas.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))

        tabel_komponen = ctk.CTkFrame(
            self.wadah_rincian, fg_color="#FFFFFF", corner_radius=8, border_width=1, border_color="#CADDE8"
        )
        tabel_komponen.grid(row=2, column=0, sticky="ew")
        tabel_komponen.grid_columnconfigure(0, weight=1)

        biaya_gudang = sum(i.hitung_biaya() for i in p.item_gudang)
        biaya_beli = sum(i.hitung_biaya() for i in p.pembelian)

        baris_komponen = [
            (f"Paket Dasar ({p.nama_paket})", rupiah(p.harga_paket), False),
            (f"Perlengkapan / Jasa Gudang ({len(p.item_gudang)} item)", rupiah(biaya_gudang), False),
            (f"Belanja Tambahan Proyek ({len(p.pembelian)} item)", rupiah(biaya_beli), False),
            ("TOTAL TAGIHAN KLIEN", rupiah(p.total_tagihan), True),
        ]
        for idx_r, (nama_komp, nominal_komp, is_total) in enumerate(baris_komponen):
            bg_row = "#E6F3FA" if is_total else ("#FFFFFF" if idx_r % 2 == 0 else "#F8FBFD")
            row_f = ctk.CTkFrame(tabel_komponen, fg_color=bg_row, corner_radius=6 if is_total else 0)
            row_f.grid(row=idx_r, column=0, sticky="ew", padx=2, pady=1)
            row_f.grid_columnconfigure(0, weight=1)

            font_row = ctk.CTkFont(size=14, weight="bold") if is_total else ctk.CTkFont(size=13)
            warna_row = "#096788" if is_total else "#102E42"
            ctk.CTkLabel(row_f, text=nama_komp, anchor="w", font=font_row, text_color=warna_row).grid(
                row=0, column=0, sticky="w", padx=10, pady=6
            )
            ctk.CTkLabel(row_f, text=nominal_komp, anchor="e", font=font_row, text_color=warna_row).grid(
                row=0, column=1, sticky="e", padx=10, pady=6
            )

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
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)
        self.body = body

        self.sidebar_width = 224
        self.sidebar = ctk.CTkFrame(body, fg_color="#0B3550", corner_radius=0, width=self.sidebar_width)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        bar = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(bar, text="Navigasi", text_color="#9CC5D8",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")

        workspace = ctk.CTkFrame(body, fg_color="transparent")
        self.workspace = workspace
        workspace.grid(row=0, column=1, sticky="nsew", padx=24, pady=16)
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

        self.refresh_semua()
        self.buka_halaman("Dashboard")

    def buat_header(self):
        header = tk.Canvas(self, height=76, bg="#103752", highlightthickness=0)
        header.grid(row=0, column=0, sticky="ew")
        header.create_text(24, 38, text="Operasional Event Organizer", anchor="w",
                           fill="#FFFFFF", font=(self.ui_font, -18, "bold"))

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
        if nama == "Kelola Paket":
            self.frame_paket.refresh()

    def perbarui_progres(self):
        self.frame_checklist.refresh()
        self.frame_daftar.refresh()

    def refresh_semua(self):
        self.dashboard.refresh()
        self.frame_kru.refresh()
        self.frame_daftar.refresh()
        self.frame_keuangan.refresh()
        self.frame_checklist.refresh()

    def setelah_buat_proyek(self, id_proyek_baru):
        self.dashboard.refresh()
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