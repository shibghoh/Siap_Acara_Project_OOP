from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from datetime import date


MENUNGGU = "Menunggu"
DIKONFIRMASI = "Dikonfirmasi"
DITOLAK = "Ditolak"


@dataclass(frozen=True)
class Tugas:
    id: int
    judul: str
    tenggat: date
    keterangan: str
    selesai: bool = False
    divisi: tuple[str, ...] = ()
    id_kru: int = 0
    jam: str = ''
    penting: bool = False

    def tingkat_prioritas(self, referensi=None):
        if self.selesai:
            return ("hijau", "SELESAI", 2)
        hari_ini = date.today() if referensi is None else referensi
        sisa_hari = (self.tenggat - hari_ini).days
        if self.penting or sisa_hari <= 3:
            alasan = "Terlewat" if sisa_hari < 0 else (f"H-{sisa_hari}" if sisa_hari <= 3 else "Penting")
            return ("merah", f"PRIORITAS ({alasan})", 0)
        return ("kuning", f"TERJADWAL (H-{sisa_hari})", 1)


@dataclass(frozen=True)
class KruProyek:
    id: int
    nama: str
    divisi: str
    honor: int
    dibayar: bool = False


class ToDoList:
    def __init__(self):
        self.__daftar_tugas = {}

    def tambah_tugas(self, tugas):
        if not isinstance(tugas, Tugas):
            raise TypeError("Data harus berupa objek Tugas.")
        if tugas.id in self.__daftar_tugas:
            raise ValueError("ID tugas sudah ada di checklist.")
        self.__daftar_tugas[tugas.id] = tugas

    def tugaskan(self, tugas_id, id_kru, jam, instruksi):
        tugas = self.__daftar_tugas.get(tugas_id)
        if tugas is None or tugas.selesai:
            raise ValueError("Pilih tugas yang masih terbuka.")
        self.__daftar_tugas[tugas_id] = replace(tugas, id_kru=id_kru, jam=jam, keterangan=instruksi)

    def tandai_selesai(self, tugas_id):
        tugas = self.__daftar_tugas.get(tugas_id)
        if tugas is None:
            raise ValueError("Tugas tidak ditemukan.")
        self.__daftar_tugas[tugas_id] = replace(tugas, selesai=True)

    def toggle_tugas(self, tugas_id):
        tugas = self.__daftar_tugas[tugas_id]
        self.__daftar_tugas[tugas_id] = replace(tugas, selesai=not tugas.selesai)

    def hapus_tugas(self, tugas_id):
        del self.__daftar_tugas[tugas_id]

    def hitung_progres(self):
        if not self.__daftar_tugas:
            return 0
        jumlah_selesai = sum(tugas.selesai for tugas in self.__daftar_tugas.values())
        return jumlah_selesai / len(self.__daftar_tugas) * 100

    def get_daftar_tugas(self):
        hari_ini = date.today()
        return sorted(
            self.__daftar_tugas.values(),
            key=lambda tugas: (
                tugas.tingkat_prioritas(hari_ini)[2],
                tugas.tenggat,
                not tugas.penting,
                tugas.id,
            ),
        )

    def id_baru(self):
        return max(self.__daftar_tugas, default=0) + 1


@dataclass(frozen=True)
class Paket:
    id: int
    nama: str
    harga: int
    kapasitas: int
    fasilitas: str
    aktif: bool = True


class Pesanan:
    def __init__(self, id_pesanan, nama_pelanggan, tanggal_acara, lokasi, peserta,
                 id_paket, nama_paket, harga_paket, status=MENUNGGU, *,
                 tim="TIM-A", anggaran=0, dibayar=0, tenggat_lunas=None,
                 item_gudang=(), pembelian=()):
        if status not in (MENUNGGU, DIKONFIRMASI, DITOLAK):
            raise ValueError("Status pesanan tidak dikenal.")
        self.id_pesanan = id_pesanan
        self.nama_pelanggan = nama_pelanggan
        self.tanggal_acara = tanggal_acara
        self.lokasi = lokasi
        self.peserta = peserta
        self.id_paket = id_paket
        self.nama_paket = nama_paket
        self.harga_paket = harga_paket
        self.tim = tim
        self.anggaran = anggaran
        self.dibayar = dibayar
        self.tenggat_lunas = tenggat_lunas
        self.item_gudang = list(item_gudang)
        self.pembelian = list(pembelian)
        self.__status = status
        self.__todo_list = ToDoList()
        self.kru = {}

    @property
    def total_tagihan(self):
        return self.harga_paket + sum(item.hitung_biaya() for item in self.item_gudang + self.pembelian)

    @property
    def sisa_tagihan(self):
        return self.total_tagihan - self.dibayar

    @property
    def status_bayar(self):
        if self.sisa_tagihan == 0:
            return "LUNAS"
        return "DP / CICILAN" if self.dibayar else "BELUM BAYAR"

    def get_todo_list(self):
        return self.__todo_list

    def get_status(self):
        return self.__status

    def konfirmasi(self):
        self.__ubah_status(DIKONFIRMASI)

    def tolak(self):
        self.__ubah_status(DITOLAK)

    def __ubah_status(self, status):
        if self.__status != MENUNGGU:
            raise ValueError("Keputusan hanya bisa dibuat untuk pesanan berstatus Menunggu.")
        self.__status = status


@dataclass
class ItemTambahan(ABC):
    id: int
    nama: str
    prioritas: int

    @abstractmethod
    def hitung_biaya(self):
        pass


@dataclass
class PerlengkapanTambahan(ItemTambahan):
    harga_satuan: int
    jumlah_unit: int

    def hitung_biaya(self):
        return self.harga_satuan * self.jumlah_unit


@dataclass
class LayananTambahan(ItemTambahan):
    tarif_tetap: int

    def hitung_biaya(self):
        return self.tarif_tetap