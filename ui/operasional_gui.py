from datetime import date
from tkinter import messagebox

import customtkinter as ctk

from models.models import DIKONFIRMASI
from services.vendor_services import DIVISI, GUDANG

WARNA_PRIORITAS = {
    "merah": ("#FEE2E2", "#991B1B"),
    "kuning": ("#FEF3C7", "#92400E"),
    "hijau": ("#DCFCE7", "#166534"),
}


class FrameChecklist(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_data_berubah):
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.on_data_berubah = on_data_berubah
        self.map_proyek = {}
        self.grid_columnconfigure(0, weight=1)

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

        self.label_progres = ctk.CTkLabel(
            self, text="Progres Kesiapan: 0%", font=ctk.CTkFont(size=18, weight="bold")
        )
        self.label_progres.grid(row=1, column=0, sticky="w", padx=12, pady=(4, 2))

        self.progressbar = ctk.CTkProgressBar(self)
        self.progressbar.set(0)
        self.progressbar.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))

        legenda = ctk.CTkFrame(self, fg_color="transparent")
        legenda.grid(row=3, column=0, sticky="w", padx=12, pady=(0, 8))
        for kode, keterangan in (
            ("merah", "Merah: Prioritas Utama"),
            ("kuning", "Kuning: Bisa Ditunda"),
            ("hijau", "Hijau: Selesai"),
        ):
            bg, fg = WARNA_PRIORITAS[kode]
            ctk.CTkLabel(
                legenda, text=keterangan, fg_color=bg, text_color=fg,
                corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=13, weight="bold")
            ).pack(side="left", padx=(0, 8))

        self.list_tugas = ctk.CTkFrame(self)
        self.list_tugas.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 10))
        self.list_tugas.grid_columnconfigure(1, weight=1)

        form_tugas = ctk.CTkFrame(self)
        form_tugas.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 12))
        form_tugas.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            form_tugas, text="Tambah Tugas Persiapan Baru", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=12, pady=(10, 4))

        self.entry_tugas = ctk.CTkEntry(form_tugas, height=35, placeholder_text="Ketik deskripsi tugas baru...")
        self.entry_tugas.grid(row=1, column=0, columnspan=3, sticky="ew", padx=12, pady=(0, 8))

        baris_meta = ctk.CTkFrame(form_tugas, fg_color="transparent")
        baris_meta.grid(row=2, column=0, columnspan=3, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(baris_meta, text="Deadline Tugas (YYYY-MM-DD):").pack(side="left", padx=(0, 8))
        self.entry_tenggat = ctk.CTkEntry(baris_meta, height=35, width=150)
        self.entry_tenggat.insert(0, date.today().isoformat())
        self.entry_tenggat.pack(side="left", padx=(0, 16))

        self.check_penting = ctk.CTkCheckBox(
            baris_meta, text="Tandai Penting (Prioritas Merah)", font=ctk.CTkFont(weight="bold")
        )
        self.check_penting.pack(side="left")

        self.check_divisi = {}
        for i, nama_divisi in enumerate(DIVISI):
            cb = ctk.CTkCheckBox(form_tugas, text=nama_divisi)
            cb.grid(row=3 + (i // 3), column=i % 3, sticky="w", padx=12, pady=4)
            self.check_divisi[nama_divisi] = cb

        ctk.CTkButton(
            form_tugas, text="+ Tambahkan Tugas", command=self.tambah_tugas
        ).grid(row=5, column=0, columnspan=3, sticky="ew", padx=12, pady=10)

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

        self.entry_tenggat.delete(0, "end")
        self.entry_tenggat.insert(0, p.tanggal_acara.isoformat())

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
            kode, label_status, _ = t.tingkat_prioritas()
            bg, fg = WARNA_PRIORITAS[kode]
            divisi = ", ".join(t.divisi)
            kru = p.kru.get(t.id_kru)
            penugasan = f" · Kru: {kru.nama} ({t.jam})" if kru else ""

            ctk.CTkLabel(
                self.list_tugas, text=label_status, fg_color=bg, text_color=fg,
                corner_radius=6, padx=8, pady=3, width=155,
                font=ctk.CTkFont(size=13, weight="bold")
            ).grid(row=baris, column=0, sticky="w", padx=(10, 6), pady=6)

            ctk.CTkLabel(
                self.list_tugas,
                text=f"{t.judul}  (Deadline: {t.tenggat.isoformat()})\nDivisi: {divisi}{penugasan}",
                justify="left",
            ).grid(row=baris, column=1, sticky="w", padx=6, pady=6)

            ctk.CTkButton(
                self.list_tugas, text="Ubah Status", width=112,
                command=lambda tid=t.id: self.toggle_tugas(tid)
            ).grid(row=baris, column=2, padx=4, pady=6)

            ctk.CTkButton(
                self.list_tugas, text="Hapus", width=65, fg_color="#dc2626",
                command=lambda tid=t.id: self.hapus_tugas(tid)
            ).grid(row=baris, column=3, padx=(4, 10), pady=6)

    def tambah_tugas(self):
        p = self.proyek_terpilih()
        if not p:
            return
        try:
            divisi_terpilih = tuple(nama for nama, cb in self.check_divisi.items() if cb.get() == 1)
            if not divisi_terpilih:
                raise ValueError("Centang minimal 1 divisi bertugas.")
            self.vendor.tambah_tugas(
                p.id_pesanan,
                self.entry_tugas.get().strip(),
                self.entry_tenggat.get().strip(),
                "",
                divisi_terpilih,
                penting=bool(self.check_penting.get()),
            )
            self.entry_tugas.delete(0, "end")
            self.check_penting.deselect()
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


class FramePaket(ctk.CTkFrame):
    def __init__(self, master, vendor, on_paket_berubah):
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.on_paket_berubah = on_paket_berubah
        self.daftar_fasilitas_baru = []

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        kiri = ctk.CTkScrollableFrame(
            self, width=330, fg_color="#FFFFFF", corner_radius=12,
            border_width=1, border_color="#CADDE8"
        )
        kiri.grid(row=0, column=0, sticky="nsew", padx=(10, 8), pady=10)
        kiri.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            kiri, text="Tambah Paket Baru", font=ctk.CTkFont(size=19, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 2))
        ctk.CTkLabel(
            kiri, text="Lengkapi detail paket dan tambahkan fasilitas satu per satu.",
            text_color="#426176", font=ctk.CTkFont(size=13), wraplength=300, justify="left"
        ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 12))

        ctk.CTkLabel(kiri, text="Nama Paket", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=2, column=0, sticky="w", padx=14
        )
        self.entry_nama = ctk.CTkEntry(kiri, height=36, placeholder_text="Contoh: Paket Intimate Wedding")
        self.entry_nama.grid(row=3, column=0, sticky="ew", padx=14, pady=(2, 10))

        baris_angka = ctk.CTkFrame(kiri, fg_color="transparent")
        baris_angka.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 10))
        baris_angka.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(baris_angka, text="Harga (Rp)", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=(0, 4)
        )
        self.entry_harga = ctk.CTkEntry(baris_angka, height=36, placeholder_text="5000000")
        self.entry_harga.grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(2, 0))

        ctk.CTkLabel(baris_angka, text="Kapasitas (Org)", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=0, column=1, sticky="w", padx=(4, 0)
        )
        self.entry_kapasitas = ctk.CTkEntry(baris_angka, height=36, placeholder_text="200")
        self.entry_kapasitas.grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(2, 0))

        ctk.CTkLabel(kiri, text="Status Paket", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=5, column=0, sticky="w", padx=14
        )
        self.seg_status = ctk.CTkSegmentedButton(
            kiri, values=["Aktif", "Nonaktif"], height=34,
            selected_color="#096788", selected_hover_color="#07536F", text_color="#102E42"
        )
        self.seg_status.set("Aktif")
        self.seg_status.grid(row=6, column=0, sticky="ew", padx=14, pady=(4, 12))

        ctk.CTkLabel(kiri, text="Fasilitas Termasuk", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=7, column=0, sticky="w", padx=14
        )
        baris_fas = ctk.CTkFrame(kiri, fg_color="transparent")
        baris_fas.grid(row=8, column=0, sticky="ew", padx=14, pady=(4, 6))
        baris_fas.grid_columnconfigure(0, weight=1)

        self.entry_fasilitas = ctk.CTkEntry(
            baris_fas, height=36, placeholder_text="Ketik fasilitas (mis: Sound System)"
        )
        self.entry_fasilitas.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.entry_fasilitas.bind("<Return>", lambda _: self.tambah_item_fasilitas())

        ctk.CTkButton(
            baris_fas, text="+ Tambah", width=88, height=36,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.tambah_item_fasilitas
        ).grid(row=0, column=1)

        self.wadah_fasilitas = ctk.CTkFrame(
            kiri, fg_color="#F4F9FC", corner_radius=8, border_width=1, border_color="#CADDE8"
        )
        self.wadah_fasilitas.grid(row=9, column=0, sticky="ew", padx=14, pady=(0, 14))
        self.wadah_fasilitas.grid_columnconfigure(0, weight=1)
        self.render_fasilitas_form()

        ctk.CTkButton(
            kiri, text="Simpan Paket Baru", height=40,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self.simpan_paket
        ).grid(row=10, column=0, sticky="ew", padx=14, pady=(0, 14))

        kolom_kanan = ctk.CTkFrame(self, fg_color="transparent")
        kolom_kanan.grid(row=0, column=1, sticky="nsew", padx=(4, 10), pady=10)
        kolom_kanan.grid_columnconfigure(0, weight=1)
        kolom_kanan.grid_rowconfigure(1, weight=1)

        header_katalog = ctk.CTkFrame(kolom_kanan, fg_color="transparent")
        header_katalog.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        header_katalog.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_katalog, text="Daftar Katalog Paket Acara",
            font=ctk.CTkFont(size=19, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=4)

        self.lbl_ringkasan_paket = ctk.CTkLabel(
            header_katalog, text="", text_color="#426176", font=ctk.CTkFont(size=14, weight="bold")
        )
        self.lbl_ringkasan_paket.grid(row=0, column=1, sticky="e", padx=4)

        self.kanan = ctk.CTkScrollableFrame(kolom_kanan, fg_color="transparent")
        self.kanan.grid(row=1, column=0, sticky="nsew")
        self.kanan.grid_columnconfigure(0, weight=1)

        self.refresh()

    def tambah_item_fasilitas(self):
        teks = self.entry_fasilitas.get().strip()
        if not teks:
            return
        if any(item.casefold() == teks.casefold() for item in self.daftar_fasilitas_baru):
            messagebox.showwarning("Duplikat", f"Fasilitas '{teks}' sudah ada di daftar.", parent=self)
            return
        self.daftar_fasilitas_baru.append(teks)
        self.entry_fasilitas.delete(0, "end")
        self.render_fasilitas_form()

    def hapus_item_fasilitas(self, index):
        if 0 <= index < len(self.daftar_fasilitas_baru):
            self.daftar_fasilitas_baru.pop(index)
            self.render_fasilitas_form()

    def render_fasilitas_form(self):
        for w in self.wadah_fasilitas.winfo_children():
            w.destroy()

        if not self.daftar_fasilitas_baru:
            ctk.CTkLabel(
                self.wadah_fasilitas,
                text="Belum ada fasilitas ditambahkan.\nKetik di atas lalu klik '+ Tambah'.",
                text_color="#426176", font=ctk.CTkFont(size=13), justify="center"
            ).grid(row=0, column=0, pady=14, padx=10)
            return

        for idx, item in enumerate(self.daftar_fasilitas_baru):
            baris = ctk.CTkFrame(self.wadah_fasilitas, fg_color="#FFFFFF", corner_radius=6)
            baris.grid(row=idx, column=0, sticky="ew", padx=8, pady=(6 if idx == 0 else 3, 6 if idx == len(self.daftar_fasilitas_baru) - 1 else 3))
            baris.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                baris, text=f"✓  {item}", anchor="w", font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#102E42"
            ).grid(row=0, column=0, sticky="w", padx=10, pady=4)

            ctk.CTkButton(
                baris, text="✕", width=26, height=24,
                fg_color="#FEE2E2", hover_color="#FECACA", text_color="#991B1B",
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda i=idx: self.hapus_item_fasilitas(i)
            ).grid(row=0, column=1, padx=6, pady=4)

    def refresh(self):
        for widget in self.kanan.winfo_children():
            widget.destroy()

        semua_paket = list(self.vendor.paket.values())
        jml_aktif = sum(1 for p in semua_paket if p.aktif)
        self.lbl_ringkasan_paket.configure(text=f"{jml_aktif} Aktif  ·  {len(semua_paket) - jml_aktif} Nonaktif")

        if not semua_paket:
            ctk.CTkLabel(self.kanan, text="Belum ada paket tersedia.", text_color="#426176").grid(
                row=0, column=0, pady=30
            )
            return

        for baris, p in enumerate(semua_paket):
            kartu = ctk.CTkFrame(
                self.kanan,
                fg_color="#FFFFFF" if p.aktif else "#F8FAFC",
                corner_radius=12,
                border_width=1,
                border_color="#CADDE8" if p.aktif else "#DCE3E8",
            )
            kartu.grid(row=baris, column=0, sticky="ew", pady=(0, 10))
            kartu.grid_columnconfigure(0, weight=1)

            atas = ctk.CTkFrame(kartu, fg_color="transparent")
            atas.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
            atas.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                atas, text=f"PKT-{p.id:02d}", fg_color="#E2F0F6", text_color="#096788",
                corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=12, weight="bold")
            ).grid(row=0, column=0, padx=(0, 8))

            ctk.CTkLabel(
                atas, text=p.nama, anchor="w",
                font=ctk.CTkFont(size=17, weight="bold"),
                text_color="#102E42" if p.aktif else "#54616B"
            ).grid(row=0, column=1, sticky="w")

            bg_st, fg_st, teks_st = (
                ("#DCFCE7", "#166534", "● AKTIF") if p.aktif else ("#EBEDEF", "#464E57", "● NONAKTIF")
            )
            ctk.CTkLabel(
                atas, text=teks_st, fg_color=bg_st, text_color=fg_st,
                corner_radius=6, padx=10, pady=3, font=ctk.CTkFont(size=12, weight="bold")
            ).grid(row=0, column=2, padx=(8, 8))

            ctk.CTkButton(
                atas,
                text="Nonaktifkan" if p.aktif else "Aktifkan",
                width=110, height=30,
                fg_color="#F1F5F9" if p.aktif else "#096788",
                hover_color="#E2E8F0" if p.aktif else "#07536F",
                text_color="#334155" if p.aktif else "#FFFFFF",
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda pid=p.id, st=not p.aktif: self.ubah_status(pid, st)
            ).grid(row=0, column=3)

            info_box = ctk.CTkFrame(kartu, fg_color="#F4F9FC", corner_radius=8)
            info_box.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))

            harga_str = f"Rp{p.harga:,}".replace(",", ".")
            ctk.CTkLabel(
                info_box, text=f"Harga Paket:  {harga_str}",
                font=ctk.CTkFont(size=15, weight="bold"), text_color="#096788"
            ).pack(side="left", padx=12, pady=6)

            ctk.CTkLabel(
                info_box, text=f"Kapasitas Maksimal:  {p.kapasitas} Orang",
                font=ctk.CTkFont(size=14, weight="bold"), text_color="#102E42"
            ).pack(side="right", padx=12, pady=6)

            fas_frame = ctk.CTkFrame(kartu, fg_color="transparent")
            fas_frame.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))

            ctk.CTkLabel(
                fas_frame, text="Fasilitas yang didapatkan:",
                font=ctk.CTkFont(size=13, weight="bold"), text_color="#426176"
            ).pack(anchor="w", pady=(0, 4))

            daftar_item = [f.strip() for f in p.fasilitas.split(",") if f.strip()]
            baris_chip = ctk.CTkFrame(fas_frame, fg_color="transparent")
            baris_chip.pack(fill="x")
            for idx_f, fas in enumerate(daftar_item):
                chip = ctk.CTkLabel(
                    baris_chip, text=f"• {fas}", fg_color="#E8F2F7", text_color="#102E42",
                    corner_radius=6, padx=9, pady=3, font=ctk.CTkFont(size=13)
                )
                chip.grid(row=idx_f // 3, column=idx_f % 3, sticky="w", padx=(0, 6), pady=2)

    def simpan_paket(self):
        try:
            sisa_ketik = self.entry_fasilitas.get().strip()
            if sisa_ketik:
                self.daftar_fasilitas_baru.append(sisa_ketik)
                self.entry_fasilitas.delete(0, "end")

            if not self.daftar_fasilitas_baru:
                raise ValueError("Tambahkan minimal 1 fasilitas menggunakan tombol '+ Tambah'.")

            harga_str = self.entry_harga.get().strip()
            kap_str = self.entry_kapasitas.get().strip()
            if not harga_str.isdecimal() or not kap_str.isdecimal():
                raise ValueError("Harga dan kapasitas harus berupa angka bulat.")

            fasilitas_gabung = ", ".join(self.daftar_fasilitas_baru)
            paket_baru = self.vendor.simpan_paket(
                self.entry_nama.get(),
                int(harga_str),
                int(kap_str),
                fasilitas_gabung,
            )

            status_aktif = self.seg_status.get() == "Aktif"
            if not status_aktif:
                self.vendor.atur_status_paket(paket_baru.id, False)

            for e in (self.entry_nama, self.entry_harga, self.entry_kapasitas, self.entry_fasilitas):
                e.delete(0, "end")
            self.daftar_fasilitas_baru.clear()
            self.seg_status.set("Aktif")
            self.render_fasilitas_form()

            self.refresh()
            self.on_paket_berubah()
            messagebox.showinfo("Sukses", "Paket baru berhasil ditambahkan.")
        except ValueError as err:
            messagebox.showerror("Gagal", str(err))

    def ubah_status(self, id_paket, status_baru):
        self.vendor.atur_status_paket(id_paket, status_baru)
        self.refresh()
        self.on_paket_berubah()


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