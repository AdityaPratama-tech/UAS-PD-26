import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from PIL import Image, ImageTk, ImageDraw, ImageOps
from models.event import Event
import json, os, shutil, calendar
from datetime import date, datetime


# ================= 0. PENGATURAN, TEMA MODERN & FUNGSI BANTUAN =================

root = tk.Tk()
root.title("EventRadar — UNESA")
root.geometry("1260x790")
root.minsize(1000, 640)

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
POSTER = os.path.join(BASE, "posters")
BUKTI = os.path.join(BASE, "bukti_tf")
FILE = os.path.join(DATA, "events.json")
os.makedirs(DATA, exist_ok=True)
os.makedirs(POSTER, exist_ok=True)
os.makedirs(BUKTI, exist_ok=True)

# Palet Warna Editorial Modern (Alabaster + Midnight Obsidian + Deep Indigo)
BG_APP = "#F5F7FA"          # Latar utama bersih
SURFACE = "#FFFFFF"         # Permukaan kartu
SURFACE_ALT = "#F8FAFC"     # Permukaan sekunder
SIDEBAR_BG = "#0B1120"      # Midnight Obsidian
SIDEBAR_CARD = "#131C31"    # Kartu profil di sidebar
SIDEBAR_HOVER = "#182238"
SIDEBAR_ACTIVE = "#1E293B"
BORDER = "#E2E8F0"
BORDER_HOVER = "#CBD5E1"
SHADOW = "#E5E9F0"

TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#94A3B8"
TEXT_LIGHT = "#F8FAFC"

ACCENT = "#1E3A8A"          # Deep Indigo elegan
ACCENT_HOVER = "#172554"
ACCENT_SOFT = "#EEF2FF"
ACCENT_LINE = "#3B82F6"

SUCCESS_TEXT = "#15803D"
SUCCESS_SOFT = "#ECFDF5"
SUCCESS_BTN = "#15803D"
SUCCESS_HOVER = "#166534"
WARNING_TEXT = "#B45309"
WARNING_SOFT = "#FEF3C7"
DANGER_TEXT = "#B91C1C"
DANGER_SOFT = "#FEF2F2"
DANGER_BTN = "#991B1B"
DANGER_HOVER = "#7F1D1D"
NEUTRAL_BTN = "#F1F5F9"
NEUTRAL_HOVER = "#E2E8F0"

FONT_FAMILY = "Segoe UI"
LANCZOS = getattr(Image, "Resampling", Image).LANCZOS

root.configure(bg=BG_APP)

# Scrollbar Modern
style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass
style.configure(
    "Modern.Vertical.TScrollbar",
    gripcount=0, background="#CBD5E1", darkcolor="#CBD5E1", lightcolor="#CBD5E1",
    troughcolor=BG_APP, bordercolor=BG_APP, arrowcolor="#64748B", relief="flat", width=9
)
style.map("Modern.Vertical.TScrollbar", background=[("active", "#94A3B8")])

events = []
user = None
konten = None
menu_buttons = {}
active_menu = None
bulan, tahun = date.today().month, date.today().year
dipilih = date.today()
poster_pilihan = None
scroll_canvases = []


# ================= DATA =================

def baca_data():
    global events
    if not os.path.exists(FILE):
        events = []
        return
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        events = []
        for x in data:
            ev = Event(
                x["id"], x["nama"], x["kategori"], x["bidang"],
                x["tanggal"], x["jam_mulai"], x["jam_selesai"],
                x["biaya"], x["lokasi"], x["deadline"],
                x["deskripsi"], x.get("poster"), x.get("rekening", "")
            )
            ev.peserta = x.get("peserta", [])
            events.append(ev)
    except (ValueError, KeyError, TypeError) as e:
        messagebox.showerror("Kesalahan", f"Data tidak dapat dibaca:\n{e}")
        events = []


def serialize_events():
    return [{
        "id": e.id, "nama": e.nama, "kategori": e.kategori, "bidang": e.bidang,
        "tanggal": e.tanggal, "jam_mulai": e.jam_mulai, "jam_selesai": e.jam_selesai,
        "biaya": e.biaya, "rekening": getattr(e, "rekening", ""),
        "lokasi": e.lokasi, "deadline": e.deadline,
        "deskripsi": e.deskripsi, "poster": e.poster,
        "peserta": getattr(e, "peserta", [])
    } for e in events]


def simpan_data():
    data = serialize_events()
    try:
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except OSError as e:
        messagebox.showerror("Kesalahan", f"Gagal menyimpan data:\n{e}")


def export_events(event=None):
    if not user:
        return
    if not events:
        messagebox.showwarning("Export Gagal", "Belum ada data acara untuk di-export.")
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON File", "*.json")],
        initialfile="events_export.json"
    )
    if not path:
        return

    data = serialize_events()

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        messagebox.showinfo("Berhasil", f"Data acara berhasil di-export ke:\n{path}")
    except OSError as err:
        messagebox.showerror("Kesalahan", f"Gagal meng-export data:\n{err}")


# ================= UTILITAS =================

def parse_tgl(teks, fmt=None):
    formats = (fmt,) if fmt else ("%Y-%m-%d", "%d-%m-%Y")
    for f in formats:
        try:
            return datetime.strptime(str(teks).strip(), f).date()
        except (ValueError, TypeError, AttributeError):
            continue
    return None


def format_tgl(teks):
    t = parse_tgl(teks)
    return t.strftime("%d-%m-%Y") if t else (teks or "-")


def format_biaya(nilai):
    try:
        nilai = int(nilai)
        return "Gratis" if nilai == 0 else "Rp" + f"{nilai:,}".replace(",", ".")
    except (ValueError, TypeError):
        return str(nilai)


def acara_berbayar(e):
    try:
        return int(getattr(e, "biaya", 0) or 0) > 0
    except (ValueError, TypeError):
        return False


def info_rekening(e):
    rek = str(getattr(e, "rekening", "") or "").strip()
    return rek if rek else "Hubungi narahubung penyelenggara (rekening belum dicantumkan)"


def data_peserta_saya(e):
    email_user = user["email"].lower() if user else ""
    return next((p for p in getattr(e, "peserta", []) if p.get("email", "").lower() == email_user), None)


def sudah_daftar(e):
    return data_peserta_saya(e) is not None


def status_peserta(e, p):
    """Kembalikan (kode_status, teks_badge, bg, fg) untuk status pembayaran peserta."""
    if not acara_berbayar(e):
        return ("Gratis", "Gratis", SUCCESS_SOFT, SUCCESS_TEXT)
    st = p.get("status_bayar", "")
    if st == "Disetujui":
        return ("Disetujui", "✓ Pembayaran Di-ACC", SUCCESS_SOFT, SUCCESS_TEXT)
    if st == "Ditolak":
        return ("Ditolak", "✕ Bukti TF Ditolak", DANGER_SOFT, DANGER_TEXT)
    if st == "Menunggu Verifikasi" or p.get("bukti_tf"):
        return ("Menunggu Verifikasi", "⏳ Menunggu Verifikasi", WARNING_SOFT, WARNING_TEXT)
    return ("Belum Upload", "Belum Upload Bukti TF", DANGER_SOFT, DANGER_TEXT)


def jumlah_menunggu_tf(e):
    if not acara_berbayar(e):
        return 0
    return sum(1 for p in getattr(e, "peserta", []) if status_peserta(e, p)[0] == "Menunggu Verifikasi")


def simpan_bukti_tf(src_path, event_id, nim):
    ext = os.path.splitext(src_path)[1].lower() or ".png"
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    nama_file = f"bukti_e{event_id}_{nim}_{stamp}{ext}"
    shutil.copy2(src_path, os.path.join(BUKTI, nama_file))
    return os.path.join("bukti_tf", nama_file)


def bersihkan(wadah):
    for w in wadah.winfo_children():
        w.destroy()


def inisial_nama(nama):
    bagian = [b[0].upper() for b in nama.split() if b]
    return "".join(bagian[:2]) if bagian else "U"


# ================= KOMPONEN UI MODERN =================

def label(parent, teks, ukuran=10, warna=TEXT_PRIMARY, tebal=False, wrap=600):
    return tk.Label(
        parent, text=teks, bg=parent["bg"], fg=warna,
        font=(FONT_FAMILY, ukuran, "bold" if tebal else "normal"),
        wraplength=wrap, justify="left"
    )


def buat_kartu(parent, padx=22, pady=18, bg=SURFACE, hover=False):
    outer = tk.Frame(parent, bg=SHADOW, padx=0, pady=0)
    card = tk.Frame(
        outer, bg=bg, padx=padx, pady=pady,
        highlightbackground=BORDER, highlightthickness=1
    )
    card.pack(fill="both", expand=True, pady=(0, 2))
    if hover:
        card.bind("<Enter>", lambda e: card.config(highlightbackground=BORDER_HOVER))
        card.bind("<Leave>", lambda e: card.config(highlightbackground=BORDER))
    return outer, card


def badge(parent, teks, bg=ACCENT_SOFT, fg=ACCENT):
    return tk.Label(
        parent, text=teks, bg=bg, fg=fg,
        font=(FONT_FAMILY, 8, "bold"), padx=9, pady=3
    )


def tombol(parent, teks, fungsi, varian="primary", padx=14, pady=8):
    tema = {
        "primary": (ACCENT, ACCENT_HOVER, TEXT_LIGHT, ACCENT),
        "dark": (SIDEBAR_BG, "#1E293B", TEXT_LIGHT, SIDEBAR_BG),
        "secondary": (NEUTRAL_BTN, NEUTRAL_HOVER, TEXT_PRIMARY, BORDER),
        "outline": (SURFACE, SURFACE_ALT, TEXT_PRIMARY, BORDER),
        "danger": (DANGER_SOFT, "#FEE2E2", DANGER_TEXT, "#FECACA"),
        "danger_solid": (DANGER_BTN, DANGER_HOVER, TEXT_LIGHT, DANGER_BTN),
        "success": (SUCCESS_BTN, SUCCESS_HOVER, TEXT_LIGHT, SUCCESS_BTN),
        "warning": (WARNING_SOFT, "#FDE68A", WARNING_TEXT, "#FCD34D"),
        "light": (SURFACE, "#F1F5F9", TEXT_PRIMARY, SURFACE),
    }
    bg, hover_bg, fg, bd_color = tema.get(varian, tema["primary"])

    btn = tk.Button(
        parent, text=teks, command=fungsi,
        bg=bg, fg=fg, activebackground=hover_bg, activeforeground=fg,
        relief="flat", bd=0, highlightthickness=1, highlightbackground=bd_color,
        font=(FONT_FAMILY, 9, "bold"), cursor="hand2", padx=padx, pady=pady
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=hover_bg))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def input_field(parent, show=None, width=None, bg=SURFACE):
    wrap = tk.Frame(parent, bg=bg, highlightbackground=BORDER, highlightthickness=1)
    opts = {
        "font": (FONT_FAMILY, 10),
        "bg": bg, "fg": TEXT_PRIMARY, "insertbackground": TEXT_PRIMARY,
        "relief": "flat", "bd": 0
    }
    if show:
        opts["show"] = show
    if width:
        opts["width"] = width

    ent = tk.Entry(wrap, **opts)
    ent.pack(fill="x", padx=12, pady=9)
    ent.bind("<FocusIn>", lambda e: wrap.config(highlightbackground=ACCENT, highlightthickness=1))
    ent.bind("<FocusOut>", lambda e: wrap.config(highlightbackground=BORDER, highlightthickness=1))
    return wrap, ent


