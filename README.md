# UAS-PD-26

# EventRadar
```markdown
# EventRadar

Aplikasi desktop berbasis **Python** dan **Tkinter** untuk mengelola, mencari, dan memantau informasi acara (*event*) secara lokal. Proyek ini dikembangkan sebagai tugas akhir (UAS) mata kuliah **Pemrograman Dasar** (S1 Sains Data, Universitas Negeri Surabaya — Kelas 2026D).

---

## Deskripsi Proyek

**EventRadar** dirancang agar ringan dijalankan secara lokal tanpa memerlukan *server* atau basis data eksternal. Seluruh data acara, akun pengguna, dan pendaftaran dikelola melalui penyimpanan lokal berbasis **JSON**, serta dilengkapi dukungan tampilan aset poster acara.

---

## Fitur Utama

* **Manajemen Akun & Peran:** Mengelola data pengguna (`users.json`) dengan pemisahan alur peran (seperti mahasiswa/peserta dan penyelenggara acara)
* **Pengelolaan Data Acara:** Menyimpan, menampilkan, dan memperbarui daftar informasi acara (`events.json` dan `models/event.py`)
* **Dukungan Poster Acara:** Menampilkan aset gambar poster acara dari direktori `posters/`
* **Pencatatan Pendaftaran:** Menyediakan berkas penyimpanan data pendaftaran acara (`registrations.json`)
* **Antarmuka Desktop GUI:** Seluruh interaksi pengguna dijalankan melalui antarmuka grafis berbasis Tkinter (`main.py`)[cite: 1]

---

## Struktur Proyek

```text
UAS PEMDAS/
├── main.py                  # Skrip utama aplikasi Tkinter & logika antarmuka
├── data/
│   ├── event.json           # Berkas data tambahan acara
│   ├── events.json          # Berkas utama daftar acara
│   ├── registrations.json   # Berkas data pendaftaran acara
│   └── users.json           # Berkas data akun pengguna
├── models/
│   └── event.py             # Definisi model/kelas objek Event
└── posters/                 # Direktori aset gambar poster (.jpg / .png)

```



---

## Cara Menjalankan & Pengujian

### Cara Menjalankan

1. **Siapkan lingkungan Python:** Pastikan Python 3 sudah terpasang di komputer (modul `tkinter` dan `json` sudah tersedia secara bawaan), serta pasang pustaka `Pillow` apabila skrip memuat gambar poster:
```bash
pip install pillow

```


2. **Buka terminal atau VS Code** dan arahkan ke direktori utama proyek yang berisi `main.py`:
```bash
cd "UAS PEMDAS"

```


3. **Jalankan aplikasi:**
```bash
python main.py

```


*(Catatan: Pastikan perintah dijalankan langsung dari dalam folder `UAS PEMDAS` agar jalur relatif ke folder `data/` dan `posters/` terbaca dengan benar.)*

### Pengujian

* **Pengujian Jalur Berkas (*File Path*):** Memastikan `main.py` mampu membaca `data/events.json`, `data/users.json`, dan gambar di dalam `posters/` tanpa galat `FileNotFoundError`
* **Pengujian Validasi JSON:** Memastikan berkas JSON yang masih kosong atau baru diinisialisasi (`event.json`, `registrations.json`) dapat diproses tanpa memicu `JSONDecodeError`
* **Pengujian Alur Pengguna & Acara:** Menguji proses akses akun, penampilan daftar acara, serta pemuatan poster acara pada antarmuka Tkinter
* **Pengujian Tampilan GUI:** Memeriksa tata letak jendela dan ukuran tampilan gambar poster agar tidak terpotong atau memperlambat kinerja aplikasi

Anggota Kelompok:
1. A Ditya Ananda Pratama - 26031554010
2. Andrean Massrie Putra - 26031554083
3. Qonita Ghevarina - 26031554110
