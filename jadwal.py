#!/usr/bin/env python3
"""Penjadwal posting Instagram @asoekama lewat Instagram API (Instagram Login).

Cara kerja:
- Membaca `antrean.json`.
- Memposting setiap entri yang `disetujui: true`, berstatus "terjadwal", dan
  waktunya sudah tiba.
- Setelah berhasil, status diubah menjadi "terposting" beserta ID dan waktunya.

Variabel lingkungan:
  IG_ACCESS_TOKEN   token akses (disimpan di GitHub Secrets, jangan ditulis di file)
  IG_USER_ID        ID akun Instagram @asoekama (untuk token System User / graph.facebook.com)
  MEDIA_BASE_URL    alamat publik folder media, misalnya https://raw.githubusercontent.com/<pemilik>/<repo>/main
  MODE              "uji" (default, tidak memposting), "cek-token", atau "posting"

Hanya memakai pustaka bawaan Python.
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Token System User (Unified Login, tidak kedaluwarsa) memakai graph.facebook.com + IG_USER_ID.
# Token Instagram Login (60 hari) memakai graph.instagram.com dan /me.
IG_USER_ID = os.environ.get("IG_USER_ID", "").strip()
API = "https://graph.facebook.com/v23.0" if IG_USER_ID else "https://graph.instagram.com/v23.0"
ROOT = Path(__file__).resolve().parent
ANTREAN = ROOT / "antrean.json"
WIB = timezone(timedelta(hours=7))


def log(msg):
    print(f"[{datetime.now(WIB):%Y-%m-%d %H:%M} WIB] {msg}", flush=True)


def call(method, path, params, token):
    params = dict(params, access_token=token)
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        # jangan pernah mencetak token
        raise RuntimeError(f"API {method} /{path} gagal ({e.code}): {body.replace(token, '***')}") from None


def tunggu_siap(container_id, token, batas=300):
    """Tunggu sampai kontainer media selesai diproses Instagram."""
    mulai = time.time()
    while time.time() - mulai < batas:
        st = call("GET", container_id, {"fields": "status_code"}, token).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Media {container_id} gagal diproses: {st}")
        time.sleep(5)
    raise RuntimeError(f"Media {container_id} belum siap setelah {batas} detik")


def buat_gambar(ig_id, url, token, caption=None, alt=None, carousel_item=False):
    p = {"image_url": url}
    if carousel_item:
        p["is_carousel_item"] = "true"
    if caption is not None:
        p["caption"] = caption
    if alt:
        p["alt_text"] = alt
    try:
        return call("POST", f"{ig_id}/media", p, token)["id"]
    except RuntimeError as e:
        if alt and "alt_text" in str(e):
            log("alt_text tidak diterima API, mencoba ulang tanpa alt text")
            p.pop("alt_text")
            return call("POST", f"{ig_id}/media", p, token)["id"]
        raise


def posting(entri, ig_id, token, base):
    murl = lambda f: f"{base.rstrip('/')}/media/{urllib.parse.quote(f)}"
    jenis, cap, alt = entri["jenis"], entri["caption"], entri.get("alt_text")
    if jenis == "gambar":
        cid = buat_gambar(ig_id, murl(entri["media"][0]), token, caption=cap, alt=alt)
    elif jenis == "carousel":
        anak = [buat_gambar(ig_id, murl(f), token, carousel_item=True) for f in entri["media"]]
        for a in anak:
            tunggu_siap(a, token)
        cid = call("POST", f"{ig_id}/media",
                   {"media_type": "CAROUSEL", "children": ",".join(anak), "caption": cap}, token)["id"]
    elif jenis == "reels":
        p = {"media_type": "REELS", "video_url": murl(entri["video"]), "caption": cap, "share_to_feed": "true"}
        if entri.get("sampul"):
            p["cover_url"] = murl(entri["sampul"])
        cid = call("POST", f"{ig_id}/media", p, token)["id"]
    else:
        raise ValueError(f"Jenis tidak dikenal: {jenis}")
    tunggu_siap(cid, token, batas=600)
    return call("POST", f"{ig_id}/media_publish", {"creation_id": cid}, token)["id"]


def periksa_antrean(antrean):
    """Validasi isi antrean dan keberadaan file media. Mengembalikan daftar masalah."""
    masalah = []
    for e in antrean:
        for k in ("id", "waktu", "jenis", "caption", "status", "disetujui"):
            if k not in e:
                masalah.append(f"{e.get('id','?')}: kolom '{k}' tidak ada")
        try:
            datetime.fromisoformat(e["waktu"])
        except Exception:
            masalah.append(f"{e.get('id')}: format waktu salah ({e.get('waktu')})")
        files = list(e.get("media", [])) + [e[k] for k in ("video", "sampul") if e.get(k)]
        if e.get("status") == "terjadwal":
            for f in files:
                fp = ROOT / "media" / f
                if not fp.exists():
                    masalah.append(f"{e['id']}: file media/{f} tidak ditemukan")
                elif f.lower().endswith((".png",)) and e["jenis"] != "reels":
                    masalah.append(f"{e['id']}: {f} harus JPEG (API Meta hanya menerima JPEG)")
        if e.get("jenis") == "carousel" and not (2 <= len(e.get("media", [])) <= 10):
            masalah.append(f"{e['id']}: carousel harus 2–10 gambar")
        if len(e.get("caption", "")) > 2200:
            masalah.append(f"{e['id']}: caption lebih dari 2.200 karakter")
        if e.get("caption", "").count("#") > 30:
            masalah.append(f"{e['id']}: hashtag lebih dari 30")
    return masalah


def main():
    mode = os.environ.get("MODE", "uji")
    antrean = json.loads(ANTREAN.read_text(encoding="utf-8"))
    masalah = periksa_antrean(antrean)
    if masalah:
        for m in masalah:
            log("MASALAH: " + m)
        sys.exit(1)
    log(f"Antrean valid ({len(antrean)} entri). Mode: {mode}")

    sekarang = datetime.now(timezone.utc)
    jatuh_tempo = [e for e in antrean
                   if e["status"] == "terjadwal" and e["disetujui"] is True
                   and datetime.fromisoformat(e["waktu"]) <= sekarang]
    for e in antrean:
        w = datetime.fromisoformat(e["waktu"]).astimezone(WIB)
        tanda = "✔ disetujui" if e["disetujui"] else "✖ belum disetujui"
        log(f"  {e['id']:<28} {w:%a %d %b %H:%M} WIB  {e['status']:<14} {tanda}")

    if mode == "uji":
        log(f"MODE UJI: {len(jatuh_tempo)} posting jatuh tempo, tidak ada yang diposting.")
        return
    if mode == "posting" and not jatuh_tempo:
        log("Tidak ada posting yang jatuh tempo saat ini.")
        return

    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not token:
        log("IG_ACCESS_TOKEN belum diisi. Berhenti.")
        sys.exit(1)
    if IG_USER_ID:
        me = call("GET", IG_USER_ID, {"fields": "id,username"}, token)
        ig_id, username = me["id"], me.get("username")
    else:
        me = call("GET", "me", {"fields": "user_id,username"}, token)
        ig_id, username = me["user_id"], me.get("username")
    log(f"Token valid untuk akun @{username}")
    if username and username.lower() != "asoekama":
        log("Token BUKAN milik @asoekama. Berhenti demi keamanan.")
        sys.exit(1)
    if mode == "cek-token":
        return

    base = os.environ.get("MEDIA_BASE_URL", "").strip()
    if not base:
        log("MEDIA_BASE_URL belum diisi. Berhenti.")
        sys.exit(1)

    gagal = False
    for e in jatuh_tempo:
        log(f"Memposting {e['id']} ({e['jenis']}) ...")
        try:
            media_id = posting(e, ig_id, token, base)
            e["status"] = "terposting"
            e["media_id"] = media_id
            e["diposting_pada"] = datetime.now(WIB).isoformat(timespec="minutes")
            log(f"  Berhasil. ID media: {media_id}")
        except Exception as ex:
            gagal = True
            e["status"] = "gagal"
            e["catatan_gagal"] = str(ex)[:500]
            log(f"  GAGAL: {ex}")
        ANTREAN.write_text(json.dumps(antrean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not jatuh_tempo:
        log("Tidak ada posting yang jatuh tempo saat ini.")
    sys.exit(1 if gagal else 0)


if __name__ == "__main__":
    main()
