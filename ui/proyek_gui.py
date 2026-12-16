import calendar
from collections import Counter
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from ui.kru_gui import rupiah
from models.models import DIKONFIRMASI, MENUNGGU, DITOLAK
from services.vendor_services import TIM

BULAN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
WARNA_STATUS = {
    DIKONFIRMASI: ("#DCEFFA", "#155274"),
    MENUNGGU: ("#EDE6FC", "#57388B"),
    DITOLAK: ("#EBEDEF", "#464E57"),
    "LUNAS": ("#DBF3E7", "#175A3B"),
    "DP / CICILAN": ("#FFF0CF", "#77500A"),
    "BELUM BAYAR": ("#FCE3E1", "#8F302C"),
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

        bar_filter = ctk.CTkFrame(self, fg_color="transparent")
        bar_filter.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))

        self.filter = []
        for i, (label, values) in enumerate((
            ("Tanggal acara", []),
            ("Pembayaran", list(WARNA_STATUS)[3:]),
            ("Status proyek", [MENUNGGU, DIKONFIRMASI, DITOLAK]),
            ("Tim", list(TIM)),
        )):
            bar_filter.grid_columnconfigure(i, weight=1, uniform="filter")
            ctk.CTkLabel(bar_filter, text=label).grid(row=0, column=i, sticky="w")
            menu = ctk.CTkOptionMenu(
                bar_filter, width=90, dynamic_resizing=False,
                values=["Semua"] + values, command=lambda _: self.refresh()
            )
            menu.grid(row=1, column=i, sticky="ew", padx=(0, 8))
            self.filter.append(menu)

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, width=1, height=1)
        self.canvas.grid(row=2, column=0, sticky="nsew", padx=(12, 0))

        for arah, row, col, sticky, view in (
            ("horizontal", 3, 0, "ew", self.canvas.xview),
            ("vertical", 2, 1, "ns", self.canvas.yview),
        ):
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

        for col, label in enumerate((
            "Klien / Tim", "Tanggal acara", "Lokasi", "Nilai proyek",
            "Kesiapan", "Pembayaran", "Status proyek", "Tindakan"
        )):
            ctk.CTkLabel(
                self.tabel, text=label, fg_color="#E6F1F6", anchor="w", padx=8,
                font=ctk.CTkFont(size=14, weight="bold")
            ).grid(row=0, column=col, sticky="ew")

        row = 0
        for p in daftar:
            aktif = p.get_status() == DIKONFIRMASI
            bayar = p.status_bayar if aktif else "—"
            fields = (tanggal(p.tanggal_acara), bayar, p.get_status(), p.tim)
            if self.cari.get().strip().casefold() not in p.nama_pelanggan.casefold() or any(
                f != "Semua" and f != v for f, v in zip(pilihan, fields)
            ):
                continue

            row += 1
            for col, value in enumerate((
                f"{p.nama_pelanggan}\n#{p.id_pesanan} · {p.tim}",
                fields[0], p.lokasi, rupiah(p.total_tagihan)
            )):
                ctk.CTkLabel(
                    self.tabel, text=value, justify="left", wraplength=180,
                    font=ctk.CTkFont(size=15)
                ).grid(row=row, column=col, sticky="w", padx=8, pady=5)

            percent = p.get_todo_list().hitung_progres()
            cell = ctk.CTkFrame(self.tabel, fg_color="transparent")
            cell.grid(row=row, column=4, padx=8)
            ctk.CTkLabel(cell, text=f"{percent:.0f}%").pack(anchor="w")
            progress = ctk.CTkProgressBar(cell, width=66, height=6, progress_color="#0D7795")
            progress.pack()
            progress.set(percent / 100)

            for col, value in ((5, bayar), (6, p.get_status())):
                bg, fg = WARNA_STATUS.get(value, ("#F3F5F6", "#54616B"))
                ctk.CTkLabel(
                    self.tabel, text=value.capitalize(), fg_color=bg, text_color=fg,
                    corner_radius=6, padx=6, font=ctk.CTkFont(size=14)
                ).grid(row=row, column=col, padx=4)

            actions = ctk.CTkFrame(self.tabel, fg_color="transparent")
            actions.grid(row=row, column=7, padx=6, pady=6)
            for label, callback in self.aksi:
                ctk.CTkButton(
                    actions, text=label, width=76, height=27, font=ctk.CTkFont(size=14),
                    state="normal" if aktif else "disabled", text_color_disabled="#545F68",
                    fg_color="#096788" if aktif else "#E1E5E8",
                    command=lambda pid=p.id_pesanan, fn=callback: fn(pid)
                ).pack(side="left", padx=2)

        if not row:
            ctk.CTkLabel(
                self.tabel,
                text="Tidak ada proyek yang cocok." if daftar else "Belum ada proyek."
            ).grid(row=1, column=0, columnspan=8, pady=24)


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

        # ================= BARIS 0: 3 KARTU RINGKASAN KPI =================
        strip = ctk.CTkFrame(self, fg_color="transparent")
        strip.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))

        data_kpi = (
            ("PROYEK AKTIF", f"{len(aktif)} Acara", "Jadwal mulai hari ini & mendatang", "#096788"),
            ("PEMBAYARAN DITERIMA", rupiah(sum(p.dibayar for p in jadwal)), "Total DP & pelunasan masuk", "#16803D"),
            ("SISA TAGIHAN KLIEN", rupiah(sum(p.sisa_tagihan for p in jadwal)), "Piutang proyek terkonfirmasi", "#B45309"),
        )
        for i, (judul_kpi, nilai_kpi, sub_kpi, aksen) in enumerate(data_kpi):
            strip.grid_columnconfigure(i, weight=1, uniform="metric")
            card = ctk.CTkFrame(
                strip, fg_color="#FFFFFF", corner_radius=12,
                border_width=1, border_color="#CADDE8"
            )
            card.grid(row=0, column=i, sticky="nsew", padx=5, pady=4)
            card.grid_columnconfigure(1, weight=1)

            garis = ctk.CTkFrame(card, width=6, fg_color=aksen, corner_radius=4)
            garis.grid(row=0, column=0, rowspan=3, sticky="ns", padx=(10, 10), pady=12)

            ctk.CTkLabel(
                card, text=judul_kpi, text_color="#426176",
                font=ctk.CTkFont(size=12, weight="bold")
            ).grid(row=0, column=1, sticky="w", pady=(10, 0))

            ctk.CTkLabel(
                card, text=nilai_kpi, text_color="#102E42",
                font=ctk.CTkFont(size=22, weight="bold")
            ).grid(row=1, column=1, sticky="w", pady=(1, 1))

            ctk.CTkLabel(
                card, text=sub_kpi, text_color="#64748B",
                font=ctk.CTkFont(size=12)
            ).grid(row=2, column=1, sticky="w", pady=(0, 10))

        # ================= BARIS 1: KALENDER & DETAIL TANGGAL =================
        left = self.panel(1, 0, "Kalender Jadwal Acara", "Klik tanggal untuk melihat ketersediaan tim & stok")
        right = self.panel(1, 1, f"Detail Tanggal: {tanggal(self.hari)}", "Ringkasan operasional pada tanggal terpilih")

        nav = ctk.CTkFrame(left, fg_color="#F4F9FC", corner_radius=8)
        nav.pack(fill="x", padx=14, pady=(0, 8))
        for step, label, side in ((-1, "‹", "left"), (1, "›", "right")):
            ctk.CTkButton(
                nav, text=label, width=34, height=30,
                command=lambda s=step: self.ganti_bulan(s)
            ).pack(side=side, padx=4, pady=4)
        ctk.CTkLabel(
            nav, text=f"{BULAN[self.hari.month-1]} {self.hari.year}",
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(pady=4)

        grid = ctk.CTkFrame(left, fg_color="transparent")
        grid.pack(fill="x", padx=14, pady=(0, 6))
        booked = {p.tanggal_acara for p in jadwal}
        for i, name in enumerate("Sen Sel Rab Kam Jum Sab Min".split()):
            grid.grid_columnconfigure(i, weight=1, uniform="day")
            ctk.CTkLabel(
                grid, text=name, text_color="#426176",
                font=ctk.CTkFont(size=13, weight="bold")
            ).grid(row=0, column=i, pady=(0, 4))

        for r, week in enumerate(calendar.monthcalendar(self.hari.year, self.hari.month), 1):
            for c, day in enumerate(week):
                if day:
                    d = self.hari.replace(day=day)
                    ctk.CTkButton(
                        grid, text=str(day), width=32, height=30,
                        fg_color="#096788" if d == self.hari else "#DCEFF6" if d in booked else "#F5F8FA",
                        text_color="white" if d == self.hari else "#173E52",
                        hover_color="#5094A9",
                        font=ctk.CTkFont(size=13, weight="bold" if d in booked or d == self.hari else "normal"),
                        command=lambda dt=d: self.pilih(dt)
                    ).grid(row=r, column=c, sticky="ew", padx=2, pady=2)

        legenda_kal = ctk.CTkFrame(left, fg_color="transparent")
        legenda_kal.pack(fill="x", padx=14, pady=(4, 12))
        for warna_kotak, ket_kotak in (("#096788", "Dipilih"), ("#DCEFF6", "Ada Acara"), ("#F5F8FA", "Kosong")):
            ctk.CTkLabel(
                legenda_kal, text="  ", fg_color=warna_kotak, corner_radius=4, width=16, height=16
            ).pack(side="left", padx=(0, 4))
            ctk.CTkLabel(
                legenda_kal, text=ket_kotak, text_color="#426176", font=ctk.CTkFont(size=12)
            ).pack(side="left", padx=(0, 12))

        events = [p for p in jadwal if p.tanggal_acara == self.hari]
        free = set(TIM) - {p.tim for p in events}
        stok = self.vendor.sisa_stok(self.hari)
        kru = sorted({k.nama for p in events for k in p.kru.values()})

        self.sub_kotak(
            right,
            "Acara Terkonfirmasi",
            "\n".join(f"• {p.nama_pelanggan}  ({TIM.get(p.tim, p.tim)})" for p in events) or "Tidak ada acara terkonfirmasi pada tanggal ini.",
            bg="#E6F3FA" if events else "#F8FBFD",
            aksen="#096788",
        )
        self.sub_kotak(
            right,
            "Ketersediaan Tim EO",
            ", ".join(TIM[t] for t in sorted(free)) or "Semua tim sedang bertugas",
            bg="#DCFCE7" if free else "#FEF3C7",
            aksen="#16803D" if free else "#B45309",
        )
        self.sub_kotak(
            right,
            "Kru Bertugas Hari Ini",
            ", ".join(kru) or "Belum ada kru ditugaskan",
            bg="#F8FBFD",
            aksen="#426176",
        )
        self.sub_kotak(
            right,
            "Sisa Stok Gudang (Tanggal Terpilih)",
            "  ·  ".join(f"{n}: {v}" for n, v in stok.items() if v is not None),
            bg="#F8FBFD",
            aksen="#096788",
            pad_bawah=12,
        )

        # ================= BARIS 2: PROYEK MENDATANG & KESIAPAN RENDAH =================
        upcoming = self.panel(2, 0, "Acara dalam 30 Hari ke Depan", "Jadwal terdekat yang perlu dipantau")
        low = self.panel(2, 1, "Perlu Perhatian (Kesiapan < 50%)", "Proyek aktif dengan progres checklist rendah")

        daftar_upcoming = [
            (tanggal(p.tanggal_acara), f"{p.nama_pelanggan} ({p.tim})", "#E6F3FA", "#096788")
            for p in aktif if p.tanggal_acara <= today + timedelta(days=30)
        ]
        self.daftar_item_kotak(upcoming, daftar_upcoming, "Belum ada acara dalam 30 hari ke depan.")

        daftar_low = [
            (f"{p.get_todo_list().hitung_progres():.0f}%", f"{p.nama_pelanggan} ({tanggal(p.tanggal_acara)})", "#FEE2E2", "#991B1B")
            for p in aktif if p.get_todo_list().hitung_progres() < 50
        ]
        self.daftar_item_kotak(low, daftar_low, "Semua proyek aktif sudah memiliki kesiapan ≥ 50%.")

        # ================= BARIS 3: POTENSI BENTROK TIM =================
        conflicts = self.panel(3, 0, "Pengecekan Bentrok Jadwal Tim", "Mendeteksi penggunaan tim yang sama pada tanggal yang sama", span=2)
        counts = Counter(
            (p.tanggal_acara, p.tim) for p in self.vendor.pesanan.values()
            if p.get_status() != DITOLAK and p.tanggal_acara >= today
        )
        bentrok_list = [
            (tanggal(d), f"{TIM.get(tim, tim)} — {n} proyek bertumpuk", "#FEE2E2", "#991B1B")
            for (d, tim), n in sorted(counts.items()) if n > 1
        ]
        self.daftar_item_kotak(conflicts, bentrok_list, "Aman — tidak ada jadwal tim yang bertumpuk.")

    def panel(self, row, col, title, subtitle="", span=1):
        card = ctk.CTkFrame(
            self, fg_color="#FFFFFF", corner_radius=12,
            border_width=1, border_color="#CADDE8"
        )
        card.grid(row=row, column=col, columnspan=span, sticky="nsew", padx=5, pady=5)

        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=14, pady=(12, 8))
        ctk.CTkLabel(
            header, text=title, font=ctk.CTkFont(size=17, weight="bold"), text_color="#102E42"
        ).pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(
                header, text=subtitle, font=ctk.CTkFont(size=12), text_color="#64748B"
            ).pack(anchor="w")

        ctk.CTkFrame(card, height=1, fg_color="#E2EEF4").pack(fill="x", padx=14, pady=(0, 10))
        return card

    def sub_kotak(self, parent, judul, isi, bg="#F8FBFD", aksen="#096788", pad_bawah=6):
        box = ctk.CTkFrame(
            parent, fg_color=bg, corner_radius=8,
            border_width=1, border_color="#DCE9F0"
        )
        box.pack(fill="x", padx=14, pady=(0, pad_bawah))
        ctk.CTkLabel(
            box, text=judul.upper(), text_color=aksen,
            font=ctk.CTkFont(size=11, weight="bold"), anchor="w"
        ).pack(fill="x", padx=10, pady=(6, 1))
        ctk.CTkLabel(
            box, text=isi, text_color="#102E42",
            font=ctk.CTkFont(size=13), justify="left", anchor="w", wraplength=340
        ).pack(fill="x", padx=10, pady=(0, 7))

    def daftar_item_kotak(self, parent, items, teks_kosong):
        if not items:
            box = ctk.CTkFrame(parent, fg_color="#F8FBFD", corner_radius=8)
            box.pack(fill="x", padx=14, pady=(0, 12))
            ctk.CTkLabel(
                box, text=teks_kosong, text_color="#426176", font=ctk.CTkFont(size=13)
            ).pack(anchor="w", padx=12, pady=10)
            return

        for idx, (badge_teks, ket_teks, bg_b, fg_b) in enumerate(items):
            row_box = ctk.CTkFrame(
                parent, fg_color="#F8FBFD", corner_radius=8,
                border_width=1, border_color="#E2EEF4"
            )
            row_box.pack(fill="x", padx=14, pady=(0, 12 if idx == len(items) - 1 else 6))

            ctk.CTkLabel(
                row_box, text=badge_teks, fg_color=bg_b, text_color=fg_b,
                corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=(10, 8), pady=7)

            ctk.CTkLabel(
                row_box, text=ket_teks, text_color="#102E42",
                font=ctk.CTkFont(size=13, weight="bold"), anchor="w"
            ).pack(side="left", fill="x", expand=True, padx=(0, 10), pady=7)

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