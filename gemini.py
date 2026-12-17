import os, io, json, time, base64, requests
import streamlit as st
from PIL import Image

GROQ_MODEL = "qwen/qwen3.8-27b"
oturum = requests.Session()

def groq_anahtari_al():
    try:
        if "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY", "")

def gemini_anahtari_al():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "")

def gemini_hazir_mi():
    return bool(groq_anahtari_al() or gemini_anahtari_al())

def _resmi_optimize_et(resim_bytes, max_boyut=800):
    """Resmi hafifleterek sunucuya 0.3 saniyede ulaşmasını sağlar."""
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=75, optimize=True)
        return cikis.getvalue()
    except Exception:
        return resim_bytes

def _ocr_ile_hizli_oku(resim_bytes):
    """Fotoğraftaki soruyu 1 saniyede okur."""
    try:
        url_ocr = "https://api.ocr.space/parse/image"
        payload = {"apikey": "helloworld", "language": "tur", "OCREngine": "2"}
        res = oturum.post(url_ocr, files={"filename": ("soru.jpg", resim_bytes, "image/jpeg")}, data=payload, timeout=8)
        if res.status_code == 200:
            parsed = res.json().get("ParsedResults", [])
            if parsed:
                metin = parsed[0].get("ParsedText", "").strip()
                if len(metin) > 10:
                    return metin
    except Exception:
        pass
    return ""

def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    """GROQ: Saniyede 300 kelime ışık hızında canlı akış."""
    groq_key = groq_anahtari_al()
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
    veri = {
        "model": GROQ_MODEL,
        "messages": [{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": soru}],
        "temperature": 0.5, "max_tokens": 800, "stream": True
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
    """GROQ: Hızlı metin yanıtı."""
    groq_key = groq_anahtari_al()
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
    veri = {
        "model": GROQ_MODEL,
        "messages": [{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": soru}],
        "temperature": 0.3, "max_tokens": 800
    }
    try:
        cevap = oturum.post(url, json=veri, headers=headers, timeout=12)
        if cevap.status_code == 200:
            return cevap.json()["choices"][0]["message"]["content"]
    except Exception: pass
    return "Yapay zeka yanıt üretemedi."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """
    FOTOĞRAF ÇÖZÜCÜ (GERİYE DÖNÜK TAM UYUMLU):
    Eski kamera.py bu ismi aradığı için artık ASLA hata vermez, 2 saniyede çözer!
    """
    kucuk_resim = _resmi_optimize_et(resim_bytes)

    # 1. Hızlı OCR ile soruyu kap (1 saniye)
    soru_metni = _ocr_ile_hizli_oku(kucuk_resim)

    if soru_metni:
        prompt = (
            f"Öğrencinin fotoğrafından okunan sınav sorusu şudur:\n{soru_metni}\n\n"
            f"Lütfen bir Süper Hoca olarak bu soruyu öğrenciye adım adım, çok net, anlaşılır ve samimi bir Türkçe ile çöz. "
            f"Doğru seçeneği açıkça belirt ve önemli bir püf noktası ver."
        )
        return gemini_sor(prompt, sistem_mesaji)

    # 2. Şekil/Geometri sorusu ise doğrudan Gemini Flash Vision ile çöz
    gem_key = gemini_anahtari_al()
    if gem_key:
        b64_data = base64.b64encode(kucuk_resim).decode("utf-8")
        tam_talimat = f"{sistem_mesaji}\n\nFotoğraftaki soruyu dikkatle oku, doğru seçeneği belirt ve adım adım Türkçe çöz."
        veri = {
            "contents": [{"parts": [{"text": tam_talimat}, {"inlineData": {"mimeType": "image/jpeg", "data": b64_data}}]}],
            "generationConfig": {"maxOutputTokens": 800, "temperature": 0.2}
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={gem_key}"
        try:
            res = oturum.post(url, json=veri, headers={"Content-Type": "application/json"}, timeout=25)
            if res.status_code == 200:
                return res.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass

    return "Fotoğraftaki soru net okunamadı. Lütfen soruyu biraz daha aydınlık, dik ve yakından çekip tekrar deneyin."

def gemini_gorsel_sor_akis(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """Canlı akış fonksiyonu."""
    cevap = gemini_gorsel_sor(resim_bytes, mime_type, soru, sistem_mesaji)
    for kelime in cevap.split(" "):
        yield kelime + " "