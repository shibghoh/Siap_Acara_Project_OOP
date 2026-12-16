import json
from dataclasses import asdict, fields
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
import pandas as pd

from models.models import KruProyek, Paket, PerlengkapanTambahan, Pesanan, Tugas

class PenyimpananCSV:
    KOLOM_PAKET = [field.name for field in fields(Paket)]
    KOLOM_PESANAN = [
        "id_pesanan", "nama_pelanggan", "tanggal_acara", "lokasi", "peserta",
        "id_paket", "nama_paket", "harga_paket", "status",
    ]
    KOLOM_PROYEK = KOLOM_PESANAN + [
        "tim", "anggaran", "dibayar", "tenggat_lunas", "item_gudang", "pembelian",
    ]
    KOLOM_TUGAS = ["id_pesanan"] + [field.name for field in fields(Tugas)]
    KOLOM_KRU = ["id_pesanan"] + [f.name for f in fields(KruProyek)]
    KOLOM_KRU_TIM = ["tim", "nama", "divisi", "honor"]

    def __init__(self, folder=None):
        root_proyek = Path(__file__).resolve().parent.parent
        self.folder = Path(folder) if folder is not None else root_proyek / "data_vendor"

    def _baca(self, nama_file, kolom, *versi_lama):
        path = self.folder / nama_file
        if not path.exists():
            return pd.DataFrame(columns=kolom)

        df = pd.read_csv(path, encoding="utf-8-sig")
        if list(df.columns) not in (kolom, *versi_lama):
            raise ValueError(f"Kolom pada {nama_file} tidak sesuai dengan versi ini.")
        return df

    def _tulis(self, nama_file, kolom, baris):
        self.folder.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(baris, columns=kolom)
        with NamedTemporaryFile(dir=self.folder, delete=False) as tmp:
            path = Path(tmp.name)
        try:
            df.to_csv(path, index=False, encoding="utf-8-sig")
            path.replace(self.folder / nama_file)
        finally:
            path.unlink(missing_ok=True)

    def muat_kru_tim(self):
        df = self._baca("kru_tim.csv", self.KOLOM_KRU_TIM)
        kru_tim = {}
        for _, row in df.iterrows():
            kode_tim = str(row["tim"]).strip()
            kru_tim.setdefault(kode_tim, []).append(
                (str(row["nama"]).strip(), str(row["divisi"]).strip(), int(row["honor"]))
            )
        return {kode: tuple(anggota) for kode, anggota in kru_tim.items()}

    def muat_paket(self):
        df = self._baca("paket.csv", self.KOLOM_PAKET)
        paket = {}
        for _, row in df.iterrows():
            item = Paket(
                int(row["id"]),
                str(row["nama"]),
                int(row["harga"]),
                int(row["kapasitas"]),
                "" if pd.isna(row["fasilitas"]) else str(row["fasilitas"]),
                baca_bool(row["aktif"]),
            )
            if item.id in paket:
                raise ValueError("ID paket duplikat dalam paket.csv.")
            paket[item.id] = item
        return paket

    def muat_pesanan(self):
        df_pesanan = self._baca("pesanan.csv", self.KOLOM_PROYEK, self.KOLOM_PESANAN)
        pesanan = {}

        for _, row in df_pesanan.iterrows():
            tenggat_raw = row.get("tenggat_lunas")
            tenggat_lunas = (
                date.fromisoformat(str(tenggat_raw).strip())
                if pd.notna(tenggat_raw) and str(tenggat_raw).strip()
                else None
            )

            tim_raw = row.get("tim")
            tim = str(tim_raw).strip() if pd.notna(tim_raw) and str(tim_raw).strip() else "TIM-A"

            anggaran_raw = row.get("anggaran")
            anggaran = int(anggaran_raw) if pd.notna(anggaran_raw) and str(anggaran_raw).strip() != "" else 0

            dibayar_raw = row.get("dibayar")
            dibayar = int(dibayar_raw) if pd.notna(dibayar_raw) and str(dibayar_raw).strip() != "" else 0

            gudang_raw = row.get("item_gudang")
            item_gudang = (
                [PerlengkapanTambahan(**item) for item in json.loads(str(gudang_raw))]
                if pd.notna(gudang_raw) and str(gudang_raw).strip()
                else []
            )

            beli_raw = row.get("pembelian")
            pembelian = (
                [PerlengkapanTambahan(**item) for item in json.loads(str(beli_raw))]
                if pd.notna(beli_raw) and str(beli_raw).strip()
                else []
            )

            item = Pesanan(
                int(row["id_pesanan"]),
                str(row["nama_pelanggan"]),
                date.fromisoformat(str(row["tanggal_acara"]).strip()),
                str(row["lokasi"]),
                int(row["peserta"]),
                int(row["id_paket"]),
                str(row["nama_paket"]),
                int(row["harga_paket"]),
                str(row["status"]),
                tim=tim,
                anggaran=anggaran,
                dibayar=dibayar,
                tenggat_lunas=tenggat_lunas,
                item_gudang=item_gudang,
                pembelian=pembelian,
            )
            if item.id_pesanan in pesanan:
                raise ValueError("ID pesanan duplikat dalam pesanan.csv.")
            pesanan[item.id_pesanan] = item

        for _, row in self._baca("kru.csv", self.KOLOM_KRU).iterrows():
            proyek = pesanan[int(row["id_pesanan"])]
            kru = KruProyek(int(row["id"]), str(row["nama"]), str(row["divisi"]),
                            int(row["honor"]), baca_bool(row["dibayar"]))
            proyek.kru[kru.id] = kru

        df_tugas = self._baca(
            "tugas.csv",
            self.KOLOM_TUGAS,
            self.KOLOM_TUGAS[:-1],
            self.KOLOM_TUGAS[:-3],
            self.KOLOM_TUGAS[:-4],
        )
        for _, row in df_tugas.iterrows():
            id_pesanan = int(row["id_pesanan"])
            if id_pesanan not in pesanan:
                raise ValueError(f"Tugas merujuk ke pesanan #{id_pesanan} yang tidak ada.")

            ket_raw = row.get("keterangan")
            keterangan = "" if pd.isna(ket_raw) else str(ket_raw)

            divisi_raw = row.get("divisi")
            divisi = (
                tuple(json.loads(str(divisi_raw)))
                if pd.notna(divisi_raw) and str(divisi_raw).strip()
                else ()
            )

            penting_raw = row.get("penting")
            penting = baca_bool(penting_raw) if pd.notna(penting_raw) and str(penting_raw).strip() != "" else False

            tugas = Tugas(
                int(row["id"]),
                str(row["judul"]),
                date.fromisoformat(str(row["tenggat"]).strip()),
                keterangan,
                baca_bool(row["selesai"]),
                divisi,
                int(row["id_kru"]) if pd.notna(row.get("id_kru")) else 0,
                str(row["jam"]) if pd.notna(row.get("jam")) else "",
                penting,
            )
            pesanan[id_pesanan].get_todo_list().tambah_tugas(tugas)

        return pesanan

    def simpan_paket(self, daftar_paket):
        baris = [asdict(paket) for paket in daftar_paket]
        self._tulis("paket.csv", self.KOLOM_PAKET, baris)

    def simpan_pesanan(self, daftar_pesanan):
        baris = []
        for pesanan in daftar_pesanan:
            row = {kolom: getattr(pesanan, kolom) for kolom in self.KOLOM_PESANAN[:-1]}
            row["tanggal_acara"] = pesanan.tanggal_acara.isoformat()
            row["status"] = pesanan.get_status()
            row["tim"] = pesanan.tim
            row["anggaran"] = pesanan.anggaran
            row["dibayar"] = pesanan.dibayar
            row["tenggat_lunas"] = pesanan.tenggat_lunas.isoformat() if pesanan.tenggat_lunas else ""
            row["item_gudang"] = json.dumps([asdict(item) for item in pesanan.item_gudang])
            row["pembelian"] = json.dumps([asdict(item) for item in pesanan.pembelian])
            baris.append(row)
        self._tulis("pesanan.csv", self.KOLOM_PROYEK, baris)

    def simpan_kru(self, pesanan):
        self._tulis("kru.csv", self.KOLOM_KRU, [
            {"id_pesanan": p.id_pesanan, **asdict(k)} for p in pesanan for k in p.kru.values()
        ])

    def simpan_tugas(self, daftar_pesanan):
        baris = [
            {
                "id_pesanan": pesanan.id_pesanan,
                **asdict(tugas),
                "tenggat": tugas.tenggat.isoformat(),
                "divisi": json.dumps(tugas.divisi),
            }
            for pesanan in daftar_pesanan
            for tugas in pesanan.get_todo_list().get_daftar_tugas()
        ]
        self._tulis("tugas.csv", self.KOLOM_TUGAS, baris)


def baca_bool(nilai):
    if isinstance(nilai, bool):
        return nilai
    if str(nilai) not in ("True", "False"):
        raise ValueError(f"Nilai status CSV tidak valid: {nilai}.")
    return str(nilai) == "True"