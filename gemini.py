import os
import json
import time
import base64
import requests
import streamlit as st

# Bağlantıları hızlandırmak için oturum havuzu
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
    CANLI AKIŞ + 503 YOĞUNLUK KALKANI:
    Google sunucusu yoğunsa hata vermez, arkada 3 kez tekrar dener ve cevabı canlı akıtır.
    """
    api_key = api_anahtari_al()
    if not api_key:
        yield "Gemini API anahtarı bulunamadı."
        return

    url_stream = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:streamGenerateContent?alt=sse&key={api_key}"
    baslik = {"Content-Type": "application/json"}
    tam_mesaj = f"{sistem_mesaji}\n\nÖğrencinin Sorusu: {soru}"
    veri = {
        "contents": [{"parts": [{"text": tam_mesaj}]}],
        "generationConfig": {"maxOutputTokens": 650, "temperature": 0.7}
    }

    # 503 / 429 anlık yoğunluk durumunda arkada otomatik 3 deneme yapar
    for deneme in range(3):
        try:
            cevap = oturum.post(url_stream, json=veri, headers=baslik, stream=True, timeout=25)
            if cevap.status_code == 200:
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
                return
            elif cevap.status_code in (503, 429):
                time.sleep(1.5 * (deneme + 1))
                continue
            else:
                break
        except Exception:
            time.sleep(1.5)
            continue

    # Akış bağlantısı yoğunluktan geçici olarak açılamazsa B Planı (Standart İstek):
    yedek = gemini_sor(soru, sistem_mesaji)
    for kelime in yedek.split(" "):
        yield kelime + " "
        time.sleep(0.015)

def gemini_sor(soru, sistem_mesaji="Sen Süper Hoca'sın."):
    """Standart metin isteği (3 denemeli otomatik korumalı)."""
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

    for deneme in range(3):
        try:
            cevap = oturum.post(url, json=veri, headers=baslik, timeout=30)
            if cevap.status_code == 200:
                return cevap.json()["candidates"][0]["content"]["parts"][0]["text"]
            elif cevap.status_code in (503, 429):
                time.sleep(1.5 * (deneme + 1))
                continue
            else:
                return f"Gemini Hatası ({cevap.status_code})"
        except Exception:
            time.sleep(1.5)
            continue

    return "Google sunucularında anlık yoğunluk var. Lütfen birkaç saniye sonra tekrar deneyin."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """Fotoğraf analiz motoru (3 denemeli korumalı)."""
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

    for deneme in range(3):
        try:
            cevap = oturum.post(url, json=veri, headers=baslik, timeout=40)
            if cevap.status_code == 200:
                return cevap.json()["candidates"][0]["content"]["parts"][0]["text"]
            elif cevap.status_code in (503, 429):
                time.sleep(2)
                continue
            else:
                return f"Görsel analiz hatası ({cevap.status_code})"
        except Exception:
            time.sleep(2)
            continue

    return "Fotoğraf analiz edilirken zaman aşımına uğradı. Lütfen tekrar deneyin."