def judul(teks, keterangan="", aksi_kanan=None):
    header = tk.Frame(konten, bg=BG_APP)
    header.pack(fill="x", padx=34, pady=(26, 18))

    kiri = tk.Frame(header, bg=BG_APP)
    kiri.pack(side="left", fill="x", expand=True)
    label(kiri, teks, 20, TEXT_PRIMARY, True).pack(anchor="w")
    if keterangan:
        label(kiri, keterangan, 10, TEXT_SECONDARY).pack(anchor="w", pady=(3, 0))

    if aksi_kanan:
        kanan = tk.Frame(header, bg=BG_APP)
        kanan.pack(side="right", anchor="e")
        aksi_kanan(kanan)


def buat_poster_rounded(path, ukuran=(150, 100), radius=10):
    img = Image.open(path).convert("RGBA")
    img = ImageOps.fit(img, ukuran, method=LANCZOS)

    mask = Image.new("L", ukuran, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, ukuran[0], ukuran[1]), radius=radius, fill=255)

    hasil = Image.new("RGBA", ukuran, (255, 255, 255, 0))
    hasil.paste(img, (0, 0), mask)
    return ImageTk.PhotoImage(hasil)


def gambar(parent, path, ukuran=(156, 104), radius=10, bg=SURFACE):
    if path and not os.path.isabs(path):
        path = os.path.join(BASE, path)

    if path and os.path.exists(path):
        try:
            foto = buat_poster_rounded(path, ukuran, radius)
            w = tk.Label(parent, image=foto, bg=bg, bd=0)
            w.image = foto
            w.pack()
            return
        except Exception:
            pass

    frame = tk.Frame(
        parent, bg="#F1F5F9", width=ukuran[0], height=ukuran[1],
        highlightbackground=BORDER, highlightthickness=1
    )
    frame.pack_propagate(False)
    frame.pack()
    tk.Label(
        frame, text="Tanpa Poster", bg="#F1F5F9", fg=TEXT_MUTED,
        font=(FONT_FAMILY, 8)
    ).place(relx=0.5, rely=0.5, anchor="center")


def tampil_gambar_contain(parent, path, ukuran=(420, 380), bg=SURFACE):
    """Menampilkan gambar utuh tanpa terpotong (proporsional) untuk bukti transfer."""
    full_path = os.path.join(BASE, path) if (path and not os.path.isabs(path)) else path
    if full_path and os.path.exists(full_path):
        try:
            img = Image.open(full_path).convert("RGBA")
            img = ImageOps.contain(img, ukuran, method=LANCZOS)
            foto = ImageTk.PhotoImage(img)
            w = tk.Label(parent, image=foto, bg=bg, bd=0)
            w.image = foto
            w.pack()
            return True
        except Exception:
            pass
    frame = tk.Frame(
        parent, bg="#F1F5F9", width=ukuran[0], height=180,
        highlightbackground=BORDER, highlightthickness=1
    )
    frame.pack_propagate(False)
    frame.pack()
    tk.Label(
        frame, text="File bukti transfer tidak ditemukan / tidak dapat dibuka.",
        bg="#F1F5F9", fg=DANGER_TEXT, font=(FONT_FAMILY, 9)
    ).place(relx=0.5, rely=0.5, anchor="center")
    return False


def avatar_lingkaran(parent, teks, ukuran=38, bg_parent=SIDEBAR_CARD, fill=ACCENT):
    c = tk.Canvas(parent, width=ukuran, height=ukuran, bg=bg_parent, highlightthickness=0)
    c.create_oval(2, 2, ukuran - 2, ukuran - 2, fill=fill, outline="")
    c.create_text(ukuran / 2, ukuran / 2, text=teks, fill=TEXT_LIGHT, font=(FONT_FAMILY, 10, "bold"))
    return c


# ================= SCROLL MOUSE & KEYBOARD LAPTOP =================

def _cari_canvas_scroll(widget=None):
    scroll_canvases[:] = [c for c in scroll_canvases if c.winfo_exists()]
    if not scroll_canvases:
        return None

    top = root
    if widget is not None and hasattr(widget, "winfo_toplevel"):
        try:
            if widget.winfo_exists():
                top = widget.winfo_toplevel()
        except tk.TclError:
            pass

    cur = widget
    while cur is not None and hasattr(cur, "master"):
        if cur in scroll_canvases and cur.winfo_ismapped():
            return cur
        if cur == top:
            break
        cur = cur.master

    for c in reversed(scroll_canvases):
        if c.winfo_toplevel() == top and c.winfo_ismapped():
            return c

    for c in reversed(scroll_canvases):
        if c.winfo_ismapped():
            return c
    return None


def _bisa_scroll(canvas):
    bbox = canvas.bbox("all")
    if not bbox:
        return False
    canvas.configure(scrollregion=bbox)
    return (bbox[3] - bbox[1]) > canvas.winfo_height()


def _proses_scroll_mouse(event):
    if isinstance(event.widget, tk.Text):
        first, last = event.widget.yview()
        if (getattr(event, "delta", 0) > 0 and first > 0.0) or (getattr(event, "delta", 0) < 0 and last < 1.0):
            return

    canvas = _cari_canvas_scroll(event.widget)
    if canvas is None or not _bisa_scroll(canvas):
        return

    if getattr(event, "num", None) == 4:
        canvas.yview_scroll(-3, "units")
        return
    if getattr(event, "num", None) == 5:
        canvas.yview_scroll(3, "units")
        return

    delta = getattr(event, "delta", 0)
    if not delta:
        return

    langkah = -1 if delta > 0 else 1
    if abs(delta) >= 120:
        langkah = int(-delta / 40)
    canvas.yview_scroll(langkah, "units")


def _proses_scroll_keyboard(event):
    if isinstance(event.widget, tk.Text):
        return
    if isinstance(event.widget, tk.Entry) and event.keysym in ("Home", "End", "KP_Home", "KP_End"):
        return

    canvas = _cari_canvas_scroll(event.widget)
    if canvas is None or not _bisa_scroll(canvas):
        return

    k = event.keysym
    if k in ("Up", "KP_Up"):
        canvas.yview_scroll(-3, "units")
    elif k in ("Down", "KP_Down"):
        canvas.yview_scroll(3, "units")
    elif k in ("Prior", "KP_Prior"):      # Page Up (Fn + Up di laptop)
        canvas.yview_scroll(-1, "pages")
    elif k in ("Next", "KP_Next"):        # Page Down (Fn + Down di laptop)
        canvas.yview_scroll(1, "pages")
    elif k in ("Home", "KP_Home"):
        canvas.yview_moveto(0.0)
    elif k in ("End", "KP_End"):
        canvas.yview_moveto(1.0)
    else:
        return
    return "break"


root.bind_all("<MouseWheel>", _proses_scroll_mouse, add="+")
root.bind_all("<Button-4>", _proses_scroll_mouse, add="+")
root.bind_all("<Button-5>", _proses_scroll_mouse, add="+")
for _tombol_scroll in (
    "<Up>", "<Down>", "<Prior>", "<Next>", "<Home>", "<End>",
    "<KP_Up>", "<KP_Down>", "<KP_Prior>", "<KP_Next>", "<KP_Home>", "<KP_End>"
):
    root.bind_all(_tombol_scroll, _proses_scroll_keyboard, add="+")


def buat_scroll(parent, bg=BG_APP):
    canvas = tk.Canvas(parent, bg=bg, highlightthickness=0, yscrollincrement=20, takefocus=True)
    scroll = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview, style="Modern.Vertical.TScrollbar")
    isi = tk.Frame(canvas, bg=bg)
    win_id = canvas.create_window((0, 0), window=isi, anchor="nw")
    isi.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))
    canvas.bind("<Button-1>", lambda e: canvas.focus_set(), add="+")
    canvas.configure(yscrollcommand=scroll.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    scroll_canvases.append(canvas)
    canvas.after(50, lambda: canvas.focus_set() if canvas.winfo_exists() else None)
    return canvas, isi


def ikat_enter(widget, fungsi):
    widget.bind("<Return>", fungsi)
    widget.bind("<KP_Enter>", fungsi)


# ================= 1. LOGIN (SPLIT-SCREEN EDITORIAL) =================

def login():
    bersihkan(root)
    root.configure(bg=SURFACE)

    container = tk.Frame(root, bg=SURFACE)
    container.pack(fill="both", expand=True)

    # Panel Kiri — Editorial Gelap Elegan
    kiri = tk.Frame(container, bg=SIDEBAR_BG, width=480)
    kiri.pack(side="left", fill="y")
    kiri.pack_propagate(False)

    deco = tk.Canvas(kiri, height=130, bg=SIDEBAR_BG, highlightthickness=0)
    deco.pack(fill="x")
    deco.create_oval(-60, -80, 220, 180, outline="#1E293B", width=2)
    deco.create_oval(20, -40, 280, 200, outline="#172554", width=1)
    deco.create_line(44, 92, 92, 92, fill=ACCENT_LINE, width=3)

    brand_wrap = tk.Frame(kiri, bg=SIDEBAR_BG, padx=44)
    brand_wrap.pack(fill="both", expand=True)

    tk.Label(brand_wrap, text="EVENTRADAR", bg=SIDEBAR_BG, fg=ACCENT_LINE,
             font=(FONT_FAMILY, 9, "bold")).pack(anchor="w")
    tk.Label(brand_wrap, text="Pusat Informasi\nAcara Kampus UNESA", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 24, "bold"), justify="left").pack(anchor="w", pady=(8, 14))
    tk.Label(
        brand_wrap,
        text="Temukan seminar, workshop, kompetisi, serta kelola pendaftaran kegiatan mahasiswa dalam satu ruang kerja yang rapi.",
        bg=SIDEBAR_BG, fg="#94A3B8", font=(FONT_FAMILY, 10),
        wraplength=370, justify="left"
    ).pack(anchor="w")

    stat_box = tk.Frame(brand_wrap, bg=SIDEBAR_CARD, padx=18, pady=16,
                        highlightbackground="#1E293B", highlightthickness=1)
    stat_box.pack(fill="x", pady=(36, 0))

    tk.Label(stat_box, text=f"{len(events)} Acara Terdaftar di Sistem", bg=SIDEBAR_CARD, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 11, "bold")).pack(anchor="w")
    tk.Label(stat_box, text="Terintegrasi untuk Mahasiswa & Penyelenggara UNESA",
             bg=SIDEBAR_CARD, fg="#94A3B8", font=(FONT_FAMILY, 8)).pack(anchor="w", pady=(3, 0))

    tk.Label(kiri, text="Universitas Negeri Surabaya  •  Desktop Portal",
             bg=SIDEBAR_BG, fg="#475569", font=(FONT_FAMILY, 8)).pack(side="bottom", anchor="w", padx=44, pady=24)

    # Panel Kanan — Form Login Bersih
    kanan = tk.Frame(container, bg=SURFACE)
    kanan.pack(side="right", fill="both", expand=True)

    box = tk.Frame(kanan, bg=SURFACE, width=390)
    box.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(box, text="Selamat Datang", bg=SURFACE, fg=TEXT_PRIMARY,
             font=(FONT_FAMILY, 22, "bold")).pack(anchor="w")
    label(box, "Masuk menggunakan email institusi untuk melanjutkan.", 10, TEXT_SECONDARY).pack(anchor="w", pady=(4, 28))

    label(box, "Email Institusi", 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(0, 6))
    w_email, email = input_field(box, width=38)
    w_email.pack(fill="x", pady=(0, 16))

    label(box, "Kata Sandi", 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(0, 6))
    w_sandi, sandi = input_field(box, show="•", width=38)
    w_sandi.pack(fill="x", pady=(0, 22))

    def proses_login(event=None):
        global user
        e, p = email.get().strip().lower(), sandi.get().strip()
        if not e or not p:
            messagebox.showwarning("Peringatan", "Email dan kata sandi wajib diisi.")
            return
        if p != "12345":
            messagebox.showerror("Login Gagal", "Kata sandi salah.")
            return

        if e.endswith("@mhs.unesa.ac.id"):
            role = "mahasiswa"
        elif e.endswith("@acara.ac.id"):
            role = "penyelenggara"
        else:
            messagebox.showerror(
                "Login Gagal",
                "Gunakan domain email yang valid:\n"
                "• Mahasiswa: nama@mhs.unesa.ac.id\n"
                "• Penyelenggara: nama@acara.ac.id"
            )
            return

        nama = e.split("@")[0].replace(".", " ").replace("_", " ").title()
        user = {"nama": nama, "email": e, "role": role}
        halaman_utama()

    ikat_enter(email, proses_login)
    ikat_enter(sandi, proses_login)

    tombol(box, "Masuk ke Aplikasi", proses_login, varian="primary", pady=11).pack(fill="x")

    sep = tk.Frame(box, bg=SURFACE)
    sep.pack(fill="x", pady=(26, 12))
    tk.Frame(sep, bg=BORDER, height=1).pack(side="left", fill="x", expand=True)
    tk.Label(sep, text="  AKSES CEPAT DEMO  ", bg=SURFACE, fg=TEXT_MUTED,
             font=(FONT_FAMILY, 8, "bold")).pack(side="left")
    tk.Frame(sep, bg=BORDER, height=1).pack(side="left", fill="x", expand=True)

    def isi_demo(em):
        email.delete(0, "end")
        email.insert(0, em)
        sandi.delete(0, "end")
        sandi.insert(0, "12345")

    demo_row = tk.Frame(box, bg=SURFACE)
    demo_row.pack(fill="x")
    tombol(demo_row, "Demo Mahasiswa", lambda: isi_demo("mahasiswa@mhs.unesa.ac.id"),
           varian="outline", pady=8).pack(side="left", fill="x", expand=True, padx=(0, 6))
    tombol(demo_row, "Demo Penyelenggara", lambda: isi_demo("panitia@acara.ac.id"),
           varian="outline", pady=8).pack(side="left", fill="x", expand=True)

    email.focus_set()


