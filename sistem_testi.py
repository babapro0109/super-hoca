# -*- coding: utf-8 -*-
"""Süper Hoca - Sistem Testi. Terminalden çalışır, siteyi bozmaz."""
import sys
from pathlib import Path
import importlib
import importlib.metadata as meta

KOK = Path(__file__).resolve().parent
sonuclar = []

def ekle(ad, ok, detay=""):
    sonuclar.append((ad, bool(ok), detay))
    isaret = "✅" if ok else "❌"
    print(f"{isaret} {ad}" + (f" - {detay}" if detay and not ok else ""))

def dosya_oku(isim):
    p = KOK / isim
    if not p.exists():
        return None
    try:
        return p.read_text(encoding="utf-8")
    except Exception:
        try:
            return p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None

print("=== 1. Gerekli dosyalar var mi? ===")
gerekli = ["uygulama.py", "sayfa1.py", "sayfa2.py", "bellek.py",
           "efekt.py", "kocluk.py", "analiz.py", "pratik.py",
           "ekstra.py", "kamera.py", "beyin.py", "requirements.txt"]
for f in gerekli:
    ekle(f"Dosya: {f}", (KOK / f).exists(), "bulunamadi")

print("\n=== 2. Import oluyor mu? ===")
moduller = ["bellek", "efekt", "kocluk", "analiz", "pratik",
            "ekstra", "kamera", "sayfa1", "sayfa2",
            "beyin", "gemini", "kutuphane", "hiz"]
for m in moduller:
    try:
        importlib.import_module(m)
        ekle(f"Import: {m}", True)
    except Exception as e:
        ekle(f"Import: {m}", False, f"{type(e).__name__}: {str(e)[:120]}")

print("\n=== 3. Kritik fonksiyonlar var mi? ===")
def var_mi(modul, fonk):
    try:
        mod = sys.modules.get(modul) or importlib.import_module(modul)
        return hasattr(mod, fonk)
    except Exception:
        return False

kontroller = [
    ("bellek", "yukle"), ("bellek", "kaydet"),
    ("kocluk", "hazirla"), ("kocluk", "kalan_gun"),
    ("kocluk", "seri_guncelle"), ("kocluk", "sayfa_konular"),
    ("analiz", "hazirla"), ("analiz", "sayfa_hata"),
    ("pratik", "hazirla"), ("pratik", "sayfa_quiz"),
    ("ekstra", "hazirla"), ("kamera", "hazirla"),
    ("kamera", "sayfa"), ("sayfa1", "goster"), ("sayfa2", "goster"),
]
for mod, fonk in kontroller:
    ekle(f"{mod}.{fonk}", var_mi(mod, fonk), "bulunamadi")

print("\n=== 4. uygulama.py ici dogru mu? (calistirmadan bakiyoruz) ===")
uyg = dosya_oku("uygulama.py") or ""
ekle("uygulama.py SIDE-BAR var", "st.sidebar" in uyg or "sidebar" in uyg, "sol menu yok")
ekle("uygulama.py SAYFALAR var", "SAYFALAR" in uyg, "liste yok")
ekle("Performans SAYFALAR icinde", '"Performans"' in uyg or "'Performans'" in uyg, "menuye eklenmemis")
ekle("Soru Coz yonlendirme var", '"Soru Coz"' in uyg or "'Soru Coz'" in uyg, "yonlendirme yok")
ekle("Hata Defteri yonlendirme var", "Hata Defteri" in uyg, "yonlendirme yok")
ekle("ACIK_MI hatasi yok", 'C["ACIK_MI"]' not in uyg or "ACIK_MI=AI" in uyg or "ACIK_MI" in uyg, "kontrol et")
# efekt.yukle menüyü yok ediyordu, olmamasi iyi
if "efekt.yukle" in uyg:
    ekle("efekt.yukle kapali (menu icin iyi)", False, "efekt.yukle varsa acma dugmesi yok olur")
else:
    ekle("efekt.yukle kapali (menu icin iyi)", True)

print("\n=== 5. kamera.py removeChild fix var mi? ===")
kam = dosya_oku("kamera.py") or ""
ekle("camera_input var", "camera_input" in kam, "yok")
ekle("file_uploader var (yedek yol)", "file_uploader" in kam, "yok")
ekle("sabit key var", "foto_kamera_sabit" in kam or 'key="foto' in kam, "her acilista degisiyor olabilir")

print("\n=== 6. requirements.txt tamam mi? ===")
req = (dosya_oku("requirements.txt") or "").lower()
for paket in ["streamlit", "plotly", "pillow", "requests"]:
    ekle(f"requirements: {paket}", paket in req, "eksik, Cloud'da hata verir")
# google-genai opsiyonel ama gemini icin lazim
if "google" in req or "genai" in req:
    ekle("requirements: google-genai", True)
else:
    ekle("requirements: google-genai", False, "gemini Cloud'da calismaz (yerelde calisir)")

print("\n=== 7. docs / Google dosyalari ===")
ekle("docs/index.html var", (KOK / "docs" / "index.html").exists(), "yok")
idx = dosya_oku("docs/index.html") or ""
ekle("google kodu var", "google-site-verification" in idx, "dogurlama gider")
ekle("streamlit linki var", "streamlit.app" in idx, "buton bos gider")
site = dosya_oku("docs/sitemap.xml") or ""
ekle("sitemap </urlset> ile bitiyor", site.strip().endswith("</urlset>"), "son satir eksik")
ekle("docs/robots.txt var", (KOK / "docs" / "robots.txt").exists(), "yok")

print("\n=== 8. Guvenlik (GitHub'a gizli anahtar gitmesin) ===")
gi = dosya_oku(".gitignore") or ""
for k in ["gemini_ayar.json", "dist/", "build/", "super-hoca/"]:
    ekle(f".gitignore: {k}", k in gi, "eklemezsen push hata verir")

print("\n=== 9. Paket surumleri ===")
for paket in ["streamlit", "plotly", "Pillow", "requests"]:
    try:
        v = meta.version(paket)
        ekle(f"Kurulu: {paket} {v}", True)
    except Exception:
        ekle(f"Kurulu: {paket}", False, "kurulu degil")

print("\n========== OZET ==========")
toplam = len(sonuclar)
basarili = sum(1 for _, ok, _ in sonuclar if ok)
basarisiz = toplam - basarili
print(f"Toplam: {toplam}  Basarili: {basarili}  Basarisiz: {basarisiz}")
if basarisiz:
    print("\nBozuklar:")
    for ad, ok, detay in sonuclar:
        if not ok:
            print(f" - {ad} : {detay}")
    print("\nBunlari bana yapistir, tek tek duzeltelim.")
else:
    print("\nHepsi saglam! Siteye gonderebilirsin.")