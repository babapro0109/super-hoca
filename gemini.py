import os, io, json, time, base64, requests
import streamlit as st
from PIL import Image

GROQ_MODEL = "qwen/qwen3.8-27b"
oturum = requests.Session()

def groq_anahtari_al():
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY", "")

def gemini_anahtari_al():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "")

def gemini_hazir_mi():
    return bool(groq_anahtari_al() or gemini_anahtari_al())

def _resmi_optimize_et(resim_bytes, max_boyut=1024):
    """Ağır fotoğrafları 10 MB'tan 150 KB'a indirip hızlandırır."""
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=82, optimize=True)
        return cikis.getvalue()
    except Exception:
        return resim_bytes

def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    """GROQ ile ışık hızında canlı sohbet."""
    groq_key = groq_anahtari_al()
    if groq_key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
        veri = {
            "model": GROQ_MODEL,
            "messages": [{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": soru}],
            "temperature": 0.7, "max_tokens": 700, "stream": True
        }
        try:
            cevap = oturum.post(url, json=veri, headers=headers, stream=True, timeout=15)
            if cevap.status_code == 200:
                for satir in cevap.iter_lines():
                    if satir:
                        satir_str = satir.decode("utf-8")
                        if satir_str.startswith("data: ") and not satir_str.startswith("data: [DONE]"):
                            try:
                                delta = json.loads(satir_str[6:])["choices"][0]["delta"].get("content", "")
                                if delta: yield delta
                            except Exception: continue
                return
        except Exception: pass
    yanit = gemini_sor(soru, sistem_mesaji)
    for k in yanit.split(" "): yield k + " "

def gemini_sor(soru, sistem_mesaji="Sen Süper Hoca'sın."):
    """GROQ ile hızlı metin yanıtı."""
    groq_key = groq_anahtari_al()
    if groq_key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
        veri = {
            "model": GROQ_MODEL,
            "messages": [{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": soru}],
            "temperature": 0.7, "max_tokens": 700
        }
        try:
            cevap = oturum.post(url, json=veri, headers=headers, timeout=15)
            if cevap.status_code == 200:
                return cevap.json()["choices"][0]["message"]["content"]
        except Exception: pass
    return "Yapay zeka şu an yanıt üretemedi."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """
    FOTOĞRAF ÇÖZÜCÜ (503 YOĞUNLUK KALKANLI + OTOMATİK TEKRAR DENEMELİ):
    Google sunucusu yoğunsa pes etmez, arkada 3 kez tekrar deneyerek cevabı alır.
    """
    gem_key = gemini_anahtari_al()
    if not gem_key:
        return "Fotoğraf çözümü için GEMINI_API_KEY bulunamadı. Lütfen Secrets ayarını kontrol edin."

    kucuk_resim = _resmi_optimize_et(resim_bytes)
    b64_data = base64.b64encode(kucuk_resim).decode("utf-8")

    baslik = {"Content-Type": "application/json"}
    tam_soru = f"{sistem_mesaji}\n\nÖğrencinin Talebi: {soru}\nLütfen fotoğraftaki soruyu dikkatle oku, doğru seçeneği belirt ve adım adım açıklayıcı çözümü yaz."

    veri = {
        "contents": [{"parts": [{"text": tam_soru}, {"inlineData": {"mimeType": "image/jpeg", "data": b64_data}}]}],
        "generationConfig": {"maxOutputTokens": 800, "temperature": 0.2}
    }

    # Alternatif modeller (biri yoğunsa diğerini dener)
    modeller = ["gemini-flash-latest", "gemini-2.0-flash"]

    for model_adi in modeller:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_adi}:generateContent?key={gem_key}"
        for deneme in range(2):
            try:
                cevap = oturum.post(url, json=veri, headers=baslik, timeout=25)
                if cevap.status_code == 200:
                    return cevap.json()["candidates"][0]["content"]["parts"][0]["text"]
                elif cevap.status_code in (503, 429):
                    time.sleep(1.5)  # 1.5 saniye bekle ve tekrar dene
                    continue
            except Exception:
                time.sleep(1.5)
                continue

    return "Google sunucularında anlık küresel bir yoğunluk oldu. Lütfen 3-5 saniye sonra tekrar deneyin."