# ================= 2. HALAMAN UTAMA & NAVIGASI =================

def set_active_menu(nama_menu):
    global active_menu
    active_menu = nama_menu
    for key, (wrap, bar, btn) in menu_buttons.items():
        if key == nama_menu:
            wrap.config(bg=SIDEBAR_ACTIVE)
            bar.config(bg=ACCENT_LINE)
            btn.config(bg=SIDEBAR_ACTIVE, fg=TEXT_LIGHT, font=(FONT_FAMILY, 10, "bold"))
        else:
            wrap.config(bg=SIDEBAR_BG)
            bar.config(bg=SIDEBAR_BG)
            btn.config(bg=SIDEBAR_BG, fg="#94A3B8", font=(FONT_FAMILY, 10, "normal"))


def halaman_utama():
    global konten, menu_buttons
    bersihkan(root)
    root.configure(bg=BG_APP)
    menu_buttons = {}

    sidebar = tk.Frame(root, bg=SIDEBAR_BG, width=256)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=SIDEBAR_BG, padx=22, pady=24)
    brand.pack(fill="x")
    tk.Label(brand, text="EventRadar", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 17, "bold")).pack(anchor="w")
    tk.Label(brand, text="UNESA Campus Hub", bg=SIDEBAR_BG, fg="#64748B",
             font=(FONT_FAMILY, 8)).pack(anchor="w", pady=(1, 0))

    profil = tk.Frame(sidebar, bg=SIDEBAR_CARD, padx=14, pady=12,
                      highlightbackground="#1E293B", highlightthickness=1)
    profil.pack(fill="x", padx=16, pady=(0, 22))

    avatar_lingkaran(profil, inisial_nama(user["nama"]), ukuran=36).pack(side="left", padx=(0, 12))
    p_info = tk.Frame(profil, bg=SIDEBAR_CARD)
    p_info.pack(side="left", fill="x", expand=True)
    tk.Label(p_info, text=user["nama"], bg=SIDEBAR_CARD, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 10, "bold"), anchor="w").pack(fill="x")
    tk.Label(p_info, text=user["role"].title(), bg=SIDEBAR_CARD, fg="#93C5FD",
             font=(FONT_FAMILY, 8), anchor="w").pack(fill="x")

    tk.Label(sidebar, text="NAVIGASI", bg=SIDEBAR_BG, fg="#475569",
             font=(FONT_FAMILY, 8, "bold")).pack(anchor="w", padx=24, pady=(0, 8))

    def menu(key, ikon, teks, fungsi):
        wrap = tk.Frame(sidebar, bg=SIDEBAR_BG)
        wrap.pack(fill="x", padx=14, pady=2)

        bar = tk.Frame(wrap, bg=SIDEBAR_BG, width=3)
        bar.pack(side="left", fill="y")

        def klik():
            set_active_menu(key)
            fungsi()

        btn = tk.Button(
            wrap, text=f"  {ikon}   {teks}", command=klik, bg=SIDEBAR_BG, fg="#94A3B8",
            activebackground=SIDEBAR_HOVER, activeforeground=TEXT_LIGHT,
            relief="flat", bd=0, anchor="w", padx=12, pady=11,
            font=(FONT_FAMILY, 10), cursor="hand2"
        )
        btn.pack(side="left", fill="x", expand=True)

        def on_enter(e):
            if active_menu != key:
                wrap.config(bg=SIDEBAR_HOVER)
                btn.config(bg=SIDEBAR_HOVER, fg=TEXT_LIGHT)

        def on_leave(e):
            if active_menu != key:
                wrap.config(bg=SIDEBAR_BG)
                btn.config(bg=SIDEBAR_BG, fg="#94A3B8")

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        menu_buttons[key] = (wrap, bar, btn)

    menu("dashboard", "⊞", "Dashboard", dashboard)
    menu("jelajahi", "◎", "Jelajahi Acara", daftar_acara)
    menu("kalender", "▦", "Kalender Acara", kalender)
    if user["role"] == "mahasiswa":
        menu("rekomendasi", "✦", "Rekomendasi", rekomendasi)
        menu("pendaftaran", "✓", "Pendaftaran Saya", pendaftaran)

    tk.Frame(sidebar, bg=SIDEBAR_BG).pack(fill="both", expand=True)
    tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=18, pady=8)

    bawah = tk.Frame(sidebar, bg=SIDEBAR_BG, padx=16, pady=14)
    bawah.pack(fill="x")
    btn_out = tk.Button(
        bawah, text="⎋   Keluar Akun", command=logout,
        bg=SIDEBAR_CARD, fg="#FCA5A5", activebackground="#1E293B", activeforeground="#FECACA",
        relief="flat", bd=0, pady=10, font=(FONT_FAMILY, 9, "bold"), cursor="hand2"
    )
    btn_out.pack(fill="x")

    area = tk.Frame(root, bg=BG_APP)
    area.pack(side="right", fill="both", expand=True)

    topbar = tk.Frame(area, bg=SURFACE, height=58, highlightbackground=BORDER, highlightthickness=1)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)

    tk.Label(
        topbar, text="Sistem Informasi Acara Kampus  •  Universitas Negeri Surabaya",
        bg=SURFACE, fg=TEXT_SECONDARY, font=(FONT_FAMILY, 9), anchor="w"
    ).pack(side="left", padx=34)

    pill_tgl = tk.Label(
        topbar, text=date.today().strftime("%d %B %Y"),
        bg=SURFACE_ALT, fg=TEXT_SECONDARY, font=(FONT_FAMILY, 8, "bold"),
        padx=12, pady=5, highlightbackground=BORDER, highlightthickness=1
    )
    pill_tgl.pack(side="right", padx=34)

    konten = tk.Frame(area, bg=BG_APP)
    konten.pack(fill="both", expand=True)

    set_active_menu("dashboard")
    dashboard()


# ================= 3. DASHBOARD =================

