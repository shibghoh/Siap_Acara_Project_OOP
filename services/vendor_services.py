from dataclasses import replace
from datetime import date, datetime

from models.models import DIKONFIRMASI, MENUNGGU, KruProyek, ItemTambahan, Paket, PerlengkapanTambahan, Pesanan, Tugas
from repositories.penyimpanan_csv import PenyimpananCSV


def teks_wajib(nilai, label):
    if not isinstance(nilai, str) or not nilai.strip():
        raise ValueError(f"{label} wajib diisi.")
    return nilai.strip()


def sebagai_tanggal(nilai):
    if isinstance(nilai, datetime):
        return nilai.date()
    if isinstance(nilai, date):
        return nilai
    try:
        tanggal = date.fromisoformat(nilai)
        if tanggal.isoformat() == nilai:
            return tanggal
    except (ValueError, TypeError):
        pass
    raise ValueError("Gunakan tanggal dengan format YYYY-MM-DD.")


GUDANG = {
    "Kursi": (15_000, 600), "Dekorasi": (750_000, 3), "Sound": (500_000, 2),
    "Lighting": (350_000, 3), "Panggung": (1_000_000, 2), "Tenda": (500_000, 5),
    "Jasa MC": (600_000, None), "Jasa Dokumentasi": (1_500_000, None),
    "Jasa Konsumsi": (35_000, None),
}

TIM = {"TIM-A": "Tim Alpha", "TIM-B": "Tim Beta"}

DIVISI = (
    "Logistik & Gudang", "Dekorasi & Panggung", "Audio & Lighting",
    "Acara & MC", "Dokumentasi & Multimedia", "Konsumsi & LO",
)


