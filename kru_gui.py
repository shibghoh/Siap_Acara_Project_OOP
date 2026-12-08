import customtkinter as ctk
from tkinter import messagebox

from Siap_Acara_GitHub.vendor_services import DIVISI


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
        self.grid_columnconfigure(0, weight=1)
        self.mode = ctk.CTkSegmentedButton(self, values=["Kelola Kru & Honor", "Tugas Saya"],
                                            command=lambda _: self.refresh())
        self.mode.set("Kelola Kru & Honor")
        self.mode.grid(row=0, column=0, sticky="w", padx=14, pady=10)
        self.menu = ctk.CTkOptionMenu(self, height=35, values=["Pilih proyek"], command=lambda _: self.render())
        self.menu.grid(row=1, column=0, sticky="ew", padx=14, pady=4)
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=2, column=0, sticky="ew", padx=14, pady=8)

    def refresh(self, pid=None):
        self.proyek = {f"#{p.id_pesanan}   {p.nama_pelanggan}   /   {p.tanggal_acara}": p
                       for p in self.vendor.jadwal()}
        labels = list(self.proyek) or ["Belum ada proyek dikonfirmasi"]
        old = self.menu.get()
        selected = next((key for key, p in self.proyek.items() if p.id_pesanan == pid),
                        old if old in labels else labels[0])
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
        frame.pack(fill="x", pady=(0, 10))
        self.teks(frame, judul, tebal=True)
        return frame

    @staticmethod
    def teks(frame, isi, tebal=False):
        label = ctk.CTkLabel(frame, text=isi, anchor="w", justify="left", wraplength=830,
                             font=ctk.CTkFont(size=19 if tebal else 16, weight="bold" if tebal else "normal"))
        label.pack(fill="x", padx=14, pady=(5, 2))
        return label

    def tombol(self, frame, judul, fungsi):
        btn = ctk.CTkButton(frame, text=judul, command=lambda: self.aksi(fungsi))
        btn.pack(anchor="w", padx=14, pady=8)
        return btn

    def render(self):
        for w in self.body.winfo_children():
            w.destroy()
        p = self.proyek.get(self.menu.get())
        if p is None:
            self.teks(self.body, "Simpan proyek terlebih dahulu.")
            return
        self.pilihan_kru = {f"{k.nama}   /   {k.divisi}": k for k in p.kru.values()}
        if self.mode.get() == "Tugas Saya":
            self.lapangan(p)
        else:
            self.kelola(p)

    def kelola(self, p):
        total = sum(k.honor for k in p.kru.values())
        lunas = sum(k.honor for k in p.kru.values() if k.dibayar)
        daftar = self.kartu("Honor kru proyek")
        self.teks(daftar, f"Total {rupiah(total)}     •     Dibayar {rupiah(lunas)}     •     Belum dibayar {rupiah(total-lunas)}")
        for k in p.kru.values():
            row = ctk.CTkFrame(daftar, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=3)
            ctk.CTkLabel(row, text=f"{k.nama}   ·   {k.divisi}   ·   {rupiah(k.honor)}").pack(side="left")
            if k.dibayar:
                ctk.CTkLabel(row, text="Sudah dibayar", text_color="#14745C").pack(side="right")
            else:
                ctk.CTkButton(row, text="Catat pembayaran", width=160,
                              command=lambda kru=k: self.aksi(lambda: self.bayar(p, kru))).pack(side="right")
        form = self.kartu("Daftarkan anggota")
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
        form = self.kartu("Penugasan lapangan")
        self.pilihan_tugas = {f"#{t.id}   {t.judul}": t for t in p.get_todo_list().get_daftar_tugas() if not t.selesai}
        if not self.pilihan_tugas or not self.pilihan_kru:
            self.teks(form, "Daftarkan anggota dan buat tugas di tab Checklist Tugas untuk mulai menugaskan kru.")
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
        form = self.kartu("Tugas saya di lapangan")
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
                self.teks(detail, f"{t.jam}   {t.judul}   ·   {'Selesai' if t.selesai else 'Belum selesai'}", tebal=True)
                self.teks(detail, f"Tenggat {t.tenggat}   ·   {t.keterangan}")
                if not t.selesai:
                    self.tombol(detail, "Tandai selesai", lambda tid=t.id: selesai(tid))

        def selesai(tid):
            self.vendor.tandai_selesai(p.id_pesanan, tid)
            self.on_change()
            tampil(menu.get())
        menu.configure(command=tampil)
        tampil(menu.get())

