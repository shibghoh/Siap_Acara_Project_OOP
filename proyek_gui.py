import calendar
from collections import Counter
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from kru_gui import rupiah
from models import DIKONFIRMASI, MENUNGGU, DITOLAK
from vendor_services import TIM

BULAN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
WARNA_STATUS = {
    DIKONFIRMASI: ("#DCEFFA", "#155274"), MENUNGGU: ("#EDE6FC", "#57388B"),
    DITOLAK: ("#EBEDEF", "#464E57"), "LUNAS": ("#DBF3E7", "#175A3B"),
    "DP / CICILAN": ("#FFF0CF", "#77500A"), "BELUM BAYAR": ("#FCE3E1", "#8F302C"),
}


def tanggal(d):
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"


class FrameDaftarProyek(ctk.CTkFrame):
    def __init__(self, master, vendor, on_buka_keuangan, on_buka_checklist, on_baru):
        super().__init__(master)
        self.vendor = vendor
        self.aksi = (("Keuangan", on_buka_keuangan), ("Checklist", on_buka_checklist))
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 4))
        bar.grid_columnconfigure(0, weight=1)
        self.cari = ctk.CTkEntry(bar, placeholder_text="Cari nama klien atau instansi")
        self.cari.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.cari.bind("<KeyRelease>", lambda _: self.refresh())
        ctk.CTkButton(bar, text="+ Proyek Baru", command=on_baru).grid(row=0, column=1)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))
        self.filter = []
        for i, (label, values) in enumerate((
            ("Tanggal acara", []), ("Pembayaran", list(WARNA_STATUS)[3:]),
            ("Status proyek", [MENUNGGU, DIKONFIRMASI, DITOLAK]), ("Tim", list(TIM)))):
            bar.grid_columnconfigure(i, weight=1, uniform="filter")
            ctk.CTkLabel(bar, text=label).grid(row=0, column=i, sticky="w")
            menu = ctk.CTkOptionMenu(bar, width=90, dynamic_resizing=False,
                                     values=["Semua"] + values, command=lambda _: self.refresh())
            menu.grid(row=1, column=i, sticky="ew", padx=(0, 8))
            self.filter.append(menu)

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, width=1, height=1)
        self.canvas.grid(row=2, column=0, sticky="nsew", padx=(12, 0))
        for arah, row, col, sticky, view in (
                ("horizontal", 3, 0, "ew", self.canvas.xview),
                ("vertical", 2, 1, "ns", self.canvas.yview)):
            scroll = ttk.Scrollbar(self, orient=arah, command=view)
            scroll.grid(row=row, column=col, sticky=sticky)
            self.canvas.configure(**{("x" if row == 3 else "y") + "scrollcommand": scroll.set})
        self.tabel = ctk.CTkFrame(self.canvas, fg_color="white", corner_radius=0)
        window = self.canvas.create_window(0, 0, window=self.tabel, anchor="nw")
        def ukuran(_):
            width = max(self.canvas.winfo_width(), self.tabel.winfo_reqwidth())
            if int(self.canvas.itemcget(window, "width")) != width:
                self.canvas.itemconfigure(window, width=width)
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.tabel.bind("<Configure>", ukuran)
        self.canvas.bind("<Configure>", ukuran)
        self.tabel.grid_columnconfigure(0, weight=1)

    def refresh(self):
        daftar = sorted(self.vendor.pesanan.values(), key=lambda p: (p.tanggal_acara, p.id_pesanan))
        dates = ["Semua"] + [tanggal(d) for d in sorted({p.tanggal_acara for p in daftar})]
        self.filter[0].configure(values=dates)
        if self.filter[0].get() not in dates:
            self.filter[0].set("Semua")
        pilihan = [w.get() for w in self.filter]
        for w in self.tabel.winfo_children():
            w.destroy()
        for col, label in enumerate(("Klien / Tim", "Tanggal acara", "Lokasi", "Nilai proyek",
                                     "Kesiapan", "Pembayaran", "Status proyek", "Tindakan")):
            ctk.CTkLabel(self.tabel, text=label, fg_color="#E6F1F6", anchor="w", padx=8,
                         font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=col, sticky="ew")
        row = 0
        for p in daftar:
            aktif = p.get_status() == DIKONFIRMASI
            bayar = p.status_bayar if aktif else "—"
            fields = (tanggal(p.tanggal_acara), bayar, p.get_status(), p.tim)
            if self.cari.get().strip().casefold() not in p.nama_pelanggan.casefold() or any(
                    f != "Semua" and f != v for f, v in zip(pilihan, fields)):
                continue
            row += 1
            for col, value in enumerate((f"{p.nama_pelanggan}\n#{p.id_pesanan} · {p.tim}",
                                         fields[0], p.lokasi, rupiah(p.total_tagihan))):
                ctk.CTkLabel(self.tabel, text=value, justify="left", wraplength=180,
                             font=ctk.CTkFont(size=15)).grid(row=row, column=col, sticky="w", padx=8, pady=5)
            percent = p.get_todo_list().hitung_progres()
            cell = ctk.CTkFrame(self.tabel, fg_color="transparent")
            cell.grid(row=row, column=4, padx=8)
            ctk.CTkLabel(cell, text=f"{percent:.0f}%").pack(anchor="w")
            progress = ctk.CTkProgressBar(cell, width=66, height=6, progress_color="#0D7795")
            progress.pack()
            progress.set(percent / 100)
            for col, value in ((5, bayar), (6, p.get_status())):
                bg, fg = WARNA_STATUS.get(value, ("#F3F5F6", "#54616B"))
                ctk.CTkLabel(self.tabel, text=value.capitalize(), fg_color=bg, text_color=fg,
                             corner_radius=6, padx=6, font=ctk.CTkFont(size=14)).grid(row=row, column=col, padx=4)
            actions = ctk.CTkFrame(self.tabel, fg_color="transparent")
            actions.grid(row=row, column=7, padx=6, pady=6)
            for label, callback in self.aksi:
                ctk.CTkButton(actions, text=label, width=76, height=27, font=ctk.CTkFont(size=14),
                              state="normal" if aktif else "disabled", text_color_disabled="#545F68",
                              fg_color="#096788" if aktif else "#E1E5E8",
                              command=lambda pid=p.id_pesanan, fn=callback: fn(pid)).pack(side="left", padx=2)
        if not row:
            ctk.CTkLabel(self.tabel, text="Tidak ada proyek yang cocok." if daftar else "Belum ada proyek.").grid(
                row=1, column=0, columnspan=8, pady=24)