def dashboard():
    bersihkan(konten)
    set_active_menu("dashboard")

    area = tk.Frame(konten, bg=BG_APP)
    area.pack(fill="both", expand=True)
    _, isi = buat_scroll(area, BG_APP)

    pad = tk.Frame(isi, bg=BG_APP, padx=34, pady=24)
    pad.pack(fill="both", expand=True)

    # Hero Banner Gelap Elegan
    hero = tk.Frame(pad, bg=SIDEBAR_BG, padx=28, pady=24)
    hero.pack(fill="x", pady=(0, 22))

    hero_kiri = tk.Frame(hero, bg=SIDEBAR_BG)
    hero_kiri.pack(side="left", fill="x", expand=True)
    tk.Label(hero_kiri, text="RINGKASAN AKTIVITAS", bg=SIDEBAR_BG, fg=ACCENT_LINE,
             font=(FONT_FAMILY, 8, "bold")).pack(anchor="w")
    tk.Label(hero_kiri, text=f"Selamat datang kembali, {user['nama']}", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 19, "bold")).pack(anchor="w", pady=(4, 4))
    sub_hero = (
        "Pantau jadwal kegiatan kampus terbaru dan kelola pendaftaran Anda."
        if user["role"] == "mahasiswa"
        else "Kelola publikasi acara kampus, poster kegiatan, serta pantau peserta terdaftar."
    )
    tk.Label(hero_kiri, text=sub_hero, bg=SIDEBAR_BG, fg="#94A3B8",
             font=(FONT_FAMILY, 10)).pack(anchor="w")

    hero_kanan = tk.Frame(hero, bg=SIDEBAR_BG)
    hero_kanan.pack(side="right", anchor="center")
    if user["role"] == "penyelenggara":
        tombol(hero_kanan, "Export JSON", export_events, varian="dark", pady=9).pack(side="left", padx=(0, 8))
        tombol(hero_kanan, "+ Tambah Acara", lambda: form_acara(), varian="light", pady=9).pack(side="left")
    else:
        tombol(hero_kanan, "Jelajahi Acara →", daftar_acara, varian="light", pady=9).pack(side="left")

    # 3 Kartu Statistik dengan Aksen Garis Atas
    total = len(events)
    gratis = sum(str(e.biaya) == "0" for e in events)
    if user["role"] == "mahasiswa":
        stat_ketiga = ("Acara Diikuti", sum(sudah_daftar(e) for e in events), "Pendaftaran aktif Anda", ACCENT_LINE)
    else:
        stat_ketiga = ("Total Pendaftar", sum(len(getattr(e, "peserta", [])) for e in events), "Akumulasi seluruh acara", ACCENT_LINE)

    baris = tk.Frame(pad, bg=BG_APP)
    baris.pack(fill="x", pady=(0, 26))

    stats = [
        ("Total Acara", total, "Tersedia di sistem", SIDEBAR_BG),
        ("Acara Gratis", gratis, "Tanpa biaya pendaftaran", SUCCESS_TEXT),
        stat_ketiga
    ]
    for idx, (nama, angka, sub, strip_color) in enumerate(stats):
        outer, card = buat_kartu(baris, padx=0, pady=0, hover=True)
        outer.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 8, 0 if idx == 2 else 8))
        tk.Frame(card, bg=strip_color, height=3).pack(fill="x")
        body = tk.Frame(card, bg=SURFACE, padx=22, pady=16)
        body.pack(fill="both", expand=True)
        label(body, nama, 9, TEXT_SECONDARY, True).pack(anchor="w")
        label(body, str(angka), 26, TEXT_PRIMARY, True).pack(anchor="w", pady=(4, 2))
        label(body, sub, 8, TEXT_MUTED).pack(anchor="w")

    # Daftar Acara Mendatang
    sec_hdr = tk.Frame(pad, bg=BG_APP)
    sec_hdr.pack(fill="x", pady=(0, 12))
    label(sec_hdr, "Acara Mendatang", 13, TEXT_PRIMARY, True).pack(side="left")
    label(sec_hdr, "5 jadwal terdekat", 9, TEXT_MUTED).pack(side="left", padx=(10, 0), pady=(3, 0))

    mendatang = sorted(
        [(parse_tgl(e.tanggal), e) for e in events if parse_tgl(e.tanggal) and parse_tgl(e.tanggal) >= date.today()],
        key=lambda x: x[0]
    )

    if not mendatang:
        outer, empty = buat_kartu(pad, padx=24, pady=24)
        outer.pack(fill="x")
        label(empty, "Belum ada acara mendatang yang terjadwal.", 10, TEXT_MUTED).pack(anchor="w")
        return

    for tgl, e in mendatang[:5]:
        outer, card = buat_kartu(pad, padx=20, pady=14, hover=True)
        outer.pack(fill="x", pady=5)

        tgl_box = tk.Frame(card, bg=ACCENT_SOFT, width=54, height=52)
        tgl_box.pack_propagate(False)
        tgl_box.pack(side="left", padx=(0, 16))
        tk.Label(tgl_box, text=tgl.strftime("%d"), bg=ACCENT_SOFT, fg=ACCENT,
                 font=(FONT_FAMILY, 14, "bold")).pack(pady=(5, 0))
        tk.Label(tgl_box, text=tgl.strftime("%b").upper(), bg=ACCENT_SOFT, fg=ACCENT,
                 font=(FONT_FAMILY, 7, "bold")).pack()

        kiri = tk.Frame(card, bg=SURFACE)
        kiri.pack(side="left", fill="both", expand=True)
        label(kiri, e.nama, 11, TEXT_PRIMARY, True).pack(anchor="w")
        label(kiri, f"{e.jam_mulai}–{e.jam_selesai}  •  {e.lokasi}  •  {format_biaya(e.biaya)}", 9, TEXT_SECONDARY).pack(anchor="w", pady=(3, 0))

        kanan = tk.Frame(card, bg=SURFACE)
        kanan.pack(side="right")
        if user["role"] == "penyelenggara":
            pending = jumlah_menunggu_tf(e)
            if pending:
                badge(kanan, f"⏳ {pending} Cek TF", bg=WARNING_SOFT, fg=WARNING_TEXT).pack(side="left", padx=(0, 6))
            badge(kanan, f"{len(getattr(e, 'peserta', []))} Peserta", bg=ACCENT_SOFT, fg=ACCENT).pack(side="left", padx=(0, 10))
        elif sudah_daftar(e):
            _, st_teks, st_bg, st_fg = status_peserta(e, data_peserta_saya(e))
            badge_teks = "✓ Terdaftar" if not acara_berbayar(e) else st_teks
            badge(kanan, badge_teks, bg=st_bg, fg=st_fg).pack(side="left", padx=(0, 10))
        tombol(kanan, "Detail", lambda x=e: detail(x, dashboard), varian="outline", padx=14, pady=6).pack(side="left")


# ================= 4. JELAJAHI ACARA =================

def daftar_acara():
    bersihkan(konten)
    set_active_menu("jelajahi")

    def aksi_header(parent):
        if user["role"] == "penyelenggara":
            tombol(parent, "Export JSON", export_events, varian="outline").pack(side="left", padx=(0, 8))
            tombol(parent, "+ Tambah Acara", lambda: form_acara(), varian="primary").pack(side="left")

    judul("Jelajahi Acara", "Temukan kegiatan akademik, seminar, maupun kompetisi di lingkungan UNESA.", aksi_kanan=aksi_header)

    bar = tk.Frame(konten, bg=BG_APP)
    bar.pack(fill="x", padx=34, pady=(0, 12))

    w_cari, cari = input_field(bar)
    w_cari.pack(side="left", fill="x", expand=True)

    filter_aktif = {"nilai": "semua"}
    pill_btns = {}

    filter_bar = tk.Frame(konten, bg=BG_APP)
    filter_bar.pack(fill="x", padx=34, pady=(0, 14))
    label(filter_bar, "Filter:", 9, TEXT_MUTED, True).pack(side="left", padx=(0, 10))

    area = tk.Frame(konten, bg=BG_APP)
    area.pack(fill="both", expand=True, padx=34, pady=(0, 20))

    def set_filter(val):
        filter_aktif["nilai"] = val
        for k, b in pill_btns.items():
            if k == val:
                b.config(bg=SIDEBAR_BG, fg=TEXT_LIGHT, highlightbackground=SIDEBAR_BG)
            else:
                b.config(bg=SURFACE, fg=TEXT_SECONDARY, highlightbackground=BORDER)
        tampilkan()

    for key, teks in [("semua", "Semua Acara"), ("gratis", "Gratis"), ("berbayar", "Berbayar")]:
        b = tk.Button(
            filter_bar, text=teks, command=lambda v=key: set_filter(v),
            bg=SIDEBAR_BG if key == "semua" else SURFACE,
            fg=TEXT_LIGHT if key == "semua" else TEXT_SECONDARY,
            activebackground=SIDEBAR_BG, activeforeground=TEXT_LIGHT,
            relief="flat", bd=0, highlightthickness=1,
            highlightbackground=SIDEBAR_BG if key == "semua" else BORDER,
            font=(FONT_FAMILY, 8, "bold"), cursor="hand2", padx=12, pady=5
        )
        b.pack(side="left", padx=(0, 6))
        pill_btns[key] = b

    def tampilkan(event=None):
        bersihkan(area)
        kata = cari.get().lower().strip()
        mode = filter_aktif["nilai"]

        hasil = []
        for e in events:
            cocok_kata = any(kata in str(getattr(e, k, "")).lower() for k in ("nama", "lokasi", "kategori", "bidang"))
            is_gratis = str(e.biaya) == "0"
            cocok_filter = (mode == "semua") or (mode == "gratis" and is_gratis) or (mode == "berbayar" and not is_gratis)
            if cocok_kata and cocok_filter:
                hasil.append(e)

        if not hasil:
            outer, empty = buat_kartu(area, padx=24, pady=28)
            outer.pack(fill="x")
            label(empty, "Tidak ada acara yang sesuai dengan pencarian atau filter Anda.", 10, TEXT_MUTED).pack(anchor="w")
            return

        _, isi = buat_scroll(area, BG_APP)
        for e in hasil:
            outer, box = buat_kartu(isi, padx=20, pady=18, hover=True)
            outer.pack(fill="x", pady=6)

            kol_img = tk.Frame(box, bg=SURFACE)
            kol_img.pack(side="left", padx=(0, 20), anchor="n")
            gambar(kol_img, e.poster, (156, 104), radius=10)

            tengah = tk.Frame(box, bg=SURFACE)
            tengah.pack(side="left", fill="both", expand=True)

            jml = len(getattr(e, "peserta", []))
            tag_row = tk.Frame(tengah, bg=SURFACE)
            tag_row.pack(anchor="w", pady=(0, 7))
            badge(tag_row, e.kategori, bg=ACCENT_SOFT, fg=ACCENT).pack(side="left", padx=(0, 6))
            badge(tag_row, e.bidang, bg=NEUTRAL_BTN, fg=TEXT_SECONDARY).pack(side="left", padx=(0, 6))
            if str(e.biaya) == "0":
                badge(tag_row, "Gratis", bg=SUCCESS_SOFT, fg=SUCCESS_TEXT).pack(side="left")
            else:
                badge(tag_row, format_biaya(e.biaya), bg=NEUTRAL_BTN, fg=TEXT_PRIMARY).pack(side="left")

            label(tengah, e.nama, 12, TEXT_PRIMARY, True).pack(anchor="w")
            label(tengah, f"{format_tgl(e.tanggal)}  •  {e.jam_mulai}–{e.jam_selesai}  •  Deadline {format_tgl(e.deadline)}", 9, TEXT_SECONDARY).pack(anchor="w", pady=(4, 2))
            label(tengah, f"{e.lokasi}  •  {jml} Pendaftar", 9, TEXT_MUTED).pack(anchor="w")

            kanan = tk.Frame(box, bg=SURFACE, width=152)
            kanan.pack(side="right", padx=(16, 0), anchor="n")

            tombol(kanan, "Detail", lambda x=e: detail(x, tampilkan), varian="outline", pady=6).pack(fill="x", pady=(0, 6))

            if user["role"] == "mahasiswa":
                if sudah_daftar(e):
                    tombol(kanan, "Batalkan Daftar", lambda x=e: batalkan_pendaftaran(x, tampilkan), varian="danger", pady=6).pack(fill="x")
                else:
                    tombol(kanan, "Daftar Acara", lambda x=e: form_daftar(x, tampilkan), varian="primary", pady=6).pack(fill="x")
            else:
                pending = jumlah_menunggu_tf(e)
                teks_peserta = f"Peserta ({jml}) • {pending} Cek TF" if pending else f"Peserta ({jml})"
                varian_peserta = "warning" if pending else "secondary"
                tombol(kanan, teks_peserta, lambda x=e: lihat_peserta(x, tampilkan), varian=varian_peserta, pady=6).pack(fill="x", pady=(0, 6))
                row_ed = tk.Frame(kanan, bg=SURFACE)
                row_ed.pack(fill="x")
                tombol(row_ed, "Edit", lambda x=e: form_acara(x), varian="outline", padx=8, pady=5).pack(side="left", fill="x", expand=True, padx=(0, 4))
                tombol(row_ed, "Hapus", lambda x=e: hapus(x), varian="danger", padx=8, pady=5).pack(side="left", fill="x", expand=True)

    cari.bind("<KeyRelease>", tampilkan)
    ikat_enter(cari, tampilkan)
    tombol(bar, "Cari", tampilkan, varian="primary", padx=20, pady=8).pack(side="left", padx=(8, 0))
    tampilkan()


