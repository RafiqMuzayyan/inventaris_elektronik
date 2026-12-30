"""Titik masuk utama aplikasi Sistem Inventaris Toko Elektronik & Aksesoris."""

from cli import jalankan_cli
from exceptions import InventarisError
from manager import Gudang


def main() -> None:
    """Inisialisasi Gudang dan jalankan antarmuka aplikasi."""
    try:
        gudang = Gudang()
        jalankan_cli(gudang)
    except KeyboardInterrupt:
        print("\nProgram dihentikan oleh pengguna.")
    except InventarisError as err:
        print(f"[ERROR FATAL] {err}")


if __name__ == "__main__":
    main()