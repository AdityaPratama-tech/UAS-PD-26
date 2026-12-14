
class Event:
    def __init__(
        self,
        id,
        nama,
        kategori,
        bidang,
        tanggal,
        jam_mulai,
        jam_selesai,
        biaya,
        lokasi,
        deadline,
        deskripsi,
        poster=None,
        rekening=""
    ):
        self.id = id
        self.nama = nama
        self.kategori = kategori
        self.bidang = bidang
        self.tanggal = tanggal
        self.jam_mulai = jam_mulai
        self.jam_selesai = jam_selesai
        self.biaya = biaya
        self.lokasi = lokasi
        self.deadline = deadline
        self.deskripsi = deskripsi

        # Menyimpan lokasi file poster acara dan info tujuan transfer
        self.poster = poster
        self.rekening = rekening

    def tampilkan_detail(self):
        print("Nama Acara:", self.nama)
        print("Kategori:", self.kategori)
        print("Bidang:", self.bidang)
        print("Tanggal:", self.tanggal)
        print("Jam:", self.jam_mulai, "-", self.jam_selesai)
        print("Biaya:", self.biaya)
        print("Lokasi:", self.lokasi)
        print("Deadline:", self.deadline)
        print("Deskripsi:", self.deskripsi)
        print("Poster:", self.poster)