# ================= 5. KALENDER ACARA =================

def kalender():
    bersihkan(konten)
    set_active_menu("kalender")
    judul("Kalender Acara", "Pilih tanggal pada kalender untuk melihat rincian jadwal kegiatan.")

    bagian = tk.Frame(konten, bg=BG_APP)
    bagian.pack(fill="both", expand=True, padx=34, pady=(0, 24))

    outer_kiri, kiri = buat_kartu(bagian, padx=22, pady=18)
    outer_kiri.pack(side="left", fill="both", expand=True, padx=(0, 14))

    outer_kanan, kanan = buat_kartu(bagian, padx=20, pady=18)
    outer_kanan.configure(width=300)
    outer_kanan.pack(side="right", fill="y")
    outer_kanan.pack_propagate(False)

    navigasi = tk.Frame(kiri, bg=SURFACE)
    navigasi.pack(fill="x", pady=(0, 16))

    judul_bulan = tk.Label(navigasi, bg=SURFACE, fg=TEXT_PRIMARY, font=(FONT_FAMILY, 13, "bold"))
    judul_bulan.pack(side="left")

    nav_btns = tk.Frame(navigasi, bg=SURFACE)
    nav_btns.pack(side="right")

    tabel = tk.Frame(kiri, bg=SURFACE)
    tabel.pack(fill="both", expand=True)

    def acara_tanggal(tgl):
        return [e for e in events if parse_tgl(e.tanggal) == tgl]

    def pilih_tanggal(tgl):
        global dipilih
        dipilih = tgl
        gambar_kalender()
        bersihkan(kanan)

        label(kanan, "JADWAL TERPILIH", 8, TEXT_MUTED, True).pack(anchor="w")
        label(kanan, tgl.strftime("%d %B %Y"), 13, TEXT_PRIMARY, True).pack(anchor="w", pady=(2, 12))
        tk.Frame(kanan, bg=BORDER, height=1).pack(fill="x", pady=(0, 12))

        hasil = acara_tanggal(tgl)
        if not hasil:
            label(kanan, "Tidak ada acara pada tanggal ini.", 9, TEXT_MUTED).pack(anchor="w", pady=6)
            return

        _, isi_k = buat_scroll(kanan, SURFACE)
        for e in hasil:
            item = tk.Frame(isi_k, bg=SURFACE_ALT, padx=14, pady=12, highlightbackground=BORDER, highlightthickness=1)
            item.pack(fill="x", pady=5)
            label(item, e.nama, 10, TEXT_PRIMARY, True, wrap=225).pack(anchor="w")
            label(item, f"{e.jam_mulai}–{e.jam_selesai}  •  {e.lokasi}", 8, TEXT_SECONDARY, wrap=225).pack(anchor="w", pady=(3, 10))
            tombol(item, "Lihat Detail", lambda x=e: detail(x, lambda: pilih_tanggal(tgl)), varian="outline", pady=5).pack(fill="x")

    def gambar_kalender():
        bersihkan(tabel)
        judul_bulan.config(text=f"{calendar.month_name[bulan]} {tahun}")
        for i, h in enumerate(["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]):
            tk.Label(tabel, text=h, bg=SURFACE, fg=TEXT_MUTED, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=i, sticky="nsew", pady=(0, 8))
            tabel.grid_columnconfigure(i, weight=1)
        for i in range(1, 7):
            tabel.grid_rowconfigure(i, weight=1)

        for baris, minggu in enumerate(calendar.monthcalendar(tahun, bulan), 1):
            for kolom, nomor in enumerate(minggu):
                if not nomor:
                    continue
                tgl = date(tahun, bulan, nomor)
                hasil = acara_tanggal(tgl)
                teks = str(nomor) + (f"\n• {len(hasil)} acara" if hasil else "")

                if tgl == dipilih:
                    bg_btn, fg_btn, bd_btn = SIDEBAR_BG, TEXT_LIGHT, SIDEBAR_BG
                elif hasil:
                    bg_btn, fg_btn, bd_btn = ACCENT_SOFT, ACCENT, "#C7D2FE"
                else:
                    bg_btn, fg_btn, bd_btn = SURFACE, TEXT_PRIMARY, BORDER

                tk.Button(
                    tabel, text=teks, bg=bg_btn, fg=fg_btn,
                    activebackground=ACCENT_SOFT, activeforeground=ACCENT,
                    relief="flat", bd=0, highlightthickness=1, highlightbackground=bd_btn,
                    font=(FONT_FAMILY, 9, "bold" if (tgl == dipilih or hasil) else "normal"),
                    cursor="hand2", command=lambda t=tgl: pilih_tanggal(t)
                ).grid(row=baris, column=kolom, sticky="nsew", padx=2, pady=2, ipady=8)

    def ubah_bulan(arah):
        global bulan, tahun
        bulan += arah
        if bulan > 12:
            bulan, tahun = 1, tahun + 1
        elif bulan < 1:
            bulan, tahun = 12, tahun - 1
        gambar_kalender()

    tombol(nav_btns, "← Sebelumnya", lambda: ubah_bulan(-1), varian="outline", padx=10, pady=5).pack(side="left", padx=(0, 6))
    tombol(nav_btns, "Berikutnya →", lambda: ubah_bulan(1), varian="outline", padx=10, pady=5).pack(side="left")
    pilih_tanggal(dipilih)


# ================= 6. DETAIL ACARA =================

def detail(e, callback_refresh=None):
    win = tk.Toplevel(root)
    win.title(f"Detail Acara — {e.nama}")
    win.geometry("630x720")
    win.configure(bg=SURFACE)

    _, isi = buat_scroll(win, SURFACE)
    pad = tk.Frame(isi, bg=SURFACE, padx=30, pady=26)
    pad.pack(fill="both", expand=True)

    tag_row = tk.Frame(pad, bg=SURFACE)
    tag_row.pack(anchor="w", pady=(0, 8))
    badge(tag_row, e.kategori, bg=ACCENT_SOFT, fg=ACCENT).pack(side="left", padx=(0, 6))
    badge(tag_row, e.bidang, bg=NEUTRAL_BTN, fg=TEXT_SECONDARY).pack(side="left")

    label(pad, e.nama, 18, TEXT_PRIMARY, True, wrap=550).pack(anchor="w", pady=(0, 16))

    img_box = tk.Frame(pad, bg=SURFACE)
    img_box.pack(anchor="w", pady=(0, 20))
    gambar(img_box, e.poster, (550, 250), radius=12)

    jml = len(getattr(e, "peserta", []))
    info_grid = tk.Frame(pad, bg=SURFACE_ALT, padx=18, pady=14, highlightbackground=BORDER, highlightthickness=1)
    info_grid.pack(fill="x", pady=(0, 20))

    informasi = [
        ("TANGGAL ACARA", format_tgl(e.tanggal)),
        ("WAKTU", f"{e.jam_mulai} – {e.jam_selesai}"),
        ("BIAYA", format_biaya(e.biaya)),
        ("LOKASI", e.lokasi),
        ("BATAS PENDAFTARAN", format_tgl(e.deadline)),
        ("TOTAL PENDAFTAR", f"{jml} orang"),
    ]
    for i, (k, v) in enumerate(informasi):
        r, c = divmod(i, 2)
        cell = tk.Frame(info_grid, bg=SURFACE_ALT)
        cell.grid(row=r, column=c, sticky="w", padx=(0, 28), pady=6)
        label(cell, k, 7, TEXT_MUTED, True).pack(anchor="w")
        label(cell, v, 10, TEXT_PRIMARY, True, wrap=240).pack(anchor="w", pady=(1, 0))

    if acara_berbayar(e):
        tf_box = tk.Frame(pad, bg=ACCENT_SOFT, padx=18, pady=14, highlightbackground="#C7D2FE", highlightthickness=1)
        tf_box.pack(fill="x", pady=(0, 18))
        label(tf_box, "INFORMASI PEMBAYARAN & TRANSFER", 8, ACCENT, True).pack(anchor="w")
        label(tf_box, f"Biaya Pendaftaran: {format_biaya(e.biaya)}", 10, TEXT_PRIMARY, True, wrap=520).pack(anchor="w", pady=(4, 2))
        label(tf_box, f"Transfer Ke: {info_rekening(e)}", 10, TEXT_PRIMARY, True, wrap=520).pack(anchor="w", pady=(0, 2))
        label(tf_box, "Upload bukti transfer pada form pendaftaran. Panitia akan mengecek bukti sebelum ACC.", 8, TEXT_SECONDARY, wrap=520).pack(anchor="w")

    label(pad, "Deskripsi Acara", 10, TEXT_PRIMARY, True).pack(anchor="w", pady=(0, 6))
    label(pad, e.deskripsi, 10, TEXT_SECONDARY, wrap=550).pack(anchor="w", pady=(0, 24))

    def setelah_aksi():
        win.destroy()
        if callback_refresh:
            callback_refresh()

    aksi = tk.Frame(pad, bg=SURFACE)
    aksi.pack(fill="x", pady=(4, 10))
    if user["role"] == "mahasiswa":
        p_saya = data_peserta_saya(e)
        if p_saya:
            kode_st, teks_st, bg_st, fg_st = status_peserta(e, p_saya)
            if acara_berbayar(e):
                st_row = tk.Frame(aksi, bg=SURFACE)
                st_row.pack(fill="x", pady=(0, 10))
                badge(st_row, teks_st, bg=bg_st, fg=fg_st).pack(side="left")
                if p_saya.get("catatan_bayar"):
                    label(aksi, f"Catatan Panitia: {p_saya.get('catatan_bayar')}", 9, DANGER_TEXT if kode_st == "Ditolak" else TEXT_SECONDARY, wrap=540).pack(anchor="w", pady=(0, 8))
            if kode_st in ("Ditolak", "Belum Upload"):
                tombol(aksi, "Upload Ulang Bukti Transfer", lambda: upload_ulang_bukti(e, p_saya, setelah_aksi), varian="primary", pady=10).pack(fill="x", pady=(0, 8))
            tombol(aksi, "Batalkan Pendaftaran", lambda: batalkan_pendaftaran(e, setelah_aksi), varian="danger_solid", pady=11).pack(fill="x")
        else:
            tombol(aksi, "Daftar Acara Ini", lambda: form_daftar(e, setelah_aksi), varian="primary", pady=11).pack(fill="x")
    else:
        pending = jumlah_menunggu_tf(e)
        teks_lihat = f"Lihat Daftar Peserta ({jml}) • {pending} Menunggu Cek TF" if pending else f"Lihat Daftar Peserta ({jml})"
        tombol(aksi, teks_lihat, lambda: lihat_peserta(e, callback_refresh), varian="primary", pady=11).pack(fill="x")


# ================= 7. PENDAFTARAN, PEMBATALAN & PESERTA =================

def form_daftar(e, callback_refresh=None):
    if sudah_daftar(e):
        messagebox.showinfo("Info", "Anda sudah terdaftar pada acara ini.")
        return

    dl = parse_tgl(e.deadline)
    if dl and date.today() > dl:
        messagebox.showwarning("Pendaftaran Ditutup", f"Batas pendaftaran telah berakhir pada {format_tgl(e.deadline)}.")
        return

    berbayar = acara_berbayar(e)
    win = tk.Toplevel(root)
    win.title("Form Pendaftaran Acara")
    win.geometry("490x700" if berbayar else "470x650")
    win.minsize(450, 540)
    win.configure(bg=SURFACE)

    hdr = tk.Frame(win, bg=SIDEBAR_BG, padx=24, pady=20)
    hdr.pack(fill="x")
    tk.Label(hdr, text="Pendaftaran Acara", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 14, "bold")).pack(anchor="w")
    tk.Label(hdr, text=e.nama, bg=SIDEBAR_BG, fg="#94A3B8",
             font=(FONT_FAMILY, 9), wraplength=420, justify="left").pack(anchor="w", pady=(3, 0))

    area = tk.Frame(win, bg=SURFACE)
    area.pack(fill="both", expand=True)
    _, scroll_form = buat_scroll(area, SURFACE)

    form = tk.Frame(scroll_form, bg=SURFACE, padx=24, pady=18)
    form.pack(fill="both", expand=True)

    def buat_ent(teks, nilai="", readonly=False):
        label(form, teks, 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(10, 4))
        w, ent = input_field(form)
        w.pack(fill="x")
        ent.insert(0, nilai)
        if readonly:
            ent.config(state="readonly", readonlybackground=SURFACE_ALT, fg=TEXT_MUTED)
        return ent

    ent_nama = buat_ent("Nama Lengkap", user["nama"])
    buat_ent("Email UNESA", user["email"], readonly=True)
    ent_nim = buat_ent("NIM (Nomor Induk Mahasiswa)")
    ent_prodi = buat_ent("Prodi")
    ent_fakultas = buat_ent("Fakultas")
    ent_hp = buat_ent("No. HP / WhatsApp")

    bukti_state = {"path": None}
    if berbayar:
        tf_box = tk.Frame(form, bg=ACCENT_SOFT, padx=14, pady=12, highlightbackground="#C7D2FE", highlightthickness=1)
        tf_box.pack(fill="x", pady=(14, 4))
        label(tf_box, "TUJUAN TRANSFER PEMBAYARAN", 8, ACCENT, True).pack(anchor="w")
        label(tf_box, f"Nominal: {format_biaya(e.biaya)}", 9, TEXT_PRIMARY, True, wrap=400).pack(anchor="w", pady=(4, 1))
        label(tf_box, f"Transfer Ke: {info_rekening(e)}", 9, TEXT_PRIMARY, True, wrap=400).pack(anchor="w", pady=(0, 2))
        label(tf_box, "Bukti transfer akan diperiksa oleh penyelenggara sebelum di-ACC.", 8, TEXT_SECONDARY, wrap=400).pack(anchor="w")

        label(form, "Upload Bukti Transfer (Wajib)", 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(10, 4))
        outer_b, b_box = buat_kartu(form, padx=12, pady=10, bg=SURFACE_ALT)
        outer_b.pack(fill="x")
        info_bukti = label(b_box, "Belum ada file bukti dipilih", 9, TEXT_MUTED, wrap=240)
        info_bukti.pack(side="left", fill="x", expand=True)

        def pilih_bukti():
            file = filedialog.askopenfilename(parent=win, filetypes=[("Gambar", "*.png *.jpg *.jpeg *.webp")])
            if file:
                bukti_state["path"] = file
                info_bukti.config(text=os.path.basename(file), fg=SUCCESS_TEXT)

        tombol(b_box, "Pilih Gambar", pilih_bukti, varian="outline", pady=5).pack(side="right")

    def konfirmasi_daftar(event=None):
        nama_val = ent_nama.get().strip()
        nim_val = ent_nim.get().strip()
        prodi_val = ent_prodi.get().strip()
        fakultas_val = ent_fakultas.get().strip()
        hp_val = ent_hp.get().strip()
        if not all((nama_val, nim_val, prodi_val, fakultas_val, hp_val)):
            messagebox.showwarning("Peringatan", "Semua kolom wajib diisi.", parent=win)
            return
        if not nim_val.isdigit():
            messagebox.showerror("Input Tidak Valid", "NIM harus berupa angka.", parent=win)
            return
        if not hp_val.isdigit() or len(hp_val) < 9:
            messagebox.showerror("Input Tidak Valid", "Nomor HP/WhatsApp tidak valid.", parent=win)
            return
        if berbayar and not bukti_state["path"]:
            messagebox.showwarning("Bukti Transfer Wajib", "Acara ini berbayar. Silakan upload bukti transfer terlebih dahulu.", parent=win)
            return

        path_bukti = None
        if berbayar and bukti_state["path"]:
            try:
                path_bukti = simpan_bukti_tf(bukti_state["path"], e.id, nim_val)
            except OSError as err:
                messagebox.showerror("Upload Gagal", f"Gagal menyimpan bukti transfer:\n{err}", parent=win)
                return

        if not hasattr(e, "peserta") or e.peserta is None:
            e.peserta = []
        e.peserta.append({
            "nama": nama_val,
            "email": user["email"],
            "nim": nim_val,
            "prodi": prodi_val,
            "fakultas": fakultas_val,
            "no_hp": hp_val,
            "bukti_tf": path_bukti,
            "status_bayar": "Menunggu Verifikasi" if berbayar else "Gratis",
            "catatan_bayar": "",
            "waktu_daftar": datetime.now().strftime("%d-%m-%Y %H:%M")
        })
        simpan_data()
        win.destroy()
        if berbayar:
            messagebox.showinfo("Pendaftaran Terkirim", f"Pendaftaran '{e.nama}' berhasil dikirim.\nBukti transfer Anda sedang menunggu verifikasi panitia.")
        else:
            messagebox.showinfo("Berhasil", f"Berhasil mendaftar pada acara '{e.nama}'.")
        if callback_refresh:
            callback_refresh()

    ikat_enter(ent_hp, konfirmasi_daftar)
    tombol(form, "Konfirmasi Pendaftaran", konfirmasi_daftar, varian="primary", pady=11).pack(fill="x", pady=(20, 8))
    ent_nim.focus_set()


def upload_ulang_bukti(e, p, callback_refresh=None):
    win = tk.Toplevel(root)
    win.title("Upload Bukti Transfer")
    win.geometry("460x390")
    win.configure(bg=SURFACE)
    win.resizable(False, False)

    hdr = tk.Frame(win, bg=SIDEBAR_BG, padx=24, pady=18)
    hdr.pack(fill="x")
    tk.Label(hdr, text="Upload Bukti Transfer", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
             font=(FONT_FAMILY, 13, "bold")).pack(anchor="w")
    tk.Label(hdr, text=e.nama, bg=SIDEBAR_BG, fg="#94A3B8",
             font=(FONT_FAMILY, 9), wraplength=400, justify="left").pack(anchor="w", pady=(3, 0))

    body = tk.Frame(win, bg=SURFACE, padx=24, pady=18)
    body.pack(fill="both", expand=True)

    tf_box = tk.Frame(body, bg=ACCENT_SOFT, padx=14, pady=12, highlightbackground="#C7D2FE", highlightthickness=1)
    tf_box.pack(fill="x", pady=(0, 12))
    label(tf_box, f"Biaya: {format_biaya(e.biaya)}", 9, TEXT_PRIMARY, True, wrap=380).pack(anchor="w")
    label(tf_box, f"Transfer Ke: {info_rekening(e)}", 9, TEXT_PRIMARY, True, wrap=380).pack(anchor="w", pady=(2, 0))

    if p.get("catatan_bayar"):
        label(body, f"Alasan Penolakan Sebelumnya: {p.get('catatan_bayar')}", 9, DANGER_TEXT, True, wrap=400).pack(anchor="w", pady=(0, 10))

    pilihan = {"path": None}
    outer_b, b_box = buat_kartu(body, padx=12, pady=10, bg=SURFACE_ALT)
    outer_b.pack(fill="x")
    info_b = label(b_box, "Pilih gambar bukti transfer baru", 9, TEXT_MUTED, wrap=230)
    info_b.pack(side="left", fill="x", expand=True)

    def pilih():
        file = filedialog.askopenfilename(parent=win, filetypes=[("Gambar", "*.png *.jpg *.jpeg *.webp")])
        if file:
            pilihan["path"] = file
            info_b.config(text=os.path.basename(file), fg=SUCCESS_TEXT)

    tombol(b_box, "Pilih Gambar", pilih, varian="outline", pady=5).pack(side="right")

    def kirim():
        if not pilihan["path"]:
            messagebox.showwarning("Peringatan", "Silakan pilih gambar bukti transfer terlebih dahulu.", parent=win)
            return
        try:
            p["bukti_tf"] = simpan_bukti_tf(pilihan["path"], e.id, p.get("nim", "mhs"))
        except OSError as err:
            messagebox.showerror("Upload Gagal", str(err), parent=win)
            return
        p["status_bayar"] = "Menunggu Verifikasi"
        p["catatan_bayar"] = ""
        simpan_data()
        win.destroy()
        messagebox.showinfo("Berhasil", "Bukti transfer berhasil diunggah dan menunggu pengecekan panitia.")
        if callback_refresh:
            callback_refresh()

    tombol(body, "Kirim Bukti Transfer", kirim, varian="primary", pady=10).pack(fill="x", pady=(18, 0))


def batalkan_pendaftaran(e, callback_refresh=None):
    if not sudah_daftar(e):
        return
    if not messagebox.askyesno("Konfirmasi Pembatalan", f"Batalkan pendaftaran pada acara '{e.nama}'?"):
        return

    e.peserta = [p for p in getattr(e, "peserta", []) if p.get("email", "").lower() != user["email"].lower()]
    simpan_data()
    messagebox.showinfo("Dibatalkan", f"Pendaftaran Anda pada '{e.nama}' telah dibatalkan.")
    if callback_refresh:
        callback_refresh()


def cek_bukti_tf(e, p, callback_refresh=None, readonly=False):
    win = tk.Toplevel(root)
    win.title(f"Bukti Transfer — {p.get('nama', '-')}")
    win.geometry("540x680" if not readonly else "500x560")
    win.minsize(460, 500)
    win.configure(bg=SURFACE)

    hdr = tk.Frame(win, bg=SIDEBAR_BG, padx=24, pady=18)
    hdr.pack(fill="x")
    tk.Label(hdr, text="Pemeriksaan Bukti Transfer" if not readonly else "Bukti Transfer Saya",
             bg=SIDEBAR_BG, fg=TEXT_LIGHT, font=(FONT_FAMILY, 13, "bold")).pack(anchor="w")
    tk.Label(hdr, text=f"{e.nama}  •  {format_biaya(e.biaya)}", bg=SIDEBAR_BG, fg="#94A3B8",
             font=(FONT_FAMILY, 9), wraplength=470, justify="left").pack(anchor="w", pady=(3, 0))

    area = tk.Frame(win, bg=SURFACE)
    area.pack(fill="both", expand=True)
    _, scroll_isi = buat_scroll(area, SURFACE)
    pad = tk.Frame(scroll_isi, bg=SURFACE, padx=24, pady=18)
    pad.pack(fill="both", expand=True)

    _, st_teks, st_bg, st_fg = status_peserta(e, p)
    info_card = tk.Frame(pad, bg=SURFACE_ALT, padx=14, pady=12, highlightbackground=BORDER, highlightthickness=1)
    info_card.pack(fill="x", pady=(0, 14))
    top_info = tk.Frame(info_card, bg=SURFACE_ALT)
    top_info.pack(fill="x")
    label(top_info, f"{p.get('nama', '-')} ({p.get('nim', '-')})", 10, TEXT_PRIMARY, True, wrap=300).pack(side="left")
    badge(top_info, st_teks, bg=st_bg, fg=st_fg).pack(side="right")
    label(info_card, f"{p.get('prodi', '-')}  •  {p.get('fakultas', '-')}  •  HP: {p.get('no_hp', '-')}", 9, TEXT_SECONDARY, wrap=440).pack(anchor="w", pady=(4, 0))
    label(info_card, f"Tujuan Transfer: {info_rekening(e)}", 8, TEXT_MUTED, wrap=440).pack(anchor="w", pady=(2, 0))

    label(pad, "Lampiran Bukti Transfer", 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(0, 6))
    img_wrap = tk.Frame(pad, bg=SURFACE_ALT, padx=10, pady=10, highlightbackground=BORDER, highlightthickness=1)
    img_wrap.pack(fill="x", pady=(0, 14))
    bukti_ada = tampil_gambar_contain(img_wrap, p.get("bukti_tf"), (440, 320), bg=SURFACE_ALT)

    if not readonly:
        label(pad, "Catatan Pemeriksaan (opsional, wajib diisi jika ditolak)", 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(0, 4))
        w_cat, ent_cat = input_field(pad)
        w_cat.pack(fill="x", pady=(0, 14))
        if p.get("catatan_bayar"):
            ent_cat.insert(0, p.get("catatan_bayar"))

        def acc_bukti():
            if not bukti_ada:
                messagebox.showwarning("Tidak Dapat ACC", "File bukti transfer belum ada atau tidak valid.", parent=win)
                return
            p["status_bayar"] = "Disetujui"
            p["catatan_bayar"] = ent_cat.get().strip()
            simpan_data()
            win.destroy()
            messagebox.showinfo("Di-ACC", f"Pembayaran atas nama '{p.get('nama', '-')}' telah di-ACC.")
            if callback_refresh:
                callback_refresh()

        def tolak_bukti():
            alasan = ent_cat.get().strip() or "Bukti transfer tidak sesuai / tidak terbaca."
            p["status_bayar"] = "Ditolak"
            p["catatan_bayar"] = alasan
            simpan_data()
            win.destroy()
            messagebox.showinfo("Ditolak", f"Bukti transfer atas nama '{p.get('nama', '-')}' ditolak.")
            if callback_refresh:
                callback_refresh()

        btn_row = tk.Frame(pad, bg=SURFACE)
        btn_row.pack(fill="x", pady=(4, 6))
        tombol(btn_row, "✓ ACC Bukti Transfer", acc_bukti, varian="success", pady=10).pack(side="left", fill="x", expand=True, padx=(0, 6))
        tombol(btn_row, "✕ Tolak Bukti", tolak_bukti, varian="danger_solid", pady=10).pack(side="left", fill="x", expand=True)


def lihat_peserta(e, callback_parent=None):
    win = tk.Toplevel(root)
    win.title(f"Daftar Peserta — {e.nama}")
    win.geometry("740x590")
    win.configure(bg=BG_APP)

    berbayar = acara_berbayar(e)
    hdr = tk.Frame(win, bg=SIDEBAR_BG, padx=24, pady=20)
    hdr.pack(fill="x")
    lbl_judul = tk.Label(hdr, text="", bg=SIDEBAR_BG, fg=TEXT_LIGHT, font=(FONT_FAMILY, 14, "bold"))
    lbl_judul.pack(anchor="w")
    lbl_sub = tk.Label(hdr, text=e.nama, bg=SIDEBAR_BG, fg="#94A3B8", font=(FONT_FAMILY, 9))
    lbl_sub.pack(anchor="w", pady=(3, 0))

    filter_st = {"nilai": "semua"}
    pill_btns = {}

    if berbayar:
        f_bar = tk.Frame(win, bg=SURFACE, padx=24, pady=10, highlightbackground=BORDER, highlightthickness=1)
        f_bar.pack(fill="x")
        label(f_bar, "Status Bayar:", 9, TEXT_MUTED, True).pack(side="left", padx=(0, 10))
        for kode, teks in [
            ("semua", "Semua"),
            ("Menunggu Verifikasi", "Menunggu Cek"),
            ("Disetujui", "Di-ACC"),
            ("Ditolak", "Ditolak"),
        ]:
            b = tk.Button(
                f_bar, text=teks,
                bg=SIDEBAR_BG if kode == "semua" else SURFACE,
                fg=TEXT_LIGHT if kode == "semua" else TEXT_SECONDARY,
                relief="flat", bd=0, highlightthickness=1,
                highlightbackground=SIDEBAR_BG if kode == "semua" else BORDER,
                font=(FONT_FAMILY, 8, "bold"), cursor="hand2", padx=11, pady=4,
                command=lambda k=kode: pilih_filter(k)
            )
            b.pack(side="left", padx=(0, 6))
            pill_btns[kode] = b

    area = tk.Frame(win, bg=BG_APP)
    area.pack(fill="both", expand=True, padx=24, pady=16)

    def pilih_filter(kode):
        filter_st["nilai"] = kode
        for k, b in pill_btns.items():
            if k == kode:
                b.config(bg=SIDEBAR_BG, fg=TEXT_LIGHT, highlightbackground=SIDEBAR_BG)
            else:
                b.config(bg=SURFACE, fg=TEXT_SECONDARY, highlightbackground=BORDER)
        render_peserta()

    def setelah_verifikasi():
        render_peserta()
        if callback_parent:
            callback_parent()

    def render_peserta():
        bersihkan(area)
        daftar = getattr(e, "peserta", [])
        lbl_judul.config(text=f"Peserta Terdaftar ({len(daftar)} Orang)")
        if berbayar:
            menunggu = sum(1 for p in daftar if status_peserta(e, p)[0] == "Menunggu Verifikasi")
            acc = sum(1 for p in daftar if status_peserta(e, p)[0] == "Disetujui")
            lbl_sub.config(text=f"{e.nama}  •  Menunggu Verifikasi: {menunggu}  •  Di-ACC: {acc}")

        tampil = [
            p for p in daftar
            if filter_st["nilai"] == "semua" or status_peserta(e, p)[0] == filter_st["nilai"]
        ]

        if not tampil:
            outer, empty = buat_kartu(area, padx=24, pady=24)
            outer.pack(fill="x")
            teks_kosong = "Belum ada mahasiswa yang mendaftar pada acara ini." if not daftar else "Tidak ada peserta pada filter status ini."
            label(empty, teks_kosong, 10, TEXT_MUTED).pack(anchor="w")
            return

        _, isi = buat_scroll(area, BG_APP)
        for idx, p in enumerate(tampil, 1):
            outer, card = buat_kartu(isi, padx=18, pady=13, hover=True)
            outer.pack(fill="x", pady=5)

            kiri = tk.Frame(card, bg=SURFACE)
            kiri.pack(side="left", fill="both", expand=True)
            label(kiri, f"{idx}. {p.get('nama', '-')}  ({p.get('nim', '-')})", 10, TEXT_PRIMARY, True).pack(anchor="w")
            label(kiri, f"Prodi: {p.get('prodi', '-')}  •  Fakultas: {p.get('fakultas', '-')}", 9, TEXT_SECONDARY).pack(anchor="w", pady=(3, 1))
            label(kiri, f"Email: {p.get('email', '-')}  •  No. HP: {p.get('no_hp', '-')}", 9, TEXT_SECONDARY).pack(anchor="w", pady=(1, 1))
            label(kiri, f"Waktu Daftar: {p.get('waktu_daftar', '-')}", 8, TEXT_MUTED).pack(anchor="w")
            if p.get("catatan_bayar"):
                label(kiri, f"Catatan: {p.get('catatan_bayar')}", 8, DANGER_TEXT if status_peserta(e, p)[0] == "Ditolak" else TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

            if berbayar:
                kanan = tk.Frame(card, bg=SURFACE)
                kanan.pack(side="right", padx=(14, 0), anchor="n")
                kode_st, teks_st, bg_st, fg_st = status_peserta(e, p)
                badge(kanan, teks_st, bg=bg_st, fg=fg_st).pack(anchor="e", pady=(0, 8))
                varian_btn = "primary" if kode_st == "Menunggu Verifikasi" else "outline"
                teks_btn = "Cek Bukti TF & ACC" if kode_st == "Menunggu Verifikasi" else "Cek Bukti TF"
                tombol(kanan, teks_btn, lambda x=p: cek_bukti_tf(e, x, setelah_verifikasi), varian=varian_btn, padx=12, pady=6).pack(anchor="e")

    render_peserta()


# ================= 8. KELOLA ACARA (PENYELENGGARA) =================

def form_acara(event=None):
    global poster_pilihan, bulan, tahun, dipilih
    poster_pilihan = None

    win = tk.Toplevel(root)
    win.title("Tambah Acara" if event is None else "Edit Acara")
    win.geometry("630x710")
    win.minsize(480, 520)
    win.configure(bg=BG_APP)

    hdr = tk.Frame(win, bg=SIDEBAR_BG, padx=26, pady=20)
    hdr.pack(fill="x")
    tk.Label(hdr, text="Tambah Acara Baru" if event is None else "Sunting Informasi Acara",
             bg=SIDEBAR_BG, fg=TEXT_LIGHT, font=(FONT_FAMILY, 15, "bold")).pack(anchor="w")
    tk.Label(hdr, text="Lengkapi seluruh informasi acara dengan format yang sesuai.",
             bg=SIDEBAR_BG, fg="#94A3B8", font=(FONT_FAMILY, 9)).pack(anchor="w", pady=(3, 0))

    area = tk.Frame(win, bg=BG_APP)
    area.pack(fill="both", expand=True)
    canvas, form = buat_scroll(area, BG_APP)

    pad = tk.Frame(form, bg=BG_APP, padx=28, pady=16)
    pad.pack(fill="both", expand=True)

    data = {}
    def awal(nama):
        return getattr(event, nama, "") if event else ""

    kolom_form = [
        ("nama", "Nama Acara", awal("nama"), False),
        ("kategori", "Kategori", awal("kategori"), False),
        ("bidang", "Bidang", awal("bidang"), False),
        ("tanggal", "Tanggal Acara (DD-MM-YYYY)", format_tgl(awal("tanggal")) if event else "", False),
        ("jam_mulai", "Jam Mulai (HH:MM)", awal("jam_mulai"), False),
        ("jam_selesai", "Jam Selesai (HH:MM)", awal("jam_selesai"), False),
        ("biaya", "Biaya (0 jika gratis)", awal("biaya"), False),
        ("rekening", "Info Transfer / Rekening (Wajib jika berbayar)", awal("rekening"), False),
        ("lokasi", "Lokasi", awal("lokasi"), False),
        ("deadline", "Deadline Pendaftaran (DD-MM-YYYY)", format_tgl(awal("deadline")) if event else "", False),
        ("deskripsi", "Deskripsi Acara", awal("deskripsi"), True),
    ]
    for nama, teks, nilai, multiline in kolom_form:
        label(pad, teks, 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(10, 4))
        if multiline:
            wrap = tk.Frame(pad, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
            wrap.pack(fill="x")
            w = tk.Text(wrap, height=4, font=(FONT_FAMILY, 10), bg=SURFACE, fg=TEXT_PRIMARY,
                        relief="flat", bd=0, wrap="word", padx=12, pady=9)
            w.pack(fill="x")
            w.insert("1.0", nilai)
            data[nama] = w
        else:
            wrap, ent = input_field(pad)
            wrap.pack(fill="x")
            ent.insert(0, str(nilai))
            data[nama] = ent

    label(pad, "Poster Acara", 9, TEXT_SECONDARY, True).pack(anchor="w", pady=(14, 4))
    outer_p, p_box = buat_kartu(pad, padx=14, pady=12)
    outer_p.pack(fill="x")

    info_poster = label(p_box, "Belum ada file poster baru dipilih", 9, TEXT_MUTED)
    info_poster.pack(side="left", fill="x", expand=True)

    def pilih_poster():
        global poster_pilihan
        file = filedialog.askopenfilename(parent=win, filetypes=[("Gambar", "*.png *.jpg *.jpeg *.webp")])
        if file:
            poster_pilihan = file
            info_poster.config(text=os.path.basename(file), fg=SUCCESS_TEXT)

    tombol(p_box, "Pilih Gambar", pilih_poster, varian="outline", pady=6).pack(side="right")

    if event and event.poster:
        label(pad, "Poster saat ini", 8, TEXT_MUTED).pack(anchor="w", pady=(10, 4))
        cur_p = tk.Frame(pad, bg=BG_APP)
        cur_p.pack(anchor="w")
        gambar(cur_p, event.poster, (156, 104), radius=10, bg=BG_APP)

    def simpan():
        global bulan, tahun, dipilih
        nilai = {
            k: (w.get("1.0", "end").strip() if isinstance(w, tk.Text) else w.get().strip())
            for k, w in data.items()
        }
        wajib = [v for k, v in nilai.items() if k != "rekening"]
        if not all(wajib):
            messagebox.showwarning("Peringatan", "Semua kolom wajib diisi (kecuali rekening jika gratis).", parent=win)
            return

        tgl = parse_tgl(nilai["tanggal"], "%d-%m-%Y")
        dl = parse_tgl(nilai["deadline"], "%d-%m-%Y")
        if not tgl or not dl:
            messagebox.showerror("Format Tanggal", "Gunakan format DD-MM-YYYY.\nContoh: 30-11-2026", parent=win)
            return

        try:
            harga = int(nilai["biaya"])
            mulai = datetime.strptime(nilai["jam_mulai"], "%H:%M")
            selesai = datetime.strptime(nilai["jam_selesai"], "%H:%M")
            if harga < 0 or selesai <= mulai:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Periksa biaya (>= 0) dan jam acara (HH:MM).", parent=win)
            return

        if harga > 0 and not nilai["rekening"]:
            messagebox.showwarning("Peringatan", "Untuk acara berbayar, info transfer / rekening tujuan wajib diisi.", parent=win)
            return

        id_event = event.id if event else max([int(e.id) for e in events if str(e.id).isdigit()], default=0) + 1
        path_poster = event.poster if event else None

        if poster_pilihan:
            nama_file = f"poster_{id_event}{os.path.splitext(poster_pilihan)[1].lower()}"
            try:
                shutil.copy2(poster_pilihan, os.path.join(POSTER, nama_file))
                path_poster = os.path.join("posters", nama_file)
            except OSError as err:
                messagebox.showerror("Upload Gagal", str(err), parent=win)
                return

        baru = Event(
            id_event, nilai["nama"], nilai["kategori"], nilai["bidang"],
            tgl.strftime("%Y-%m-%d"), nilai["jam_mulai"], nilai["jam_selesai"],
            harga, nilai["lokasi"], dl.strftime("%Y-%m-%d"), nilai["deskripsi"],
            path_poster, nilai["rekening"] if harga > 0 else ""
        )
        baru.peserta = getattr(event, "peserta", []) if event else []

        if event:
            events[events.index(event)] = baru
        else:
            events.append(baru)

        simpan_data()
        bulan, tahun, dipilih = tgl.month, tgl.year, tgl
        win.destroy()
        daftar_acara()
        messagebox.showinfo("Berhasil", "Data acara berhasil disimpan.")

    tombol(pad, "Simpan Acara", simpan, varian="primary", pady=11).pack(fill="x", pady=(22, 12))
    canvas.yview_moveto(0)


def hapus(e):
    if messagebox.askyesno("Konfirmasi Hapus", f"Hapus acara '{e.nama}'?"):
        events.remove(e)
        simpan_data()
        daftar_acara()
        messagebox.showinfo("Berhasil", "Acara berhasil dihapus.")


# ================= 9. MENU KHUSUS MAHASISWA =================

def rekomendasi():
    bersihkan(konten)
    set_active_menu("rekomendasi")
    judul("Rekomendasi Acara", "Pilihan kegiatan yang belum Anda ikuti.")

    area = tk.Frame(konten, bg=BG_APP)
    area.pack(fill="both", expand=True, padx=34, pady=(0, 20))

    belum_diikuti = [e for e in events if not sudah_daftar(e)]
    if not belum_diikuti:
        outer, empty = buat_kartu(area, padx=24, pady=24)
        outer.pack(fill="x")
        label(empty, "Belum ada rekomendasi acara baru untuk Anda.", 10, TEXT_MUTED).pack(anchor="w")
        return

    _, isi = buat_scroll(area, BG_APP)
    for e in belum_diikuti[:5]:
        outer, box = buat_kartu(isi, padx=20, pady=16, hover=True)
        outer.pack(fill="x", pady=6)

        kiri = tk.Frame(box, bg=SURFACE)
        kiri.pack(side="left", fill="both", expand=True)
        label(kiri, e.nama, 11, TEXT_PRIMARY, True).pack(anchor="w")
        label(kiri, f"{e.kategori}  •  {format_tgl(e.tanggal)}  •  {format_biaya(e.biaya)}", 9, TEXT_SECONDARY).pack(anchor="w", pady=(3, 0))

        kanan = tk.Frame(box, bg=SURFACE)
        kanan.pack(side="right")
        tombol(kanan, "Detail", lambda x=e: detail(x, rekomendasi), varian="outline", pady=6).pack(side="left", padx=(0, 6))
        tombol(kanan, "Daftar", lambda x=e: form_daftar(x, rekomendasi), varian="primary", pady=6).pack(side="left")


def pendaftaran():
    bersihkan(konten)
    set_active_menu("pendaftaran")
    judul("Pendaftaran Saya", "Kelola acara yang sedang Anda ikuti.")

    area = tk.Frame(konten, bg=BG_APP)
    area.pack(fill="both", expand=True, padx=34, pady=(0, 20))

    diikuti = [e for e in events if sudah_daftar(e)]
    if not diikuti:
        outer, empty = buat_kartu(area, padx=24, pady=24)
        outer.pack(fill="x")
        label(empty, "Anda belum mendaftar pada acara apa pun.", 10, TEXT_MUTED).pack(anchor="w")
        return

    _, isi = buat_scroll(area, BG_APP)
    for e in diikuti:
        data_saya = data_peserta_saya(e) or {}
        outer, box = buat_kartu(isi, padx=20, pady=16, hover=True)
        outer.pack(fill="x", pady=6)

        kiri = tk.Frame(box, bg=SURFACE)
        kiri.pack(side="left", fill="both", expand=True)
        label(kiri, e.nama, 12, TEXT_PRIMARY, True).pack(anchor="w")
        label(kiri, f"Tanggal: {format_tgl(e.tanggal)} ({e.jam_mulai}–{e.jam_selesai})  •  {e.lokasi}  •  {format_biaya(e.biaya)}", 9, TEXT_SECONDARY).pack(anchor="w", pady=(4, 7))

        kode_st, teks_st, bg_st, fg_st = status_peserta(e, data_saya)
        badge_row = tk.Frame(kiri, bg=SURFACE)
        badge_row.pack(anchor="w")
        badge(
            badge_row,
            f"✓ Terdaftar: {data_saya.get('nama', '-')} (NIM {data_saya.get('nim', '-')})  •  {data_saya.get('waktu_daftar', '-')}",
            bg=ACCENT_SOFT if acara_berbayar(e) else SUCCESS_SOFT,
            fg=ACCENT if acara_berbayar(e) else SUCCESS_TEXT
        ).pack(side="left", padx=(0, 6))
        if acara_berbayar(e):
            badge(badge_row, teks_st, bg=bg_st, fg=fg_st).pack(side="left")

        if acara_berbayar(e) and kode_st != "Disetujui":
            label(kiri, f"Transfer Ke: {info_rekening(e)}", 8, TEXT_SECONDARY).pack(anchor="w", pady=(5, 0))
        if data_saya.get("catatan_bayar"):
            label(kiri, f"Catatan Panitia: {data_saya.get('catatan_bayar')}", 8, DANGER_TEXT if kode_st == "Ditolak" else TEXT_SECONDARY).pack(anchor="w", pady=(3, 0))

        kanan = tk.Frame(box, bg=SURFACE, width=165)
        kanan.pack(side="right", padx=(16, 0))
        tombol(kanan, "Detail", lambda x=e: detail(x, pendaftaran), varian="outline", pady=6).pack(fill="x", pady=(0, 6))
        if acara_berbayar(e):
            if kode_st in ("Ditolak", "Belum Upload"):
                tombol(kanan, "Upload Bukti TF", lambda x=e, p=data_saya: upload_ulang_bukti(x, p, pendaftaran), varian="primary", pady=6).pack(fill="x", pady=(0, 6))
            elif data_saya.get("bukti_tf"):
                tombol(kanan, "Lihat Bukti TF", lambda x=e, p=data_saya: cek_bukti_tf(x, p, readonly=True), varian="secondary", pady=6).pack(fill="x", pady=(0, 6))
        tombol(kanan, "Batalkan Daftar", lambda x=e: batalkan_pendaftaran(x, pendaftaran), varian="danger", pady=6).pack(fill="x")


# ================= 10. LOGOUT & KELUAR =================

def logout():
    global user
    if messagebox.askyesno("Konfirmasi Logout", "Apakah Anda yakin ingin logout dari EventRadar?"):
        user = None
        login()


def keluar():
    if messagebox.askyesno("Konfirmasi Keluar", "Apakah Anda yakin ingin keluar dari EventRadar?"):
        root.destroy()


# ================= 11. MENJALANKAN APLIKASI =================

baca_data()
login()
root.protocol("WM_DELETE_WINDOW", keluar)
root.mainloop()