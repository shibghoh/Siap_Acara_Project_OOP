import customtkinter as ctk
from tkinter import messagebox

from ui.operasional_gui import WARNA_PRIORITAS
from services.vendor_services import DIVISI, TIM


def rupiah(nilai):
    return f"Rp{nilai:,}".replace(",", ".")


class FrameKru(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor, on_change):
        super().__init__(master)
        self.vendor = vendor
        self.on_change = on_change
        self.proyek = {}
        self.pilihan_kru = {}
        self.pilihan_tugas = {}
        self.map_tim = {f"{kode} - {nama}": kode for kode, nama in TIM.items()}
        self.grid_columnconfigure(0, weight=1)

        bar_atas = ctk.CTkFrame(self, fg_color="transparent")
        bar_atas.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 4))
        bar_atas.grid_columnconfigure(1, weight=1)

        self.mode = ctk.CTkSegmentedButton(
            bar_atas, values=["Kelola Kru & Honor", "Tugas Saya"],
            command=lambda _: self.render()
        )
        self.mode.set("Kelola Kru & Honor")
        self.mode.grid(row=0, column=0, sticky="w", padx=(0, 12))

        self.menu_tim = ctk.CTkOptionMenu(
            bar_atas, height=35, values=list(self.map_tim),
            command=lambda _: self.refresh()
        )
        self.menu_tim.set(next(iter(self.map_tim)))
        self.menu_tim.grid(row=0, column=1, sticky="e")

        self.menu = ctk.CTkOptionMenu(self, height=35, values=["Pilih proyek"], command=lambda _: self.render())
        self.menu.grid(row=1, column=0, sticky="ew", padx=14, pady=4)

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=2, column=0, sticky="ew", padx=14, pady=8)

    def kode_tim_aktif(self):
        return self.map_tim[self.menu_tim.get()]

    def refresh(self, pid=None):
        if pid is not None:
            pesanan_target = self.vendor.pesanan.get(pid)
            if pesanan_target is not None and pesanan_target.tim in TIM:
                label_tim = f"{pesanan_target.tim} - {TIM[pesanan_target.tim]}"
                self.menu_tim.set(label_tim)

        kode_tim = self.kode_tim_aktif()
        self.proyek = {
            f"#{p.id_pesanan}   {p.nama_pelanggan}   /   {p.tanggal_acara}": p
            for p in self.vendor.jadwal()
            if p.tim == kode_tim
        }
        labels = list(self.proyek) or [f"Belum ada proyek untuk {TIM[kode_tim]}"]
        old = self.menu.get()
        selected = next(
            (key for key, p in self.proyek.items() if p.id_pesanan == pid),
            old if old in labels else labels[0],
        )
        self.menu.configure(values=labels)
        self.menu.set(selected)
        self.render()

    def aksi(self, fungsi):
        try:
            fungsi()
        except (ValueError, OSError) as error:
            messagebox.showerror("Kru proyek", str(error), parent=self)

    def kartu(self, judul):
        frame = ctk.CTkFrame(self.body, fg_color="white", corner_radius=12)
        frame.pack(fill="x", pady=(0, 12))
        self.teks(frame, judul, tebal=True)
        return frame

    @staticmethod
    def teks(frame, isi, tebal=False):
        label = ctk.CTkLabel(frame, text=isi, anchor="w", justify="left", wraplength=830,
                             font=ctk.CTkFont(size=19 if tebal else 16, weight="bold" if tebal else "normal"))
        label.pack(fill="x", padx=14, pady=(8, 4))
        return label

    def tombol(self, frame, judul, fungsi):
        btn = ctk.CTkButton(frame, text=judul, command=lambda: self.aksi(fungsi))
        btn.pack(anchor="w", padx=14, pady=8)
        return btn

    def buat_ringkasan_kotak(self, parent, item_kotak):
        wadah = ctk.CTkFrame(parent, fg_color="transparent")
        wadah.pack(fill="x", padx=14, pady=(4, 10))
        for idx, (judul, nilai, bg, fg) in enumerate(item_kotak):
            wadah.grid_columnconfigure(idx, weight=1, uniform="ringkasan_honor")
            kotak = ctk.CTkFrame(wadah, fg_color=bg, corner_radius=10)
            kotak.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 6, 0))
            ctk.CTkLabel(
                kotak, text=judul, text_color=fg, font=ctk.CTkFont(size=13, weight="bold")
            ).pack(anchor="w", padx=12, pady=(8, 0))
            ctk.CTkLabel(
                kotak, text=nilai, text_color=fg, font=ctk.CTkFont(size=19, weight="bold")
            ).pack(anchor="w", padx=12, pady=(2, 8))

    def buat_tabel_kru(self, parent, headers, baris_data, mode_proyek=True, p=None):
        tabel = ctk.CTkFrame(parent, fg_color="#F8FBFD", corner_radius=10, border_width=1, border_color="#D5E4ED")
        tabel.pack(fill="x", padx=14, pady=(2, 14))
        for col_idx, weight in enumerate((2, 2, 1, 1)):
            tabel.grid_columnconfigure(col_idx, weight=weight, uniform="kolom_kru")

        for col_idx, judul in enumerate(headers):
            header_lbl = ctk.CTkLabel(
                tabel, text=judul, fg_color="#E2F0F6", text_color="#102E42",
                anchor="w", padx=12, pady=8, font=ctk.CTkFont(size=14, weight="bold")
            )
            header_lbl.grid(row=0, column=col_idx, sticky="ew")

        if not baris_data:
            ctk.CTkLabel(tabel, text="Belum ada data anggota tim.", text_color="#426176").grid(
                row=1, column=0, columnspan=len(headers), pady=16
            )
            return

        for row_idx, item in enumerate(baris_data, 1):
            bg_baris = "#FFFFFF" if row_idx % 2 == 1 else "#F3F8FB"
            if mode_proyek:
                k = item
                nilai_kolom = (k.nama, k.divisi, rupiah(k.honor))
            else:
                nama, divisi, honor = item
                nilai_kolom = (nama, divisi, rupiah(honor))

            for col_idx, teks_sel in enumerate(nilai_kolom):
                ctk.CTkLabel(
                    tabel, text=teks_sel, fg_color=bg_baris, text_color="#102E42",
                    anchor="w", padx=12, pady=8, font=ctk.CTkFont(size=14)
                ).grid(row=row_idx, column=col_idx, sticky="nsew")

            sel_aksi = ctk.CTkFrame(tabel, fg_color=bg_baris, corner_radius=0)
            sel_aksi.grid(row=row_idx, column=3, sticky="nsew")

            if mode_proyek:
                if k.dibayar:
                    ctk.CTkLabel(
                        sel_aksi, text="Sudah Dibayar", fg_color="#DCFCE7", text_color="#166534",
                        corner_radius=6, padx=10, pady=3, font=ctk.CTkFont(size=13, weight="bold")
                    ).pack(anchor="w", padx=12, pady=6)
                else:
                    ctk.CTkButton(
                        sel_aksi, text="Catat Bayar", width=115, height=28,
                        font=ctk.CTkFont(size=13, weight="bold"),
                        command=lambda kru=k: self.aksi(lambda: self.bayar(p, kru))
                    ).pack(anchor="w", padx=12, pady=6)
            else:
                ctk.CTkLabel(
                    sel_aksi, text="Anggota Tetap", fg_color="#DCEFFA", text_color="#155274",
                    corner_radius=6, padx=10, pady=3, font=ctk.CTkFont(size=13, weight="bold")
                ).pack(anchor="w", padx=12, pady=6)

    def render(self):
        for w in self.body.winfo_children():
            w.destroy()
        kode_tim = self.kode_tim_aktif()
        nama_tim = TIM[kode_tim]
        p = self.proyek.get(self.menu.get())

        if p is None:
            anggota_tetap = self.vendor.kru_tim.get(kode_tim, ())
            total_standar = sum(item[2] for item in anggota_tetap)
            info = self.kartu(f"Daftar Anggota Tetap — {nama_tim} ({kode_tim})")
            self.teks(info, f"Belum ada proyek terkonfirmasi untuk {nama_tim}. Berikut struktur kru dari kru_tim.csv:")
            self.buat_ringkasan_kotak(info, (
                ("Jumlah Anggota", f"{len(anggota_tetap)} Orang", "#DCEFFA", "#155274"),
                ("Total Standar Honor", rupiah(total_standar), "#E2F0F6", "#102E42"),
            ))
            self.buat_tabel_kru(
                info,
                ("Nama Anggota", "Divisi", "Standar Honor", "Status"),
                anggota_tetap,
                mode_proyek=False,
            )
            return

        self.pilihan_kru = {f"{k.nama}   /   {k.divisi}": k for k in p.kru.values()}
        if self.mode.get() == "Tugas Saya":
            self.lapangan(p)
        else:
            self.kelola(p)

    def kelola(self, p):
        nama_tim = TIM[p.tim]
        total = sum(k.honor for k in p.kru.values())
        lunas = sum(k.honor for k in p.kru.values() if k.dibayar)
        sisa = total - lunas

        daftar = self.kartu(f"Honor Kru {nama_tim} ({p.tim})")
        self.buat_ringkasan_kotak(daftar, (
            ("Total Honor Tim", rupiah(total), "#DCEFFA", "#155274"),
            ("Sudah Dibayar", rupiah(lunas), "#DCFCE7", "#166534"),
            ("Belum Dibayar", rupiah(sisa), "#FEF3C7" if sisa > 0 else "#F3F5F6", "#92400E" if sisa > 0 else "#54616B"),
        ))
        self.buat_tabel_kru(
            daftar,
            ("Nama Anggota", "Divisi", "Honor Proyek", "Status / Tindakan"),
            list(p.kru.values()),
            mode_proyek=True,
            p=p,
        )

        form = self.kartu(f"Tambah Anggota Cadangan ke {nama_tim}")
        nama = ctk.CTkEntry(form, height=35, placeholder_text="Nama anggota")
        nama.pack(fill="x", padx=14, pady=4)
        divisi = ctk.CTkOptionMenu(form, height=35, values=list(DIVISI))
        divisi.pack(anchor="w", padx=14, pady=4)
        honor = ctk.CTkEntry(form, height=35, placeholder_text="Honor per proyek (Rp)")
        honor.pack(fill="x", padx=14, pady=4)

        def simpan():
            if not honor.get().strip().isdecimal():
                raise ValueError("Masukkan nominal honor dalam rupiah, misalnya 250000.")
            self.vendor.tambah_kru(p.id_pesanan, nama.get(), divisi.get(), int(honor.get()))
            self.render()
        self.tombol(form, "Tambah anggota", simpan)

        form = self.kartu(f"Penugasan Lapangan ({nama_tim})")
        self.pilihan_tugas = {f"#{t.id}   {t.judul}": t for t in p.get_todo_list().get_daftar_tugas() if not t.selesai}
        if not self.pilihan_tugas or not self.pilihan_kru:
            self.teks(form, "Buat tugas di tab Checklist Tugas untuk mulai menugaskan anggota tim.")
            return
        tugas = ctk.CTkOptionMenu(form, height=35, values=list(self.pilihan_tugas))
        tugas.pack(fill="x", padx=14, pady=4)
        kru = ctk.CTkOptionMenu(form, height=35, values=list(self.pilihan_kru))
        kru.pack(fill="x", padx=14, pady=4)
        jam = ctk.CTkEntry(form, height=35, placeholder_text="Jam tugas (HH:MM)")
        jam.pack(fill="x", padx=14, pady=4)
        instruksi = ctk.CTkEntry(form, height=35, placeholder_text="Instruksi lapangan")
        instruksi.pack(fill="x", padx=14, pady=4)

        def pilih(label):
            t = self.pilihan_tugas[label]
            cocok = [key for key, k in self.pilihan_kru.items() if not t.divisi or k.divisi in t.divisi]
            kru.configure(values=cocok or ["Belum ada kru dari divisi tugas"])
            kru.set(next((key for key in cocok if self.pilihan_kru[key].id == t.id_kru),
                         cocok[0] if cocok else "Belum ada kru dari divisi tugas"))
            for entry, nilai in ((jam, t.jam), (instruksi, t.keterangan)):
                entry.delete(0, "end")
                entry.insert(0, nilai)
        tugas.configure(command=pilih)
        pilih(tugas.get())

        def tugaskan():
            k = self.pilihan_kru.get(kru.get())
            if k is None:
                raise ValueError("Daftarkan kru dari divisi yang menangani tugas ini.")
            self.vendor.tugaskan_kru(p.id_pesanan, self.pilihan_tugas[tugas.get()].id,
                                     k.id, jam.get(), instruksi.get())
            self.on_change()
            messagebox.showinfo("Penugasan", f"Tugas disimpan untuk {k.nama}.", parent=self)
        self.tombol(form, "Simpan penugasan", tugaskan)

    def bayar(self, p, k):
        if messagebox.askyesno("Konfirmasi honor", f"Catat {rupiah(k.honor)} untuk {k.nama} sebagai sudah dibayar?", parent=self):
            self.vendor.bayar_honor(p.id_pesanan, k.id)
            self.render()

    def lapangan(self, p):
        nama_tim = TIM[p.tim]
        form = self.kartu(f"Tugas Lapangan — {nama_tim}")
        if not self.pilihan_kru:
            self.teks(form, "Belum ada anggota pada proyek ini.")
            return
        menu = ctk.CTkOptionMenu(form, height=35, values=list(self.pilihan_kru))
        menu.pack(fill="x", padx=14, pady=6)
        detail = ctk.CTkFrame(form, fg_color="transparent")
        detail.pack(fill="x")

        def tampil(label):
            for w in detail.winfo_children():
                w.destroy()
            k = self.pilihan_kru[label]
            self.teks(detail, f"{p.lokasi}   ·   Acara {p.tanggal_acara}   ·   {k.divisi}")
            self.teks(detail, f"Honor {rupiah(k.honor)}   ·   {'Sudah dibayar' if k.dibayar else 'Belum dibayar'}")
            tugas = [t for t in p.get_todo_list().get_daftar_tugas() if t.id_kru == k.id]
            if not tugas:
                self.teks(detail, "Belum ada tugas untuk anggota ini.")
            for t in tugas:
                kode, label_status, _ = t.tingkat_prioritas()
                bg, fg = WARNA_PRIORITAS[kode]
                ctk.CTkLabel(
                    detail, text=label_status, fg_color=bg, text_color=fg,
                    corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=13, weight="bold")
                ).pack(anchor="w", padx=14, pady=(8, 0))
                self.teks(detail, f"{t.jam}   {t.judul}", tebal=True)
                self.teks(detail, f"Tenggat {t.tenggat}   ·   {t.keterangan}")
                if not t.selesai:
                    self.tombol(detail, "Tandai selesai", lambda tid=t.id: selesai(tid))

        def selesai(tid):
            self.vendor.tandai_selesai(p.id_pesanan, tid)
            self.on_change()
            tampil(menu.get())
        menu.configure(command=tampil)
        tampil(menu.get())