"""Menyiapkan media (PNG -> JPEG) dan antrean.json dari folder Draf-Minggu-1.
Jalankan sekali di Mac: python3 alat/siapkan_minggu1.py
Status awal setiap posting: disetujui=false. Direktur mengubahnya menjadi true per posting.
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DRAF = Path("/Users/muyasirmuyasir/Documents/Asoekama Inovasi/Asoekama Inovasi Grup/Marketing/Instagram/Draf-Minggu-1")
MEDIA = ROOT / "media"


def caption_dari(txt: Path):
    t = txt.read_text(encoding="utf-8")
    bagian = t.split("\n---\n")
    cap = bagian[0].strip()
    if cap.startswith("CAPTION\n"):
        cap = cap[len("CAPTION\n"):].strip()
    alt = None
    for b in bagian[1:]:
        if "ALT TEXT" in b:
            alt = b.split(":", 1)[1].split("\n", 1)[1].strip() if "\n" in b.split(":", 1)[1] else b.split(":", 1)[1].strip()
    return cap, alt


def jpg(src: Path, nama: str):
    MEDIA.mkdir(exist_ok=True)
    out = MEDIA / nama
    Image.open(src).convert("RGB").save(out, "JPEG", quality=92, optimize=True, progressive=False)
    return nama


POS = [
    ("01-perkenalan", "2026-11-30T19:30:00+07:00", "carousel", "1_Sen-30-Nov_Carousel-Perkenalan", "Caption.txt"),
    ("02-reels-sebelum-transfer", "2026-12-02T19:30:00+07:00", "reels", "2_Rab-2-Des_Reels-Sebelum-Transfer", "Caption-dan-Naskah.txt"),
    ("03-lima-tanda", "2026-12-04T19:30:00+07:00", "carousel", "3_Jum-4-Des_Carousel-5-Tanda", "Caption.txt"),
    ("04-text-post", "2026-12-07T19:30:00+07:00", "gambar", "4_Sen-7-Des_Text-Post", "Caption.txt"),
]

antrean = []
for pid, waktu, jenis, folder, captxt in POS:
    d = DRAF / folder
    cap, alt = caption_dari(d / captxt)
    e = {"id": pid, "waktu": waktu, "jenis": jenis, "disetujui": False, "status": "terjadwal", "caption": cap}
    if jenis == "carousel":
        e["media"] = [jpg(p, f"{pid}_{i}.jpg") for i, p in enumerate(sorted(d.glob("Slide-*.png")), 1)]
    elif jenis == "gambar":
        e["media"] = [jpg(d / "Gambar.png", f"{pid}.jpg")]
    elif jenis == "reels":
        e["sampul"] = jpg(d / "Sampul-Reels.png", f"{pid}_sampul.jpg")
        e["video"] = f"{pid}.mp4"
        e["status"] = "menunggu_video"
        e["catatan"] = "Rekam video sesuai naskah, simpan sebagai media/02-reels-sebelum-transfer.mp4 (MP4, H.264, 9:16), lalu ubah status menjadi terjadwal."
    if alt:
        e["alt_text"] = alt
    antrean.append(e)

(ROOT / "antrean.json").write_text(json.dumps(antrean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("antrean.json dibuat:", [e["id"] for e in antrean])
