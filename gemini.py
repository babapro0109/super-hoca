import os
import json
import base64
import requests
import streamlit as st

# Sürekli yeni bağlantı kurup vakit kaybetmemek için oturum havuzu
oturum = requests.Session()


def api_anahtari_al():
    """Streamlit Secrets veya Ortam Değişkenlerinden API anahtarını alır."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "")


def gemini_hazir_mi():
    """Gemini anahtarının tanımlı olup olmadığını kontrol eder."""
    return bool(api_anahtari_al())


def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    """
    CANLI AKIŞ (STREAMING):
    Yapay zekanın ürettiği kelimeleri beklemeden 1. saniyeden itibaren ekrana canlı akıtır.
    """
    api_key = api_anahtari_al()
    if not api_key:
        yield "Gemini API anahtarı bulunamadı."
        return

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:streamGenerateContent?alt=sse&key={api_key}"
    baslik = {"Content-Type": "application/json"}

    tam_mesaj = f"{sistem_mesaji}\n\nÖğrencinin Sorusu: {soru}"
    veri = {
        "contents": [{"parts": [{"text": tam_mesaj}]}],
        "generationConfig": {
            "maxOutputTokens": 650,
            "temperature": 0.7
        }
    }

    try:
        cevap = oturum.post(url, json=veri, headers=baslik, stream=True, timeout=30)
        if cevap.status_code != 200:
            yield f"Bağlantı hatası ({cevap.status_code}). Lütfen tekrar deneyin."
            return

        for satir in cevap.iter_lines():
            if satir:
                satir_str = satir.decode("utf-8")
                if satir_str.startswith("data: "):
                    try:
                        parca = json.loads(satir_str[6:])
                        metin = parca["candidates"][0]["content"]["parts"][0]["text"]
                        yield metin
                    except Exception:
                        continue
    except Exception as e:
        yield f"Yapay zeka akışında gecikme oldu: {e}"


def gemini_sor(soru, sistem_mesaji="Sen Süper Hoca'sın."):
    """Quiz gibi tek parça metin gereken yerler için hızlı yanıt fonksiyonu."""
    api_key = api_anahtari_al()
    if not api_key:
        return "Gemini API anahtarı bulunamadı."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
    baslik = {"Content-Type": "application/json"}
    tam_mesaj = f"{sistem_mesaji}\n\n{soru}"
    veri = {
        "contents": [{"parts": [{"text": tam_mesaj}]}],
        "generationConfig": {"maxOutputTokens": 700, "temperature": 0.7}
    }

    try:
        cevap = oturum.post(url, json=veri, headers=baslik, timeout=30)
        if cevap.status_code == 200:
            return cevap.json()["candidates"][0]["content"]["parts"][0]["text"]
        return f"Hata ({cevap.status_code})"
    except Exception:
        return "Bağlantı zaman aşımına uğradı."


def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.",
                      sistem_mesaji="Sen Süper Hoca'sın."):
    """Fotoğraf çözümünü optimize edilmiş hızla yapar."""
    api_key = api_anahtari_al()
    if not api_key:
        return "API anahtarı bulunamadı."

    b64_data = base64.b64encode(resim_bytes).decode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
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
        "generationConfig": {"maxOutputTokens": 800, "temperature": 0.4}
    }

    try:
        cevap = oturum.post(url, json=veri, headers=baslik, timeout=40)
        if cevap.status_code == 200:
            return cevap.json()["candidates"][0]["content"]["parts"][0]["text"]
        return f"Görsel analiz hatası ({cevap.status_code})"
    except Exception as e:
        return f"Bağlantı hatası: {e}"