class VendorEO:
    def __init__(self, penyimpanan=None):
        self.penyimpanan = PenyimpananCSV() if penyimpanan is None else penyimpanan
        self.muat_ulang()

    def muat_ulang(self):
        self.kru_tim = self.penyimpanan.muat_kru_tim()
        self.paket = self.penyimpanan.muat_paket()
        self.pesanan = self.penyimpanan.muat_pesanan()
        ada_perubahan = False
        for pesanan in self.pesanan.values():
            if pesanan.get_status() == DIKONFIRMASI and not pesanan.kru:
                self._isi_kru_default(pesanan)
                ada_perubahan = True
        if ada_perubahan:
            self._simpan(self.penyimpanan.simpan_kru, self.pesanan)

    def _isi_kru_default(self, pesanan):
        anggota_tim = self.kru_tim.get(pesanan.tim, ())
        for nomor, (nama, divisi, honor) in enumerate(anggota_tim, 1):
            pesanan.kru[nomor] = KruProyek(nomor, nama, divisi, honor, False)

    def simpan_paket(self, nama, harga, kapasitas, fasilitas, id_paket=None):
        nama = teks_wajib(nama, "Nama paket")
        fasilitas = teks_wajib(fasilitas, "Fasilitas")
        if id_paket is None:
            id_paket = max(self.paket, default=0) + 1
            aktif = True
        else:
            aktif = self.ambil_paket(id_paket).aktif
        if harga < 0 or kapasitas < 1:
            raise ValueError("Harga minimal Rp0 dan kapasitas minimal 1 orang.")
        paket = Paket(id_paket, nama, harga, kapasitas, fasilitas, aktif)
        self.paket[id_paket] = paket
        self._simpan(self.penyimpanan.simpan_paket, self.paket)
        return paket

    def ambil_paket(self, id_paket):
        paket = self.paket.get(id_paket)
        if paket is None:
            raise ValueError("Paket tidak ditemukan.")
        return paket

    def nonaktifkan_paket(self, id_paket):
        self.atur_status_paket(id_paket, False)

    def atur_status_paket(self, id_paket, aktif):
        paket = self.ambil_paket(id_paket)
        self.paket[id_paket] = replace(paket, aktif=aktif)
        self._simpan(self.penyimpanan.simpan_paket, self.paket)

    def catat_permintaan(self, nama, tanggal, lokasi, peserta, id_paket):
        pesanan = self._pesanan_baru(nama, tanggal, lokasi, peserta, id_paket)
        return self._simpan_pesanan_baru(pesanan)

    def _pesanan_baru(self, nama, tanggal, lokasi, peserta, id_paket, **rincian):
        nama = teks_wajib(nama, "Nama klien")
        lokasi = teks_wajib(lokasi, "Lokasi")
        tanggal = sebagai_tanggal(tanggal)
        paket = self.ambil_paket(id_paket)
        if not paket.aktif:
            raise ValueError("Paket ini nonaktif.")
        if not 1 <= peserta <= paket.kapasitas:
            raise ValueError(f"Jumlah peserta harus antara 1 dan {paket.kapasitas}.")
        id_pesanan = max(self.pesanan, default=0) + 1
        return Pesanan(id_pesanan, nama, tanggal, lokasi, peserta,
                       paket.id, paket.nama, paket.harga, **rincian)

    def _simpan_pesanan_baru(self, pesanan):
        self.pesanan[pesanan.id_pesanan] = pesanan
        self._simpan(self.penyimpanan.simpan_pesanan, self.pesanan)
        if pesanan.kru:
            self._simpan(self.penyimpanan.simpan_kru, self.pesanan)
        return pesanan

    def ambil_pesanan(self, id_pesanan):
        pesanan = self.pesanan.get(id_pesanan)
        if pesanan is None:
            raise ValueError("Pesanan tidak ditemukan.")
        return pesanan

    def jadwal(self):
        return sorted(
            (pesanan for pesanan in self.pesanan.values() if pesanan.get_status() == DIKONFIRMASI),
            key=lambda pesanan: (pesanan.tanggal_acara, pesanan.id_pesanan),
        )

    def konfirmasi_pesanan(self, id_pesanan):
        pesanan = self.ambil_pesanan(id_pesanan)
        if pesanan.get_status() != MENUNGGU:
            raise ValueError("Hanya pesanan Menunggu yang bisa dikonfirmasi.")
        self._validasi_jadwal(pesanan)
        pesanan.konfirmasi()
        if not pesanan.kru:
            self._isi_kru_default(pesanan)
            self._simpan(self.penyimpanan.simpan_kru, self.pesanan)
        self._simpan(self.penyimpanan.simpan_pesanan, self.pesanan)

    def _validasi_jadwal(self, pesanan):
        for terjadwal in self.jadwal():
            if terjadwal.tanggal_acara == pesanan.tanggal_acara and terjadwal.tim == pesanan.tim:
                raise ValueError(f"Jadwal {pesanan.tim} bentrok dengan pesanan #{terjadwal.id_pesanan}.")
        stok = self.sisa_stok(pesanan.tanggal_acara)
        for item in pesanan.item_gudang:
            tersedia = stok[item.nama]
            if tersedia is not None and item.jumlah_unit > tersedia:
                raise ValueError(f"Stok {item.nama} tersisa {tersedia} unit pada tanggal tersebut.")

    def sisa_stok(self, tanggal):
        tanggal = sebagai_tanggal(tanggal)
        stok = {nama: kapasitas for nama, (_, kapasitas) in GUDANG.items()}
        for pesanan in self.jadwal():
            if pesanan.tanggal_acara == tanggal:
                for item in pesanan.item_gudang:
                    if stok[item.nama] is not None:
                        stok[item.nama] -= item.jumlah_unit
        return stok

    def terima_proyek(self, nama, tanggal, lokasi, peserta, id_paket, tim, anggaran,
                      dibayar, tenggat, tambahan):
        if tim not in TIM:
            raise ValueError("Pilih tim pelaksana.")
        item = [
            PerlengkapanTambahan(i, nama_item, 0, GUDANG[nama_item][0], jumlah)
            for i, (nama_item, jumlah) in enumerate(tambahan.items(), 1)
        ]
        if any(baris.jumlah_unit < 1 for baris in item):
            raise ValueError("Jumlah item minimal 1.")
        pesanan = self._pesanan_baru(
            nama, tanggal, lokasi, peserta, id_paket, tim=tim, anggaran=anggaran,
            dibayar=dibayar, tenggat_lunas=sebagai_tanggal(tenggat), item_gudang=item,
        )
        if anggaran < 0 or (anggaran and pesanan.total_tagihan > anggaran):
            raise ValueError("Total penawaran melebihi anggaran klien.")
        self._validasi_pembayaran(pesanan, dibayar)
        self._validasi_jadwal(pesanan)
        pesanan.konfirmasi()
        self._isi_kru_default(pesanan)
        return self._simpan_pesanan_baru(pesanan)

    def proyek_aktif(self, identitas):
        pesanan = self.ambil_pesanan(identitas)
        if pesanan.get_status() != DIKONFIRMASI:
            raise ValueError("Pilih proyek yang sudah dikonfirmasi.")
        return pesanan

    @staticmethod
    def _validasi_pembayaran(pesanan, dibayar):
        if not 0 <= dibayar <= pesanan.total_tagihan:
            raise ValueError("Pembayaran harus antara Rp0 dan total tagihan.")

    def simpan_pembayaran(self, identitas, dibayar, tenggat):
        pesanan = self.proyek_aktif(identitas)
        self._validasi_pembayaran(pesanan, dibayar)
        pesanan.tenggat_lunas = sebagai_tanggal(tenggat)
        pesanan.dibayar = dibayar
        self._simpan(self.penyimpanan.simpan_pesanan, self.pesanan)

    def tambah_pembelian(self, identitas, nama, jumlah, harga):
        pesanan = self.proyek_aktif(identitas)
        nama = teks_wajib(nama, "Nama kebutuhan")
        if jumlah < 1 or harga < 0:
            raise ValueError("Jumlah minimal 1 dan harga minimal Rp0.")
        nomor = max((item.id for item in pesanan.pembelian), default=0) + 1
        pesanan.pembelian.append(PerlengkapanTambahan(nomor, nama, 0, harga, jumlah))
        self._simpan(self.penyimpanan.simpan_pesanan, self.pesanan)

    def hapus_pembelian(self, identitas, item_id):
        pesanan = self.proyek_aktif(identitas)
        item = next(baris for baris in pesanan.pembelian if baris.id == item_id)
        if item.hitung_biaya() > pesanan.sisa_tagihan:
            raise ValueError("Sesuaikan pembayaran sebelum menghapus item ini.")
        pesanan.pembelian.remove(item)
        self._simpan(self.penyimpanan.simpan_pesanan, self.pesanan)

    def tolak_pesanan(self, id_pesanan):
        self.ambil_pesanan(id_pesanan).tolak()
        self._simpan(self.penyimpanan.simpan_pesanan, self.pesanan)

    def checklist(self, id_pesanan):
        pesanan = self.ambil_pesanan(id_pesanan)
        if pesanan.get_status() != DIKONFIRMASI:
            raise ValueError("Checklist tersedia setelah pesanan dikonfirmasi.")
        return pesanan.get_todo_list()

    def tambah_tugas(self, id_pesanan, judul, tenggat, keterangan, divisi=(), penting=False):
        judul = teks_wajib(judul, "Judul tugas")
        tenggat = sebagai_tanggal(tenggat)
        daftar = self.checklist(id_pesanan)
        if any(nama not in DIVISI for nama in divisi):
            raise ValueError("Divisi tidak dikenal.")
        daftar.tambah_tugas(
            Tugas(
                daftar.id_baru(),
                judul,
                tenggat,
                keterangan,
                divisi=tuple(divisi),
                penting=bool(penting),
            )
        )
        self._simpan(self.penyimpanan.simpan_tugas, self.pesanan)

    def tandai_selesai(self, id_pesanan, tugas_id):
        self.checklist(id_pesanan).tandai_selesai(tugas_id)
        self._simpan(self.penyimpanan.simpan_tugas, self.pesanan)

    def ubah_tugas(self, id_pesanan, tugas_id, hapus=False):
        daftar = self.checklist(id_pesanan)
        if tugas_id not in {tugas.id for tugas in daftar.get_daftar_tugas()}:
            raise ValueError("Tugas tidak ditemukan.")
        if hapus:
            daftar.hapus_tugas(tugas_id)
        else:
            daftar.toggle_tugas(tugas_id)
        self._simpan(self.penyimpanan.simpan_tugas, self.pesanan)

    def tambah_kru(self, pid, nama, divisi, honor):
        proyek = self.proyek_aktif(pid)
        nama = teks_wajib(nama, "Nama kru")
        if divisi not in DIVISI or honor <= 0:
            raise ValueError("Pilih divisi dan isi honor proyek lebih dari nol.")
        if any(k.nama.casefold() == nama.casefold() for k in proyek.kru.values()):
            raise ValueError("Nama kru sudah terdaftar pada proyek ini.")
        nomor = max(proyek.kru, default=0) + 1
        proyek.kru[nomor] = KruProyek(nomor, nama, divisi, honor)
        self._simpan(self.penyimpanan.simpan_kru, self.pesanan)
        return nomor

    def bayar_honor(self, pid, kid):
        proyek = self.proyek_aktif(pid)
        kru = proyek.kru.get(kid)
        if kru is None:
            raise ValueError("Pilih anggota proyek.")
        proyek.kru[kid] = replace(kru, dibayar=True)
        self._simpan(self.penyimpanan.simpan_kru, self.pesanan)

    def tugaskan_kru(self, pid, tid, kid, jam, instruksi):
        proyek = self.proyek_aktif(pid)
        kru = proyek.kru.get(kid)
        daftar = proyek.get_todo_list()
        tugas = next((t for t in daftar.get_daftar_tugas() if t.id == tid), None)
        if kru is None or tugas is None:
            raise ValueError("Pilih kru dan tugas pada proyek yang sama.")
        if tugas.divisi and kru.divisi not in tugas.divisi:
            raise ValueError("Divisi anggota harus sesuai dengan divisi tugas.")
        try:
            jam = datetime.strptime(jam.strip(), "%H:%M").strftime("%H:%M")
        except ValueError:
            raise ValueError("Gunakan jam kerja dengan format HH:MM.") from None
        daftar.tugaskan(tid, kid, jam, teks_wajib(instruksi, "Instruksi lapangan"))
        self._simpan(self.penyimpanan.simpan_tugas, self.pesanan)

    def _simpan(self, metode_simpan, data):
        try:
            metode_simpan(data.values())
        except OSError:
            self.muat_ulang()
            raise

    def hitung_estimasi(self, id_paket, tambahan=()):
        paket = self.ambil_paket(id_paket)
        if not paket.aktif:
            raise ValueError("Paket ini nonaktif.")
        total = paket.harga
        for item in tambahan:
            if not isinstance(item, ItemTambahan):
                raise TypeError("Tambahan harus berupa objek ItemTambahan.")
            biaya = item.hitung_biaya()
            if biaya < 0:
                raise ValueError("Biaya tambahan tidak boleh negatif.")
            total += biaya
        return total

    def tambah_tugas(self, id_pesanan, judul, tenggat, keterangan="", divisi=(), jam="", penting=False):
        pesanan = self.ambil_pesanan(id_pesanan)
        if not judul or not judul.strip():
            raise ValueError("Judul tugas tidak boleh kosong.")

        # Otomatis cari id_kru yang divisinya cocok dengan divisi tugas
        id_kru_otomatis = 0
        if divisi and hasattr(pesanan, "kru"):
            for kru in pesanan.kru.values():
                if kru.divisi in divisi:
                    id_kru_otomatis = kru.id
                    break

        todo = pesanan.get_todo_list()
        id_baru = max((t.id for t in todo.get_daftar_tugas()), default=0) + 1

        tugas_baru = Tugas(
            id=id_baru,
            judul=judul.strip(),
            tenggat=tenggat,
            keterangan=keterangan,
            selesai=False,
            divisi=tuple(divisi),
            id_kru=id_kru_otomatis,
            jam=jam,
            penting=penting,
        )
        todo.tambah_tugas(tugas_baru)
        self._simpan()
        return tugas_baru