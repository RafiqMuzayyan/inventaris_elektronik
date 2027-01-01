"""Modul pengelola utama (Class Manager) untuk inventaris gudang."""

from pathlib import Path
from exceptions import (
    DataDuplikatError,
    DataTidakValidError,
    ProdukTidakDitemukanError,
)
from models import (
    Aksesoris,
    Kategori,
    PerangkatUtama,
    Produk,
    Supplier,
    Transaksi,
)
from storage import DEFAULT_FILE, muat_data, simpan_data


class Gudang:
    """Class manager untuk mengelola produk, kategori, supplier, dan transaksi."""

    def __init__(self, file_path: Path = DEFAULT_FILE) -> None:
        self._file_path = Path(file_path)
        self._daftar_kategori: list[Kategori] = []
        self._daftar_supplier: list[Supplier] = []
        self._daftar_produk: list[Produk] = []
        self._riwayat_transaksi: list[Transaksi] = []
        self.muat_semua()

    def __len__(self) -> int:
        """Magic method untuk menghitung jumlah jenis produk di gudang."""
        return len(self._daftar_produk)

    def simpan_semua(self) -> None:
        """Menyimpan seluruh state gudang ke file JSON."""
        simpan_data(
            self._daftar_kategori, self._daftar_supplier,
            self._daftar_produk, self._riwayat_transaksi, self._file_path,
        )

    def muat_semua(self) -> None:
        """Memuat seluruh data dari file JSON ke memori."""
        data = muat_data(self._file_path)
        self._daftar_kategori = data["kategori"]
        self._daftar_supplier = data["supplier"]
        self._daftar_produk = data["produk"]
        self._riwayat_transaksi = data["transaksi"]

    # --- Operasi Produk (CRUD & Pencarian) ---

    def tambah_produk(self, produk: Produk) -> None:
        """Menambahkan produk baru dan langsung menyimpannya ke JSON."""
        if produk in self._daftar_produk:
            raise DataDuplikatError(f"Kode produk '{produk.kode_produk}' sudah terdaftar.")
        self._daftar_produk.append(produk)
        self.simpan_semua()

    def semua_produk(self) -> list[Produk]:
        """Mengembalikan seluruh daftar objek produk."""
        return list(self._daftar_produk)

    def dapatkan_produk(self, kode_produk: str) -> Produk:
        """Mencari satu produk berdasarkan kode persisnya."""
        kode = kode_produk.strip().upper()
        for produk in self._daftar_produk:
            if produk.kode_produk == kode:
                return produk
        raise ProdukTidakDitemukanError(f"Produk dengan kode '{kode}' tidak ditemukan.")

    def cari_produk(self, kata_kunci: str) -> list[Produk]:
        """Mencari produk berdasarkan kode, nama, atau kategori."""
        keyword = kata_kunci.strip().lower()
        return [
            p for p in self._daftar_produk
            if keyword in p.kode_produk.lower()
            or keyword in p.nama.lower()
            or keyword in p.kategori.lower()
        ]

    def ubah_produk(self, kode_produk: str, **data_baru) -> Produk:
        """Memperbarui atribut produk berdasarkan kode lalu auto-save."""
        produk = self.dapatkan_produk(kode_produk)

        if "nama" in data_baru and data_baru["nama"] is not None:
            if not str(data_baru["nama"]).strip():
                raise DataTidakValidError("Nama produk tidak boleh kosong.")
            produk.nama = str(data_baru["nama"]).strip()
        if "kategori" in data_baru and data_baru["kategori"] is not None:
            if not str(data_baru["kategori"]).strip():
                raise DataTidakValidError("Kategori produk tidak boleh kosong.")
            produk.kategori = str(data_baru["kategori"]).strip()
        if "supplier" in data_baru and data_baru["supplier"] is not None:
            if not str(data_baru["supplier"]).strip():
                raise DataTidakValidError("Supplier produk tidak boleh kosong.")
            produk.supplier = str(data_baru["supplier"]).strip()
        if "harga" in data_baru and data_baru["harga"] is not None:
            produk.harga = data_baru["harga"]

        if isinstance(produk, PerangkatUtama):
            if "garansi_bulan" in data_baru and data_baru["garansi_bulan"] is not None:
                produk.garansi_bulan = data_baru["garansi_bulan"]
            if "daya_watt" in data_baru and data_baru["daya_watt"] is not None:
                produk.daya_watt = data_baru["daya_watt"]
        elif isinstance(produk, Aksesoris):
            if "kompatibilitas" in data_baru and data_baru["kompatibilitas"] is not None:
                produk.kompatibilitas = data_baru["kompatibilitas"]
            if "warna" in data_baru and data_baru["warna"] is not None:
                produk.warna = data_baru["warna"]

        self.simpan_semua()
        return produk

    def hapus_produk(self, kode_produk: str) -> Produk:
        """Menghapus produk berdasarkan kode lalu auto-save."""
        produk = self.dapatkan_produk(kode_produk)
        self._daftar_produk.remove(produk)
        self.simpan_semua()
        return produk

    def total_nilai_aset(self) -> float:
        """Menghitung total nilai seluruh aset barang di gudang."""
        return sum(p.hitung_nilai_aset() for p in self._daftar_produk)

    # --- Operasi Transaksi Stok ---

    def catat_transaksi(
        self, kode_produk: str, jenis: str, jumlah: int, keterangan: str = ""
    ) -> Transaksi:
        """Mencatat transaksi MASUK/KELUAR dan otomatis mengubah stok produk."""
        produk = self.dapatkan_produk(kode_produk)
        jenis_upper = jenis.strip().upper()

        if jenis_upper == "MASUK":
            produk.tambah_stok(jumlah)
        elif jenis_upper == "KELUAR":
            produk.kurangi_stok(jumlah)
        else:
            raise DataTidakValidError("Jenis transaksi harus 'MASUK' atau 'KELUAR'.")

        id_trx = f"TRX{len(self._riwayat_transaksi) + 1:03d}"
        trx = Transaksi(id_trx, produk.kode_produk, jenis_upper, jumlah, keterangan=keterangan)
        self._riwayat_transaksi.append(trx)
        self.simpan_semua()
        return trx

    def semua_transaksi(self) -> list[Transaksi]:
        """Mengembalikan seluruh riwayat transaksi stok."""
        return list(self._riwayat_transaksi)

    # --- Operasi Master Kategori & Supplier ---

    def tambah_kategori(self, kategori: Kategori) -> None:
        if kategori in self._daftar_kategori:
            raise DataDuplikatError(f"ID kategori '{kategori.id_kategori}' sudah terdaftar.")
        self._daftar_kategori.append(kategori)
        self.simpan_semua()

    def semua_kategori(self) -> list[Kategori]:
        return list(self._daftar_kategori)

    def tambah_supplier(self, supplier: Supplier) -> None:
        if supplier in self._daftar_supplier:
            raise DataDuplikatError(f"ID supplier '{supplier.id_supplier}' sudah terdaftar.")
        self._daftar_supplier.append(supplier)
        self.simpan_semua()

    def semua_supplier(self) -> list[Supplier]:
        return list(self._daftar_supplier)