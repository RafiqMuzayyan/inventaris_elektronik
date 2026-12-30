"""Lapisan antarmuka terminal (CLI) untuk Sistem Inventaris Toko Elektronik."""

from exceptions import InventarisError
from manager import Gudang
from models import Aksesoris, Kategori, PerangkatUtama, Supplier


def _input_int(prompt: str, opsional: bool = False) -> int | None:
    """Membaca input bilangan bulat dengan pengecekan ValueError."""
    teks = input(prompt).strip()
    if opsional and teks == "":
        return None
    try:
        return int(teks)
    except ValueError as e:
        raise ValueError("Input harus berupa angka bulat.") from e


def _input_float(prompt: str, opsional: bool = False) -> float | None:
    """Membaca input angka desimal/harga dengan pengecekan ValueError."""
    teks = input(prompt).strip()
    if opsional and teks == "":
        return None
    try:
        return float(teks)
    except ValueError as e:
        raise ValueError("Input harga harus berupa angka.") from e


def _menu_tambah_produk(gudang: Gudang) -> None:
    """Menambah objek PerangkatUtama atau Aksesoris ke gudang."""
    print("\n--- TAMBAH PRODUK BARU ---")
    print("1. Perangkat Utama (Laptop, Monitor, Printer, dll.)")
    print("2. Aksesoris (Mouse, Keyboard, Kabel, dll.)")
    jenis = input("Pilih jenis produk (1/2): ").strip()
    if jenis not in ("1", "2"):
        print("Pilihan jenis produk tidak valid.")
        return

    print("Kategori tersedia:", ", ".join(k.nama_kategori for k in gudang.semua_kategori()) or "-")
    print("Supplier tersedia:", ", ".join(s.nama_supplier for s in gudang.semua_supplier()) or "-")

    kode = input("Kode Produk : ")
    nama = input("Nama Produk : ")
    kategori = input("Kategori    : ")
    supplier = input("Supplier    : ")
    stok = _input_int("Stok Awal   : ")
    harga = _input_float("Harga (Rp)  : ")

    if jenis == "1":
        garansi = _input_int("Garansi (bulan) : ")
        daya = _input_int("Daya (watt)     : ")
        produk = PerangkatUtama(kode, nama, kategori, supplier, stok, harga, garansi, daya)
    else:
        kompatibilitas = input("Kompatibilitas  : ")
        warna = input("Warna           : ")
        produk = Aksesoris(kode, nama, kategori, supplier, stok, harga, kompatibilitas, warna)

    gudang.tambah_produk(produk)
    print(f"Berhasil menambahkan produk: {produk.nama} ({produk.kode_produk})")


def _menu_tampil_produk(gudang: Gudang) -> None:
    """Menampilkan semua produk dengan looping polymorphism dan len(gudang)."""
    print(f"\n--- DAFTAR PRODUK GUDANG (Total: {len(gudang)} jenis) ---")
    daftar = gudang.semua_produk()
    if not daftar:
        print("Belum ada data produk di gudang.")
        return

    for idx, produk in enumerate(daftar, start=1):
        print(f"{idx}. {produk.tampilkan_info()}")
    print(f"Total Nilai Aset Gudang: Rp{gudang.total_nilai_aset():,.0f}")


def _menu_cari_produk(gudang: Gudang) -> None:
    """Mencari produk berdasarkan kode, nama, atau kategori."""
    print("\n--- CARI PRODUK ---")
    kata_kunci = input("Masukkan kata kunci (kode/nama/kategori): ")
    hasil = gudang.cari_produk(kata_kunci)
    if not hasil:
        print("Tidak ada produk yang cocok.")
        return
    for idx, produk in enumerate(hasil, start=1):
        print(f"{idx}. {produk.tampilkan_info()}")


def _menu_ubah_produk(gudang: Gudang) -> None:
    """Mengubah data produk berdasarkan kode (kosongkan jika tidak diubah)."""
    print("\n--- UBAH DATA PRODUK ---")
    kode = input("Masukkan kode produk: ")
    produk = gudang.dapatkan_produk(kode)
    print("Data saat ini:", produk.tampilkan_info())
    print("(Tekan Enter jika tidak ingin mengubah kolom)")

    data_baru: dict = {}
    nama = input(f"Nama [{produk.nama}]: ").strip()
    if nama:
        data_baru["nama"] = nama

    harga = _input_float(f"Harga [{produk.harga:,.0f}]: ", opsional=True)
    if harga is not None:
        data_baru["harga"] = harga

    if isinstance(produk, PerangkatUtama):
        garansi = _input_int(f"Garansi bln [{produk.garansi_bulan}]: ", opsional=True)
        daya = _input_int(f"Daya watt [{produk.daya_watt}]: ", opsional=True)
        if garansi is not None:
            data_baru["garansi_bulan"] = garansi
        if daya is not None:
            data_baru["daya_watt"] = daya
    elif isinstance(produk, Aksesoris):
        komp = input(f"Kompatibilitas [{produk.kompatibilitas}]: ").strip()
        warna = input(f"Warna [{produk.warna}]: ").strip()
        if komp:
            data_baru["kompatibilitas"] = komp
        if warna:
            data_baru["warna"] = warna

    if not data_baru:
        print("Tidak ada perubahan yang dilakukan.")
        return

    updated = gudang.ubah_produk(kode, **data_baru)
    print("Data berhasil diperbarui:", updated.tampilkan_info())


