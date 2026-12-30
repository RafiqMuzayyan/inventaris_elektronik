"""Modul entitas OOP untuk Sistem Inventaris Toko Elektronik & Aksesoris."""

from abc import ABC, abstractmethod
from datetime import datetime
from exceptions import DataTidakValidError, StokTidakCukupError


class ItemBase(ABC):
    """Abstract Class sebagai kontrak wajib untuk seluruh kelas produk."""

    @abstractmethod
    def tampilkan_info(self) -> str:
        """Mengembalikan ringkasan informasi lengkap produk."""
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        """Mengubah objek menjadi dictionary agar bisa disimpan ke JSON."""
        pass


class Produk(ItemBase):
    """Parent Class untuk seluruh barang elektronik di gudang."""

    def __init__(
        self,
        kode_produk: str,
        nama: str,
        kategori: str,
        supplier: str,
        stok: int,
        harga: float,
    ) -> None:
        if not str(kode_produk).strip():
            raise DataTidakValidError("Kode produk tidak boleh kosong.")
        if not str(nama).strip():
            raise DataTidakValidError("Nama produk tidak boleh kosong.")
        if not str(kategori).strip():
            raise DataTidakValidError("Kategori tidak boleh kosong.")
        if not str(supplier).strip():
            raise DataTidakValidError("Supplier tidak boleh kosong.")

        self.kode_produk = kode_produk.strip().upper()
        self.nama = nama.strip()
        self.kategori = kategori.strip()
        self.supplier = supplier.strip()

        # Inisialisasi melalui setter @property agar langsung tervalidasi
        self._stok = 0          # Protected attribute
        self.__harga = 0.0      # Private attribute
        self.stok = stok
        self.harga = harga

    @property
    def stok(self) -> int:
        """Getter untuk atribut protected _stok."""
        return self._stok

    @stok.setter
    def stok(self, nilai: int) -> None:
        """Setter untuk _stok dengan validasi tidak boleh negatif."""
        if not isinstance(nilai, int) or isinstance(nilai, bool) or nilai < 0:
            raise DataTidakValidError("Stok harus berupa bilangan bulat minimal 0.")
        self._stok = nilai

    @property
    def harga(self) -> float:
        """Getter untuk atribut private __harga."""
        return self.__harga

    @harga.setter
    def harga(self, nilai: float) -> None:
        """Setter untuk __harga dengan validasi harus lebih dari 0."""
        if not isinstance(nilai, (int, float)) or isinstance(nilai, bool) or nilai <= 0:
            raise DataTidakValidError("Harga produk harus lebih dari 0.")
        self.__harga = float(nilai)

    def tambah_stok(self, jumlah: int) -> None:
        """Menambah stok barang masuk."""
        if not isinstance(jumlah, int) or isinstance(jumlah, bool) or jumlah <= 0:
            raise DataTidakValidError("Jumlah barang masuk harus lebih dari 0.")
        self._stok += jumlah

    def kurangi_stok(self, jumlah: int) -> None:
        """Mengurangi stok barang keluar dengan pengecekan ketersediaan."""
        if not isinstance(jumlah, int) or isinstance(jumlah, bool) or jumlah <= 0:
            raise DataTidakValidError("Jumlah barang keluar harus lebih dari 0.")
        if jumlah > self._stok:
            raise StokTidakCukupError(
                f"Stok '{self.nama}' tidak cukup (tersedia: {self._stok}, diminta: {jumlah})."
            )
        self._stok -= jumlah

    def hitung_nilai_aset(self) -> float:
        """Menghitung total nilai aset produk (stok x harga)."""
        return self._stok * self.__harga

    def tampilkan_info(self) -> str:
        """Implementasi dasar informasi produk."""
        return (
            f"[{self.kode_produk}] {self.nama} | Kategori: {self.kategori} | "
            f"Supplier: {self.supplier} | Stok: {self._stok} | "
            f"Harga: Rp{self.__harga:,.0f}"
        )

    def to_dict(self) -> dict:
        """Konversi atribut dasar produk ke dictionary."""
        return {
            "tipe": "Produk",
            "kode_produk": self.kode_produk,
            "nama": self.nama,
            "kategori": self.kategori,
            "supplier": self.supplier,
            "stok": self._stok,
            "harga": self.__harga,
        }

    def __str__(self) -> str:
        """Magic method untuk representasi string ringkas."""
        return self.tampilkan_info()

    def __eq__(self, other: object) -> bool:
        """Magic method untuk membandingkan kesamaan produk berdasarkan kode."""
        if not isinstance(other, Produk):
            return False
        return self.kode_produk == other.kode_produk


class PerangkatUtama(Produk):
    """Child Class 1: perangkat elektronik utama (Laptop, Monitor, Printer, dll.)."""

    def __init__(
        self,
        kode_produk: str,
        nama: str,
        kategori: str,
        supplier: str,
        stok: int,
        harga: float,
        garansi_bulan: int,
        daya_watt: int,
    ) -> None:
        super().__init__(kode_produk, nama, kategori, supplier, stok, harga)
        self._garansi_bulan = 0
        self._daya_watt = 1
        self.garansi_bulan = garansi_bulan
        self.daya_watt = daya_watt

    @property
    def garansi_bulan(self) -> int:
        return self._garansi_bulan

    @garansi_bulan.setter
    def garansi_bulan(self, nilai: int) -> None:
        if not isinstance(nilai, int) or isinstance(nilai, bool) or nilai < 0:
            raise DataTidakValidError("Garansi (bulan) harus bilangan bulat minimal 0.")
        self._garansi_bulan = nilai

    @property
    def daya_watt(self) -> int:
        return self._daya_watt

    @daya_watt.setter
    def daya_watt(self, nilai: int) -> None:
        if not isinstance(nilai, int) or isinstance(nilai, bool) or nilai <= 0:
            raise DataTidakValidError("Daya (watt) harus bilangan bulat lebih dari 0.")
        self._daya_watt = nilai

    def tampilkan_info(self) -> str:
        """Override method (Polymorphism) dengan tambahan garansi & daya."""
        dasar = super().tampilkan_info()
        return f"{dasar} | Garansi: {self._garansi_bulan} bln | Daya: {self._daya_watt}W"

    def to_dict(self) -> dict:
        """Override to_dict dengan penanda tipe PerangkatUtama."""
        data = super().to_dict()
        data.update({
            "tipe": "PerangkatUtama",
            "garansi_bulan": self._garansi_bulan,
            "daya_watt": self._daya_watt,
        })
        return data


