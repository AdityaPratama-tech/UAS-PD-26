# UAS-PD-26

# EventRadar
---

## Deskripsi Proyek

**EventRadar** adalah aplikasi desktop berbasis **Python** dan **Tkinter** (dengan berkas utama `main.py` sekitar 58,5 KB serta modul `models/event.py`) untuk mengelola informasi acara (*event*), pengguna, dan pendaftaran/poster acara secara lokal menggunakan penyimpanan berbasis **JSON** (`events.json`, `users.json`, serta berkas pendukung di folder `data/`) dan aset gambar di `posters/`.

---

## Fitur Utama

* **Pengelolaan Data Acara (`events.json` & `models/event.py`):** Menyimpan dan merepresentasikan data acara, termasuk dukungan poster acara di folder `posters/` (seperti `poster_1.jpg` hingga `poster_5.png` dan gambar resolusi tinggi).
* **Manajemen Pengguna & Peran (`users.json` serta jejak `.pyc` `mahasiswa` dan `penyelenggara`):** Menangani akun pengguna dan pembagian peran antara mahasiswa dan penyelenggara pada alur aplikasi.
* **Pencatatan Pendaftaran / Data Tambahan (`registrations.json` & `event.json`):** Tersedia berkas data pendukung di `data/` (meski beberapa berkas berukuran 2 byte, sehingga perlu dipastikan apakah memang diinisialisasi kosong `[]` atau `{}`).
* **Antarmuka GUI Desktop Tkinter (`main.py`):** Menyatukan tampilan antarmuka, navigasi, dan pemuatan aset poster/data dalam satu skrip utama.

---

## Cara Menjalankan

1. **Ekstrak arsip terlebih dahulu** ke folder kerja lokal (misalnya di VS Code) dan arahkan ke folder terdalam yang berisi `main.py` (`UAS PEMDAS/`).
2. **Pastikan Python 3 terpasang** beserta modul bawaan `tkinter` dan `json` (serta pustaka gambar seperti `Pillow` jika skrip memuat `.jpg`/`.png` di Tkinter).
3. **Jalankan aplikasi dari terminal** di direktori yang memuat `main.py`:
```bash
python main.py

```


4. **Perhatikan *working directory*:** Pastikan perintah dijalankan dari folder `UAS PEMDAS` agar *relative path* ke `data/` dan `posters/` terbaca dengan benar.

---

## Pengujian

* **Uji Inisialisasi & *Path* File:** Jalankan `main.py` dari direktori proyek dan cek apakah pembacaan `events.json`, `users.json`, serta file gambar di `posters/` berjalan tanpa `FileNotFoundError`.
* **Uji *Parsing* JSON pada File Kecil/Kosong:** Periksa perilaku aplikasi saat membaca berkas berukuran 2 byte (`event.json`, `registrations.json`, dan `models/events.json`) agar tidak memunculkan `JSONDecodeError`.
* **Uji Alur Pengguna & Acara:** Coba alur masuk/penggunaan akun (`users.json`), pembuatan/pembaruan data acara (`events.json`), serta pemanggilan poster terkait.
* **Uji Tampilan GUI & Aset:** Pastikan ukuran gambar di `posters/` (beberapa berukuran hingga ~3,56 MB) tidak membuat jendela Tkinter lambat atau terpotong saat ditampilkan.

---

## Struktur Proyek

Struktur yang teridentifikasi di dalam arsip `UAS PEMDAS BENERAN FIKS.zip` (dengan *nesting* folder awal `UAS PEMDAS BENERAN FIKS/.../UAS PEMDAS/`):

```text
UAS PEMDAS/
├── main.py                      # Skrip utama aplikasi Tkinter (~58,5 KB)
├── data/
│   ├── event.json               # Berkas data acara (2 byte)
│   ├── events.json              # Berkas utama data acara (~2,98 KB)
│   ├── registrations.json       # Berkas data pendaftaran/registrasi (2 byte)
│   └── users.json               # Berkas data pengguna (353 byte)
├── models/
│   ├── event.py                 # Model data/kelas Event (~1,17 KB)
│   ├── events.json              # Berkas events.json di folder models (2 byte)
│   └── __pycache__/             # Cache bytecode (.pyc: event, mahasiswa, penyelenggara, __init__)
├── poster/                      # Folder kosong (nama tunggal)
├── posters/                     # Aset gambar poster (.jpg dan .png, poster_1 s.d. poster_5)
└── __pycache__/                 # Cache bytecode main.cpython-312.pyc

```

---

Anggota Kelompok:
1. A Ditya Ananda Pratama - 26031554010
2. Andrean Massrie Putra - 26031554083
3. Qonita Ghevarina - 26031554110

Dosen pengampu: Sabrina Amelialevi, S.Kom, M.Kom
