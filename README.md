# UAS-PD-26

# EventRadar — UNESA

**EventRadar — UNESA** adalah aplikasi desktop berbasis *Graphical User Interface* (GUI) yang dibangun menggunakan bahasa pemrograman Python (`tkinter`, `tkinter.ttk`, dan `Pillow`). Aplikasi ini dirancang sebagai pusat informasi terpadu untuk mempublikasikan, mencari, menjadwalkan, serta mengelola pendaftaran berbagai kegiatan dan acara kampus di lingkungan Universitas Negeri Surabaya (UNESA).

---

## Informasi Akademik & Tim Penyusun

* **Mata Kuliah:** Pemrograman Dasar — Kelas 2026D
* **Program Studi / Fakultas:** S1 Sains Data, FMIPA — Universitas Negeri Surabaya (UNESA)
* **Dosen Pengampu:** Sabrina Amelialevi, S.Kom., M.Kom.
* **Kelompok:** Kelompok 4 (2026)

| Nama Anggota | NIM |
| :--- | :--- |
| A Ditya Ananda Pratama | 26031554010 |
| Andrean Massrie Putra | 26031554083 |
| Qonita Ghevarina | 26031554110 |

---

## Fitur Utama

Aplikasi ini menerapkan sistem **Role-Based Access Control (RBAC)** berdasarkan domain email saat *login*:

### 1. Peran Mahasiswa (`@mhs.unesa.ac.id`)
- **Dashboard Ringkasan:** Menampilkan statistik Total Acara, Acara Gratis, Acara Diikuti, serta 5 acara mendatang terdekat.
- **Jelajahi Acara, Pencarian & Filter:** Menelusuri daftar acara lengkap dengan poster, pencarian kata kunci (nama, lokasi, kategori, bidang), serta filter (*Semua Acara*, *Gratis*, *Berbayar*).
- **Kalender Acara Interaktif:** Tampilan kalender bulanan yang menandai tanggal kegiatan beserta rincian jadwal harian.
- **Rekomendasi Acara:** Menampilkan saran acara yang belum pernah diikuti oleh mahasiswa.
- **Pendaftaran & Pembatalan Acara:** Formulir pendaftaran tervalidasi (NIM, Program Studi/Prodi, Fakultas, No. HP/WhatsApp, anti-duplikasi, dan cek *deadline*) serta menu **Pendaftaran Saya** untuk memantau atau membatalkan pendaftaran.
- **Alur Acara Berbayar & Bukti Transfer:** Mendukung pendaftaran acara berbayar beserta pengunggahan/penyimpanan berkas bukti transfer ke direktori `bukti_tf/`.

### 2. Peran Penyelenggara (`@acara.ac.id`)
- **Dashboard Statistik:** Menampilkan Total Acara, Acara Gratis, dan akumulasi Total Pendaftar.
- **Manajemen Acara (CRUD):** Menambah acara baru, menyunting informasi acara tanpa menghapus data peserta terdaftar, menghapus acara, serta mengunggah gambar poster ke folder lokal.
- **Pantau Daftar Peserta:** Melihat daftar lengkap mahasiswa yang terdaftar pada setiap acara beserta NIM, Program Studi/Prodi, Fakultas, email, nomor HP, status/bukti transfer (untuk acara berbayar), dan waktu pendaftaran.
- **Export JSON:** Mengekspor salinan data seluruh acara ke berkas `.json`.
---

## Struktur Proyek

```text
EventRadar-UNESA/
├── bukti_tf/             # Penyimpanan lokal berkas bukti transfer pendaftaran acara berbayar
├── data/
│   ├── events.json       # Penyimpanan lokal data acara & daftar peserta
│   └── users.json        # Data akun demo
├── models/
│   └── event.py          # Kelas Event (Object-Oriented Programming)
├── posters/              # Direktori penyimpanan lokal gambar poster acara
├── main.py               # Program utama (GUI, logika, validasi, dan navigasi)
├── README.md             # Dokumentasi proyek
└── requirements.txt      # Daftar pustaka eksternal Python
```

---

## Persyaratan Sistem

* **Python 3.8** atau versi lebih baru
* Pustaka eksternal: Pillow (untuk pemrosesan gambar poster dan bukti transfer)
* Pustaka standar Python: `tkinter`, `json`, `os`, `shutil`, `calendar`, `datetime`

---

## Cara Instalasi dan Menjalankan Aplikasi

1. **Clone repository ini** (atau unduh sebagai ZIP lalu ekstrak):
   ```bash
   git clone [https://github.com/AdityaPratama-tech/UAS-PD-26.git](https://github.com/AdityaPratama-tech/UAS-PD-26.git)
   cd UAS-PD-26
   ```

2. **Instal pustaka yang dibutuhkan:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan aplikasi:**
   ```bash
   cd "UAS PEMDAS/UAS PEMDAS"
   python main.py
   ```

---

## Akun Demo Login

Gunakan salah satu akun berikut untuk mencoba aplikasi:

| Peran | Email | Kata Sandi |
| :--- | :--- | :--- |
| **Mahasiswa** | `mahasiswa@mhs.unesa.ac.id` | `12345` |
| **Penyelenggara** | `panitia@acara.ac.id` | `12345` |

> **Tips:** Halaman *Login* juga menyediakan tombol **Demo Mahasiswa** dan **Demo Penyelenggara** untuk pengisian otomatis.
