"""Modul penyimpanan permanen (File I/O JSON) dan data dummy awal."""

import json
from pathlib import Path
from exceptions import DataTidakValidError
from models import (
    Aksesoris,
    Kategori,
    PerangkatUtama,
    Produk,
    Supplier,
    Transaksi,
)

DEFAULT_FILE = Path(__file__).resolve().parent / "data" / "inventaris.json"


def buat_data_dummy() -> dict:
    """Membuat data contoh awal jika file JSON belum tersedia."""
    kategori = [
        Kategori("KAT01", "Laptop & PC"),
        Kategori("KAT02", "Aksesoris"),
    ]
    supplier = [
        Supplier("SUP01", "PT Sumber Tech", "081234567890"),
        Supplier("SUP02", "CV Digital Jaya", "082198765432"),
    ]
    produk = [
        PerangkatUtama(
            "ELK001", "Laptop Asus Vivobook", "Laptop & PC",
            "PT Sumber Tech", 10, 8500000, 24, 65,
        ),
        PerangkatUtama(
            "ELK002", "Monitor LG 24 Inch", "Laptop & PC",
            "CV Digital Jaya", 8, 2100000, 12, 30,
        ),
        Aksesoris(
            "AKS001", "Mouse Logitech M331", "Aksesoris",
            "PT Sumber Tech", 25, 250000, "USB Wireless / Universal", "Hitam",
        ),
        Aksesoris(
            "AKS002", "Keyboard Mechanical K2", "Aksesoris",
            "CV Digital Jaya", 15, 650000, "Bluetooth / USB-C", "Abu-abu",
        ),
    ]
    transaksi = [
        Transaksi("TRX001", "ELK001", "MASUK", 10, keterangan="Stok awal gudang"),
    ]
    return {
        "kategori": kategori,
        "supplier": supplier,
        "produk": produk,
        "transaksi": transaksi,
    }


def simpan_data(
    kategori: list[Kategori],
    supplier: list[Supplier],
    produk: list[Produk],
    transaksi: list[Transaksi],
    file_path: Path = DEFAULT_FILE,
) -> None:
    """Menyimpan seluruh koleksi objek ke file JSON."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "kategori": [k.to_dict() for k in kategori],
        "supplier": [s.to_dict() for s in supplier],
        "produk": [p.to_dict() for p in produk],
        "transaksi": [t.to_dict() for t in transaksi],
    }
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def _bangun_produk(item: dict) -> Produk:
    """Merekonstruksi dictionary JSON menjadi objek child class yang tepat."""
    tipe = item.get("tipe")
    if tipe == "PerangkatUtama":
        return PerangkatUtama(
            item["kode_produk"], item["nama"], item["kategori"],
            item["supplier"], int(item["stok"]), float(item["harga"]),
            int(item["garansi_bulan"]), int(item["daya_watt"]),
        )
    if tipe == "Aksesoris":
        return Aksesoris(
            item["kode_produk"], item["nama"], item["kategori"],
            item["supplier"], int(item["stok"]), float(item["harga"]),
            item["kompatibilitas"], item["warna"],
        )
    return Produk(
        item["kode_produk"], item["nama"], item["kategori"],
        item["supplier"], int(item["stok"]), float(item["harga"]),
    )


def muat_data(file_path: Path = DEFAULT_FILE) -> dict:
    """Memuat data dari JSON, atau membuat data dummy jika file belum ada."""
    path = Path(file_path)
    if not path.exists() or path.stat().st_size == 0:
        dummy = buat_data_dummy()
        simpan_data(
            dummy["kategori"], dummy["supplier"],
            dummy["produk"], dummy["transaksi"], path,
        )
        return dummy

    try:
        with path.open("r", encoding="utf-8") as f:
            raw = json.load(f)
    except json.JSONDecodeError as e:
        raise DataTidakValidError(f"Format file JSON rusak: {e}") from e

    return {
        "kategori": [Kategori(k["id_kategori"], k["nama_kategori"]) for k in raw.get("kategori", [])],
        "supplier": [Supplier(s["id_supplier"], s["nama_supplier"], s["kontak"]) for s in raw.get("supplier", [])],
        "produk": [_bangun_produk(p) for p in raw.get("produk", [])],
        "transaksi": [
            Transaksi(
                t["id_transaksi"], t["kode_produk"], t["jenis"],
                int(t["jumlah"]), t.get("tanggal"), t.get("keterangan", ""),
            )
            for t in raw.get("transaksi", [])
        ],
    }