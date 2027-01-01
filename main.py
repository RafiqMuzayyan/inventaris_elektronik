"""Titik masuk utama aplikasi Sistem Inventaris Toko Elektronik & Aksesoris."""

import sys
from cli import jalankan_cli
from exceptions import InventarisError
from gui import Aplikasi
from manager import Gudang


def main() -> None:
    """Menjalankan GUI secara default, atau CLI jika memakai argumen --cli."""
    if "--cli" in sys.argv:
        try:
            gudang = Gudang()
            jalankan_cli(gudang)
        except KeyboardInterrupt:
            print("\nProgram dihentikan oleh pengguna.")
        except InventarisError as err:
            print(f"[ERROR FATAL] {err}")
    else:
        Aplikasi().mainloop()


if __name__ == "__main__":
    main()