class FrameDashboard(ctk.CTkScrollableFrame):
    def __init__(self, master, vendor):
        super().__init__(master, fg_color="transparent")
        self.vendor = vendor
        self.hari = date.today()
        self.grid_columnconfigure((0, 1), weight=1, uniform="kolom")

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        today = date.today()
        jadwal = self.vendor.jadwal()
        aktif = [p for p in jadwal if p.tanggal_acara >= today]
        strip = ctk.CTkFrame(self, fg_color="transparent")
        strip.grid(row=0, column=0, columnspan=2, sticky="ew")
        for i, (label, nilai) in enumerate((
                ("Proyek aktif mulai hari ini", len(aktif)), ("Pembayaran diterima", rupiah(sum(p.dibayar for p in jadwal))),
                ("Sisa tagihan klien", rupiah(sum(p.sisa_tagihan for p in jadwal))))):
            strip.grid_columnconfigure(i, weight=1, uniform="metric")
            card = ctk.CTkFrame(strip)
            card.grid(row=0, column=i, sticky="nsew", padx=4, pady=4)
            ctk.CTkLabel(card, text=label, text_color="#426176").pack(anchor="w", padx=12, pady=(8, 0))
            ctk.CTkLabel(card, text=str(nilai), font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=12, pady=(0, 8))

        left = self.panel(1, 0, "Kalender acara")
        right = self.panel(1, 1, tanggal(self.hari))
        nav = ctk.CTkFrame(left, fg_color="transparent")
        nav.pack(fill="x", padx=8)
        for step, label, side in ((-1, "‹", "left"), (1, "›", "right")):
            ctk.CTkButton(nav, text=label, width=32, command=lambda s=step: self.ganti_bulan(s)).pack(side=side)
        ctk.CTkLabel(nav, text=f"{BULAN[self.hari.month-1]} {self.hari.year}").pack()
        grid = ctk.CTkFrame(left, fg_color="transparent")
        grid.pack(fill="x", padx=8, pady=8)
        booked = {p.tanggal_acara for p in jadwal}
        for i, name in enumerate("Sen Sel Rab Kam Jum Sab Min".split()):
            grid.grid_columnconfigure(i, weight=1, uniform="day")
            ctk.CTkLabel(grid, text=name, font=ctk.CTkFont(size=13)).grid(row=0, column=i)
        for r, week in enumerate(calendar.monthcalendar(self.hari.year, self.hari.month), 1):
            for c, day in enumerate(week):
                if day:
                    d = self.hari.replace(day=day)
                    ctk.CTkButton(grid, text=str(day), width=30, height=28,
                                  fg_color="#096788" if d == self.hari else "#DCEFF6" if d in booked else "#F5F8FA",
                                  text_color="white" if d == self.hari else "#173E52", hover_color="#5094A9",
                                  command=lambda dt=d: self.pilih(dt)).grid(row=r, column=c, sticky="ew", padx=1, pady=1)
        events = [p for p in jadwal if p.tanggal_acara == self.hari]
        free = set(TIM) - {p.tim for p in events}
        stok = self.vendor.sisa_stok(self.hari)
        self.baris(right, "\n".join(f"{p.nama_pelanggan} · {p.tim}" for p in events) or "Tidak ada acara terkonfirmasi.")
        self.baris(right, "Tim tersedia  ·  " + (", ".join(TIM[t] for t in sorted(free)) or "Semua tim bertugas"))
        kru = sorted({k.nama for p in events for k in p.kru.values()})
        self.baris(right, "Kru terdaftar hari itu  ·  " + (", ".join(kru) or "Belum ada"))
        self.baris(right, "Sisa stok  ·  " + ", ".join(f"{n} {v}" for n,v in stok.items() if v is not None))
        upcoming = self.panel(2, 0, "Acara dalam 30 hari")
        low = self.panel(2, 1, "Kesiapan di bawah 50%")
        for card, lines, empty in (
            (upcoming, [f"{tanggal(p.tanggal_acara)} · {p.nama_pelanggan}" for p in aktif
                        if p.tanggal_acara <= today + timedelta(days=30)], "Belum ada acara dalam 30 hari."),
            (low, [f"{p.nama_pelanggan} · {p.get_todo_list().hitung_progres():.0f}%" for p in aktif
                   if p.get_todo_list().hitung_progres() < 50], "Tidak ada proyek dengan kesiapan rendah.")):
            self.baris(card, "\n".join(lines) or empty)
        conflicts = self.panel(3, 0, "Potensi bentrok tim", span=2)
        counts = Counter((p.tanggal_acara, p.tim) for p in self.vendor.pesanan.values()
                         if p.get_status() != DITOLAK and p.tanggal_acara >= today)
        self.baris(conflicts, "\n".join(f"{tanggal(d)} · {tim} · {n} proyek" for (d,tim),n in sorted(counts.items())
                                       if n > 1) or "Tidak ada jadwal tim yang bertumpuk.")

    def panel(self, row, col, title, span=1):
        card = ctk.CTkFrame(self)
        card.grid(row=row, column=col, columnspan=span, sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=12, pady=8)
        return card

    def baris(self, frame, text):
        label = ctk.CTkLabel(frame, text=text, justify="left", anchor="w", wraplength=320)
        label.pack(fill="x", padx=12, pady=(0, 8))

    def pilih(self, d):
        self.hari = d
        self.refresh()

    def ganti_bulan(self, step):
        month = self.hari.replace(day=1)
        other = month - timedelta(days=1) if step < 0 else month + timedelta(days=32)
        self.pilih(other.replace(day=1))
