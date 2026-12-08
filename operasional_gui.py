from datetime import date
from tkinter import messagebox

import customtkinter as ctk

from Siap_Acara_GitHub.models import DIKONFIRMASI
from Siap_Acara_GitHub.vendor_services import DIVISI, GUDANG


# =====================================================================
# TAB 4: CHECKLIST TUGAS MULTI-DIVISI
# =====================================================================
class FrameChecklist(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_data_berubah):
        super().__init__(master, fg_color="transparent")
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
            bar_pilih, height=35, values=["Belum ada proyek"], command=self.tampilkan_checklist
        )
        self.menu_proyek.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=10)

        # --- Indikator Progres ---
        self.label_progres = ctk.CTkLabel(
            self, text="Progres Kesiapan: 0%", font=ctk.CTkFont(size=18, weight="bold")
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

        self.entry_tugas = ctk.CTkEntry(form_tugas, height=35, placeholder_text="Ketik deskripsi tugas baru...")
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
            kru = p.kru.get(t.id_kru)
            penugasan = f" · {kru.nama}, {t.jam}" if kru else ""
            ctk.CTkLabel(
                self.list_tugas, text=f"{status} {t.judul}  —  Divisi: {divisi}", justify="left"
            ).grid(row=baris, column=0, sticky="w", padx=10, pady=6)

            ctk.CTkButton(
                self.list_tugas, text="Ubah Status", width=112,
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
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.on_paket_berubah = on_paket_berubah
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        kiri = ctk.CTkFrame(self)
        kiri.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        ctk.CTkLabel(kiri, text="Tambah Paket Baru", font=ctk.CTkFont(size=19, weight="bold")).pack(
            anchor="w", padx=12, pady=10
        )
        self.entry_nama = ctk.CTkEntry(kiri, height=35, placeholder_text="Nama Paket", width=250)
        self.entry_nama.pack(padx=12, pady=5)

        self.entry_harga = ctk.CTkEntry(kiri, height=35, placeholder_text="Harga (Rp)", width=250)
        self.entry_harga.pack(padx=12, pady=5)

        self.entry_kapasitas = ctk.CTkEntry(kiri, height=35, placeholder_text="Kapasitas (Orang)", width=250)
        self.entry_kapasitas.pack(padx=12, pady=5)

        self.entry_fasilitas = ctk.CTkEntry(kiri, height=35, placeholder_text="Fasilitas (pisah koma)", width=250)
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
                self.kanan, text="Nonaktifkan" if p.aktif else "Aktifkan", width=125,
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
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        atas = ctk.CTkFrame(self, fg_color="transparent")
        atas.grid(row=0, column=0, sticky="w", padx=12, pady=12)

        ctk.CTkLabel(atas, text="Tanggal Acara (YYYY-MM-DD):").pack(side="left", padx=(0, 8))
        self.entry_tgl = ctk.CTkEntry(atas, height=35, width=140)
        self.entry_tgl.insert(0, date.today().isoformat())
        self.entry_tgl.pack(side="left", padx=(0, 8))

        ctk.CTkButton(atas, text="Cek Sisa Stok", command=self.cek).pack(side="left")

        self.hasil_stok = ctk.CTkScrollableFrame(self, fg_color="white")
        self.hasil_stok.grid(row=1, column=0, sticky="nsew", padx=12, pady=(4, 12))
        self.hasil_stok.grid_columnconfigure(0, weight=1)
        self.cek()

    def cek(self):
        try:
            tgl = self.entry_tgl.get().strip()
            hasil = self.vendor.sisa_stok(tgl)
            for widget in self.hasil_stok.winfo_children():
                widget.destroy()
            for kolom, judul in enumerate(("Perlengkapan / Layanan", "Tersedia", "Stok awal")):
                ctk.CTkLabel(self.hasil_stok, text=judul, font=ctk.CTkFont(weight="bold")).grid(
                    row=0, column=kolom, sticky="w", padx=16, pady=10)
            for i, (nama, sisa) in enumerate(hasil.items(), 1):
                ctk.CTkLabel(self.hasil_stok, text=nama).grid(row=i, column=0, sticky="w", padx=16, pady=5)
                teks = "Layanan jasa" if sisa is None else f"{sisa} unit"
                ctk.CTkLabel(self.hasil_stok, text=teks, text_color="#A54524" if sisa == 0 else "#166653").grid(
                    row=i, column=1, sticky="w", padx=16)
                kapasitas = GUDANG[nama][1]
                ctk.CTkLabel(self.hasil_stok, text=f"{kapasitas} unit" if kapasitas is not None else "—",
                             text_color="#426176").grid(row=i, column=2, sticky="w", padx=16)
        except ValueError as err:
            messagebox.showerror("Tanggal Salah", str(err))
