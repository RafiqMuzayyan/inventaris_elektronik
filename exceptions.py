"""Modul custom exception untuk validasi aturan bisnis inventaris."""


class InventarisError(Exception):
    """Base exception untuk seluruh error pada sistem inventaris."""
    pass


class DataTidakValidError(InventarisError):
    """Muncul saat input data tidak memenuhi aturan (kosong, negatif, atau nol)."""
    pass


class StokTidakCukupError(InventarisError):
    """Muncul saat transaksi barang keluar melebihi stok yang tersedia."""
    pass


class ProdukTidakDitemukanError(InventarisError):
    """Muncul saat kode produk yang dicari/diubah/dihapus tidak ada di gudang."""
    pass


class DataDuplikatError(InventarisError):
    """Muncul saat kode produk, ID kategori, atau ID supplier sudah terdaftar."""
    pass