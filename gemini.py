import os
import json
import base64
import requests
import streamlit as st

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
    """Yapay zeka anahtarlarından en az biri var mı kontrol eder."""
    return bool(groq_anahtari_al() or gemini_anahtari_al())

def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    """GROQ CANLI AKIŞ: Saniyede 300 kelime hızında canlı yazdırır."""
    groq_key = groq_anahtari_al()
    if groq_key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {groq_key}",
            "Content-Type": "application/json"
        }
        veri = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": sistem_mesaji},
                {"role": "user", "content": soru}
            ],
            "temperature": 0.7,
            "max_tokens": 700,
            "stream": True
        }
        try:
            cevap = oturum.post(url, json=veri, headers=headers, stream=True, timeout=15)
            if cevap.status_code == 200:
                for satir in cevap.iter_lines():
                    if satir:
                        satir_str = satir.decode("utf-8")
                        if satir_str.startswith("data: ") and not satir_str.startswith("data: [DONE]"):
                            try:
                                parca = json.loads(satir_str[6:])
                                delta = parca["choices"][0]["delta"].get("content", "")
                                if delta:
                                    yield delta
                            except Exception:
                                continue
                return
        except Exception:
            pass

    # B Planı: Düz yanıt
    yanit = gemini_sor(soru, sistem_mesaji)
    for k in yanit.split(" "):
        yield k + " "

def gemini_sor(soru, sistem_mesaji="Sen Süper Hoca'sın."):
    """GROQ HIZLI METİN YANITI (Quiz, Rapor, Durum vb. için)."""
    groq_key = groq_anahtari_al()
    if groq_key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {groq_key}",
            "Content-Type": "application/json"
        }
        veri = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": sistem_mesaji},
                {"role": "user", "content": soru}
            ],
            "temperature": 0.7,
            "max_tokens": 700
        }
        try:
            cevap = oturum.post(url, json=veri, headers=headers, timeout=15)
            if cevap.status_code == 200:
                return cevap.json()["choices"][0]["message"]["content"]
        except Exception:
            pass

    return "Yapay zeka şu anda yanıt üretemiyor. Lütfen tekrar deneyin."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """Fotoğraf okuma için Gemini Vision motoru."""
    gem_key = gemini_anahtari_al()
    if not gem_key:
        return "Görsel analizi için API anahtarı bulunamadı."

    b64_data = base64.b64encode(resim_bytes).decode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={gem_key}"
    baslik = {"Content-Type": "application/json"}
    tam_mesaj = f"{sistem_mesaji}\n\n{soru}"
    veri = {
        "contents": [
            {
                "parts": [
                    {"text": tam_mesaj},
                    {"inlineData": {"mimeType": mime_type, "data": b64_data}}
                ]
            }
        ],
        "generationConfig": {"maxOutputTokens": 800, "temperature": 0.3}
    }
    try:
        cevap = oturum.post(url, json=veri, headers=baslik, timeout=40)
        if cevap.status_code == 200:
            return cevap.json()["candidates"][0]["content"]["parts"][0]["text"]
        return f"Görsel analiz hatası ({cevap.status_code})"
    except Exception as e:
        return f"Bağlantı hatası: {e}"