"""GUI Tkinter: Sistem Inventaris Barang Toko Elektronik dan Aksesoris."""
import tkinter as tk
from tkinter import messagebox, ttk

from exceptions import InventarisError
from manager import Gudang
from models import Aksesoris, Kategori, PerangkatUtama, Supplier

NAVY = "#1f4e79"
DASAR = {"Kode": "kode_produk", "Nama": "nama", "Kategori": "kategori",
         "Supplier": "supplier", "Stok": "stok", "Harga": "harga"}
KHUSUS = {
    "Perangkat Utama": {"Garansi (bulan)": "garansi_bulan", "Daya (watt)": "daya_watt"},
    "Aksesoris": {"Kompatibilitas": "kompatibilitas", "Warna": "warna"},
}


class Aplikasi(tk.Tk):
    """Jendela utama aplikasi inventaris."""

    def __init__(self):
        super().__init__()
        self.gudang = Gudang()
        self.title("Sistem Inventaris Barang - Toko Elektronik & Aksesoris")
        self.geometry("1040x660")

        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TNotebook.Tab", font=("Segoe UI", 9, "bold"), padding=(12, 6))
        s.map("TNotebook.Tab", background=[("selected", NAVY)], foreground=[("selected", "white")])
        s.configure("Treeview", font=("Segoe UI", 9), rowheight=25)
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background=NAVY, foreground="white")

        hdr = tk.Frame(self, bg=NAVY, padx=16, pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text="SISTEM INVENTARIS BARANG - Toko Elektronik & Aksesoris",
                 font=("Segoe UI", 13, "bold"), bg=NAVY, fg="white").pack(side="left")
        self.total = tk.Label(hdr, font=("Segoe UI", 9, "bold"), bg="#163a5c", fg="white", padx=10, pady=4)
        self.total.pack(side="right")

        self.buku = ttk.Notebook(self)
        self.buku.pack(fill="both", expand=True, padx=10, pady=8)
        self._tab_produk()
        self._tab_transaksi()
        self._tab_master()
        self.segarkan()

    # ---------- Helper UI ----------
    def _form(self, induk, daftar, combo=()):
        f = ttk.Frame(induk)
        f.pack(fill="x", pady=(0, 6))
        f.columnconfigure((1, 3), weight=1)
        isian, lbl_map = {}, {}
        for i, nama in enumerate(daftar):
            r, c = i // 2, (i % 2) * 2
            lbl = ttk.Label(f, text=nama, width=15)
            lbl.grid(row=r, column=c, sticky="w", padx=(0, 6), pady=3)
            w = (ttk.Combobox if nama in combo else ttk.Entry)(f)
            w.grid(row=r, column=c + 1, sticky="ew", padx=(0, 12 if c == 0 else 0), pady=3)
            isian[nama], lbl_map[nama] = w, lbl
        return f, isian, lbl_map

    def _tombol(self, induk, daftar):
        bar = ttk.Frame(induk)
        bar.pack(fill="x", pady=(0, 8))
        for teks, fn in daftar:
            ttk.Button(bar, text=teks, command=lambda f=fn: self.jalankan(f)).pack(side="left", padx=(0, 5))

    def _tabel(self, induk, kolom, tinggi=8):
        f = ttk.Frame(induk)
        f.pack(fill="both", expand=True)
        tv = ttk.Treeview(f, columns=[k[0] for k in kolom], show="headings", height=tinggi)
        for nama, lebar in kolom:
            tv.heading(nama, text=nama)
            tv.column(nama, width=lebar)
        sb = ttk.Scrollbar(f, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return tv

    def _isi(self, tv, baris):
        tv.delete(*tv.get_children())
        for data in baris:
            tv.insert("", "end", values=data)

    # ---------- Tab ----------
    def _tab_produk(self):
        tab = ttk.Frame(self.buku, padding=10)
        self.buku.add(tab, text="Produk")

        f, self.p, self.lbl_p = self._form(tab, list(DASAR), ("Kategori", "Supplier"))
        for pasangan in KHUSUS.values():
            for idx, nama in enumerate(pasangan):
                lbl, w = ttk.Label(f, text=nama, width=15), ttk.Entry(f)
                lbl.grid(row=3, column=idx * 2, sticky="w", padx=(0, 6), pady=3)
                w.grid(row=3, column=idx * 2 + 1, sticky="ew", padx=(0, 12 if idx == 0 else 0), pady=3)
                self.lbl_p[nama], self.p[nama] = lbl, w

        self.p["Kategori"].bind("<<ComboboxSelected>>", lambda e: self.atur_kolom_kategori())
        self.p["Kategori"].bind("<KeyRelease>", lambda e: self.atur_kolom_kategori())
        self.atur_kolom_kategori()

        self._tombol(tab, [("Tambah", self.tambah), ("Ubah", self.ubah), ("Hapus", self.hapus),
                           ("Bersihkan", self.bersihkan), ("Simpan JSON", self.simpan), ("Muat Ulang", self.muat)])

        bc = ttk.Frame(tab)
        bc.pack(fill="x", pady=(0, 6))
        ttk.Label(bc, text="Cari Produk:").pack(side="left", padx=(0, 6))
        self.cari = ttk.Entry(bc, width=32)
        self.cari.pack(side="left")
        self.cari.bind("<KeyRelease>", lambda e: self.segarkan())

        self.tabel = self._tabel(tab, [("Kode", 90), ("Nama", 230), ("Kategori", 130),
                                       ("Supplier", 150), ("Stok", 70), ("Harga", 130)])
        self.tabel.bind("<<TreeviewSelect>>", lambda e: self.pilih())
        self.detail = tk.Label(tab, text="Pilih baris produk untuk melihat detail.",
                               bg="#eff6ff", fg=NAVY, anchor="w", padx=8, pady=5)
        self.detail.pack(fill="x", pady=(6, 0))

    def _tab_transaksi(self):
        tab = ttk.Frame(self.buku, padding=10)
        self.buku.add(tab, text="Transaksi Stok")
        _, self.t, _ = self._form(tab, ["Kode Produk", "Jenis", "Jumlah", "Keterangan"], ("Kode Produk", "Jenis"))
        self.t["Jenis"].config(values=["MASUK", "KELUAR"], state="readonly")
        self.t["Jenis"].set("MASUK")
        self._tombol(tab, [("Catat Transaksi", self.catat)])
        self.riwayat = self._tabel(tab, [("ID", 85), ("Tanggal", 145), ("Kode", 95),
                                         ("Jenis", 85), ("Jumlah", 75), ("Keterangan", 300)], 12)

    def _tab_master(self):
        tab = ttk.Frame(self.buku, padding=10)
        self.buku.add(tab, text="Kategori & Supplier")
        _, self.m, _ = self._form(tab, ["ID", "Nama", "Kontak Supplier"])
        self._tombol(tab, [("Tambah Kategori", self.tambah_kategori), ("Tambah Supplier", self.tambah_supplier)])
        split = ttk.Frame(tab)
        split.pack(fill="both", expand=True)
        split.columnconfigure((0, 1), weight=1)
        split.rowconfigure(0, weight=1)
        kiri, kanan = ttk.Frame(split), ttk.Frame(split)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        kanan.grid(row=0, column=1, sticky="nsew")
        self.tbl_kat = self._tabel(kiri, [("ID", 80), ("Nama Kategori", 200)], 12)
        self.tbl_sup = self._tabel(kanan, [("ID", 80), ("Nama Supplier", 180), ("Kontak", 140)], 12)

    # ---------- Aksi ----------
    def _jenis_aktif(self):
        return "Aksesoris" if "aksesoris" in self.nilai("Kategori").lower() else "Perangkat Utama"

    def atur_kolom_kategori(self, jenis=None):
        jenis = jenis or self._jenis_aktif()
        for nama_jenis, pasangan in KHUSUS.items():
            for k in pasangan:
                if nama_jenis == jenis:
                    self.lbl_p[k].grid()
                    self.p[k].grid()
                else:
                    self.p[k].delete(0, "end")
                    self.lbl_p[k].grid_remove()
                    self.p[k].grid_remove()

    def jalankan(self, fungsi):
        try:
            fungsi()
        except (InventarisError, ValueError) as err:
            self.gudang.muat_semua()
            messagebox.showerror("Error", str(err))
        self.segarkan()

    def nilai(self, k):
        return self.p[k].get().strip()

    def bersihkan(self):
        for k in (*DASAR, *KHUSUS["Perangkat Utama"], *KHUSUS["Aksesoris"]):
            self.p[k].delete(0, "end")
        self.atur_kolom_kategori()

    def pilih(self):
        if not self.tabel.selection():
            return
        p = self.gudang.dapatkan_produk(self.tabel.item(self.tabel.selection()[0], "values")[0])
        jenis = "Perangkat Utama" if isinstance(p, PerangkatUtama) else "Aksesoris"
        self.atur_kolom_kategori(jenis)
        self.detail.config(text=p.tampilkan_info())
        for label, attr in (*DASAR.items(), *KHUSUS[jenis].items()):
            val = getattr(p, attr, "")
            self.p[label].delete(0, "end")
            self.p[label].insert(0, int(val) if attr == "harga" else val)

    def tambah(self):
        dasar = [self.nilai(k) for k in ("Kode", "Nama", "Kategori", "Supplier")]
        dasar += [int(self.nilai("Stok")), float(self.nilai("Harga"))]
        p = (PerangkatUtama(*dasar, int(self.nilai("Garansi (bulan)")), int(self.nilai("Daya (watt)")))
             if self._jenis_aktif() == "Perangkat Utama"
             else Aksesoris(*dasar, self.nilai("Kompatibilitas"), self.nilai("Warna")))
        self.gudang.tambah_produk(p)
        self.bersihkan()

    def ubah(self):
        p = self.gudang.dapatkan_produk(self.nilai("Kode"))
        data = {"nama": self.nilai("Nama"), "kategori": self.nilai("Kategori"),
                "supplier": self.nilai("Supplier"), "harga": float(self.nilai("Harga"))}
        if isinstance(p, PerangkatUtama):
            data.update(garansi_bulan=int(self.nilai("Garansi (bulan)")), daya_watt=int(self.nilai("Daya (watt)")))
        else:
            data.update(kompatibilitas=self.nilai("Kompatibilitas"), warna=self.nilai("Warna"))
        self.gudang.ubah_produk(p.kode_produk, **data)

    def hapus(self):
        p = self.gudang.dapatkan_produk(self.nilai("Kode"))
        if messagebox.askyesno("Konfirmasi", f"Hapus produk '{p.nama}'?"):
            self.gudang.hapus_produk(p.kode_produk)
            self.bersihkan()

    def simpan(self):
        self.gudang.simpan_semua()
        messagebox.showinfo("Sukses", "Data disimpan ke JSON.")

    def muat(self):
        self.gudang.muat_semua()
        messagebox.showinfo("Sukses", f"Data dimuat ulang ({len(self.gudang)} produk).")

    def catat(self):
        self.gudang.catat_transaksi(self.t["Kode Produk"].get(), self.t["Jenis"].get(),
                                    int(self.t["Jumlah"].get()), self.t["Keterangan"].get())
        self.t["Jumlah"].delete(0, "end")
        self.t["Keterangan"].delete(0, "end")

    def tambah_kategori(self):
        self.gudang.tambah_kategori(Kategori(self.m["ID"].get(), self.m["Nama"].get()))
        self.m["ID"].delete(0, "end")
        self.m["Nama"].delete(0, "end")

    def tambah_supplier(self):
        self.gudang.tambah_supplier(Supplier(self.m["ID"].get(), self.m["Nama"].get(), self.m["Kontak Supplier"].get()))
        for k in self.m:
            self.m[k].delete(0, "end")

    def segarkan(self):
        self.total.config(text=f"Total Produk: {len(self.gudang)} jenis | Aset: Rp{self.gudang.total_nilai_aset():,.0f}")
        self._isi(self.tabel, [(p.kode_produk, p.nama, p.kategori, p.supplier, p.stok, f"Rp{p.harga:,.0f}")
                               for p in self.gudang.cari_produk(self.cari.get())])
        self.p["Kategori"]["values"] = [k.nama_kategori for k in self.gudang.semua_kategori()]
        self.p["Supplier"]["values"] = [s.nama_supplier for s in self.gudang.semua_supplier()]
        self.t["Kode Produk"]["values"] = [p.kode_produk for p in self.gudang.semua_produk()]
        self._isi(self.riwayat, [(t.id_transaksi, t.tanggal, t.kode_produk, t.jenis, t.jumlah, t.keterangan)
                                 for t in self.gudang.semua_transaksi()])
        self._isi(self.tbl_kat, [(k.id_kategori, k.nama_kategori) for k in self.gudang.semua_kategori()])
        self._isi(self.tbl_sup, [(s.id_supplier, s.nama_supplier, s.kontak) for s in self.gudang.semua_supplier()])


if __name__ == "__main__":
    Aplikasi().mainloop()