class Aksesoris(Produk):
    """Child Class 2: aksesoris elektronik (Mouse, Keyboard, Kabel, Charger, dll.)."""

    def __init__(
        self,
        kode_produk: str,
        nama: str,
        kategori: str,
        supplier: str,
        stok: int,
        harga: float,
        kompatibilitas: str,
        warna: str,
    ) -> None:
        super().__init__(kode_produk, nama, kategori, supplier, stok, harga)
        self._kompatibilitas = ""
        self._warna = ""
        self.kompatibilitas = kompatibilitas
        self.warna = warna

    @property
    def kompatibilitas(self) -> str:
        return self._kompatibilitas

    @kompatibilitas.setter
    def kompatibilitas(self, nilai: str) -> None:
        if not str(nilai).strip():
            raise DataTidakValidError("Kompatibilitas aksesoris tidak boleh kosong.")
        self._kompatibilitas = nilai.strip()

    @property
    def warna(self) -> str:
        return self._warna

    @warna.setter
    def warna(self, nilai: str) -> None:
        if not str(nilai).strip():
            raise DataTidakValidError("Warna aksesoris tidak boleh kosong.")
        self._warna = nilai.strip()

    def tampilkan_info(self) -> str:
        """Override method (Polymorphism) dengan tambahan kompatibilitas & warna."""
        dasar = super().tampilkan_info()
        return f"{dasar} | Kompatibel: {self._kompatibilitas} | Warna: {self._warna}"

    def to_dict(self) -> dict:
        """Override to_dict dengan penanda tipe Aksesoris."""
        data = super().to_dict()
        data.update({
            "tipe": "Aksesoris",
            "kompatibilitas": self._kompatibilitas,
            "warna": self._warna,
        })
        return data


class Kategori:
    """Entitas master untuk kategori produk."""

    def __init__(self, id_kategori: str, nama_kategori: str) -> None:
        if not str(id_kategori).strip() or not str(nama_kategori).strip():
            raise DataTidakValidError("ID dan nama kategori tidak boleh kosong.")
        self.id_kategori = id_kategori.strip().upper()
        self.nama_kategori = nama_kategori.strip()

    def to_dict(self) -> dict:
        return {
            "id_kategori": self.id_kategori,
            "nama_kategori": self.nama_kategori,
        }

    def __str__(self) -> str:
        return f"[{self.id_kategori}] {self.nama_kategori}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Kategori):
            return False
        return self.id_kategori == other.id_kategori


class Supplier:
    """Entitas master untuk pemasok barang elektronik."""

    def __init__(self, id_supplier: str, nama_supplier: str, kontak: str) -> None:
        if not str(id_supplier).strip() or not str(nama_supplier).strip():
            raise DataTidakValidError("ID dan nama supplier tidak boleh kosong.")
        if not str(kontak).strip():
            raise DataTidakValidError("Kontak supplier tidak boleh kosong.")
        self.id_supplier = id_supplier.strip().upper()
        self.nama_supplier = nama_supplier.strip()
        self.kontak = kontak.strip()

    def to_dict(self) -> dict:
        return {
            "id_supplier": self.id_supplier,
            "nama_supplier": self.nama_supplier,
            "kontak": self.kontak,
        }

    def __str__(self) -> str:
        return f"[{self.id_supplier}] {self.nama_supplier} (Kontak: {self.kontak})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Supplier):
            return False
        return self.id_supplier == other.id_supplier


class Transaksi:
    """Entitas pencatatan riwayat transaksi barang masuk dan keluar."""

    def __init__(
        self,
        id_transaksi: str,
        kode_produk: str,
        jenis: str,
        jumlah: int,
        tanggal: str | None = None,
        keterangan: str = "",
    ) -> None:
        jenis_upper = str(jenis).strip().upper()
        if jenis_upper not in ("MASUK", "KELUAR"):
            raise DataTidakValidError("Jenis transaksi harus 'MASUK' atau 'KELUAR'.")
        if not isinstance(jumlah, int) or isinstance(jumlah, bool) or jumlah <= 0:
            raise DataTidakValidError("Jumlah transaksi harus bilangan bulat lebih dari 0.")

        self.id_transaksi = id_transaksi.strip().upper()
        self.kode_produk = kode_produk.strip().upper()
        self.jenis = jenis_upper
        self.jumlah = jumlah
        self.tanggal = tanggal or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.keterangan = keterangan.strip()

    def to_dict(self) -> dict:
        return {
            "id_transaksi": self.id_transaksi,
            "kode_produk": self.kode_produk,
            "jenis": self.jenis,
            "jumlah": self.jumlah,
            "tanggal": self.tanggal,
            "keterangan": self.keterangan,
        }

    def __str__(self) -> str:
        ket = f" | Ket: {self.keterangan}" if self.keterangan else ""
        return (
            f"[{self.id_transaksi}] {self.tanggal} | {self.jenis:<6} | "
            f"Kode: {self.kode_produk} | Qty: {self.jumlah}{ket}"
        )