def _menu_hapus_produk(gudang: Gudang) -> None:
    """Menghapus produk berdasarkan kode dengan konfirmasi."""
    print("\n--- HAPUS PRODUK ---")
    kode = input("Masukkan kode produk yang akan dihapus: ")
    produk = gudang.dapatkan_produk(kode)
    print("Target hapus:", produk.tampilkan_info())
    konfirmasi = input("Yakin ingin menghapus? (y/n): ").strip().lower()
    if konfirmasi == "y":
        gudang.hapus_produk(kode)
        print(f"Produk '{produk.nama}' berhasil dihapus.")
    else:
        print("Penghapusan dibatalkan.")


def _menu_transaksi(gudang: Gudang) -> None:
    """Sub-menu pencatatan barang masuk, barang keluar, dan riwayat transaksi."""
    print("\n--- TRANSAKSI STOK ---")
    print("1. Barang Masuk (Restock)")
    print("2. Barang Keluar")
    print("3. Lihat Riwayat Transaksi")
    pilih = input("Pilih (1-3): ").strip()

    if pilih in ("1", "2"):
        jenis = "MASUK" if pilih == "1" else "KELUAR"
        kode = input("Kode Produk : ")
        jumlah = _input_int("Jumlah      : ")
        ket = input("Keterangan  : ")
        trx = gudang.catat_transaksi(kode, jenis, jumlah, ket)
        print("Transaksi berhasil dicatat:", trx)
    elif pilih == "3":
        riwayat = gudang.semua_transaksi()
        if not riwayat:
            print("Belum ada riwayat transaksi.")
            return
        for trx in riwayat:
            print(trx)
    else:
        print("Pilihan tidak valid.")


def _menu_master_data(gudang: Gudang) -> None:
    """Sub-menu lihat dan tambah Kategori serta Supplier."""
    print("\n--- KELOLA KATEGORI & SUPPLIER ---")
    print("1. Lihat Kategori")
    print("2. Tambah Kategori")
    print("3. Lihat Supplier")
    print("4. Tambah Supplier")
    pilih = input("Pilih (1-4): ").strip()

    if pilih == "1":
        for k in gudang.semua_kategori():
            print(k)
    elif pilih == "2":
        id_k = input("ID Kategori   : ")
        nama_k = input("Nama Kategori : ")
        gudang.tambah_kategori(Kategori(id_k, nama_k))
        print("Kategori berhasil ditambahkan.")
    elif pilih == "3":
        for s in gudang.semua_supplier():
            print(s)
    elif pilih == "4":
        id_s = input("ID Supplier   : ")
        nama_s = input("Nama Supplier : ")
        kontak = input("Kontak        : ")
        gudang.tambah_supplier(Supplier(id_s, nama_s, kontak))
        print("Supplier berhasil ditambahkan.")
    else:
        print("Pilihan tidak valid.")


def _menu_simpan_muat(gudang: Gudang) -> None:
    """Sub-menu simpan atau muat ulang data JSON secara manual."""
    print("\n--- SIMPAN / MUAT DATA JSON ---")
    print("1. Simpan Data ke JSON")
    print("2. Muat Ulang Data dari JSON")
    pilih = input("Pilih (1/2): ").strip()
    if pilih == "1":
        gudang.simpan_semua()
        print("Seluruh data berhasil disimpan ke JSON.")
    elif pilih == "2":
        gudang.muat_semua()
        print(f"Data berhasil dimuat ulang ({len(gudang)} produk).")
    else:
        print("Pilihan tidak valid.")


def jalankan_cli(gudang: Gudang) -> None:
    """Menjalankan loop menu utama CLI dengan penanganan exception."""
    while True:
        print("\n=== SISTEM INVENTARIS TOKO ELEKTRONIK & AKSESORIS ===")
        print("1. Tambah Produk")
        print("2. Tampilkan Semua Produk")
        print("3. Cari Produk")
        print("4. Ubah Data Produk")
        print("5. Hapus Produk")
        print("6. Transaksi Stok (Masuk / Keluar / Riwayat)")
        print("7. Kelola Kategori & Supplier")
        print("8. Simpan / Muat Data Manual")
        print("0. Keluar")

        pilihan = input("Pilih menu (0-8): ").strip()
        try:
            if pilihan == "1":
                _menu_tambah_produk(gudang)
            elif pilihan == "2":
                _menu_tampil_produk(gudang)
            elif pilihan == "3":
                _menu_cari_produk(gudang)
            elif pilihan == "4":
                _menu_ubah_produk(gudang)
            elif pilihan == "5":
                _menu_hapus_produk(gudang)
            elif pilihan == "6":
                _menu_transaksi(gudang)
            elif pilihan == "7":
                _menu_master_data(gudang)
            elif pilihan == "8":
                _menu_simpan_muat(gudang)
            elif pilihan == "0":
                gudang.simpan_semua()
                print("Data tersimpan. Terima kasih telah menggunakan sistem!")
                break
            else:
                print("Menu tidak dikenal. Pilih angka 0 sampai 8.")
        except (InventarisError, ValueError) as err:
            print(f"[ERROR] {err}")