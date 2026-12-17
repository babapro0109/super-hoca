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

def _resmi_optimize_et(resim_bytes, max_boyut=1024):
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=82, optimize=True)
        return cikis.getvalue()
    except Exception:
        return resim_bytes

def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    groq_key = groq_anahtari_al()
    if not groq_key:
        yield "Groq API anahtarı bulunamadı."
        return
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
    groq_key = groq_anahtari_al()
    if not groq_key:
        return "Groq API anahtarı bulunamadı."
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
    veri = {
        "model": GROQ_MODEL,
        "messages": [{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": soru}],
        "temperature": 0.3, "max_tokens": 800
    }
    try:
        cevap = oturum.post(url, json=veri, headers=headers, timeout=15)
        if cevap.status_code == 200:
            return cevap.json()["choices"][0]["message"]["content"]
    except Exception: pass
    return "Yapay zeka şu an yanıt üretemedi."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    gem_key = gemini_anahtari_al()
    if not gem_key:
        return "Fotoğraf çözümü için GEMINI_API_KEY bulunamadı. Lütfen Streamlit Secrets ayarlarınızı kontrol edin."

    kucuk_resim = _resmi_optimize_et(resim_bytes)
    b64_data = base64.b64encode(kucuk_resim).decode("utf-8")

    tam_talimat = (
        f"{sistem_mesaji}\n\nÖğrencinin Talebi: {soru}\n"
        "Lütfen fotoğraftaki sınav sorusunu dikkatle oku. Matematik işlemlerini, formülleri ve şıkları incele. "
        "Çözümü adım adım, net, anlaşılır ve TAMAMEN TÜRKÇE olarak yaz. Doğru seçeneği açıkça belirt."
    )

    veri = {
        "contents": [
            {
                "parts": [
                    {"text": tam_talimat},
                    {"inlineData": {"mimeType": "image/jpeg", "data": b64_data}}
                ]
            }
        ],
        "generationConfig": {"maxOutputTokens": 1000, "temperature": 0.2}
    }

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={gem_key}"

    try:
        res = oturum.post(url, json=veri, headers={"Content-Type": "application/json"}, timeout=35)
        if res.status_code == 200:
            cevap_metni = res.json()["candidates"][0]["content"]["parts"][0]["text"]
            if cevap_metni and len(cevap_metni.strip()) > 10:
                return cevap_metni.strip()
        else:
            return f"Google Yanıtı ({res.status_code}): {res.text}"
    except requests.exceptions.Timeout:
        return "Fotoğraf analiz edilirken zaman aşımı oldu. Lütfen tekrar deneyin."
    except Exception as e:
        return f"Bağlantı hatası: {e}"