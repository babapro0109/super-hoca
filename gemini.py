import os
import base64
import requests
import streamlit as st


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


def gemini_sor(soru,
               sistem_mesaji="Sen Süper Hoca'sın. Sınavlara hazırlanan öğrencilere samimi, motive edici ve net yanıtlar veren bir öğretmensin."):
    """Gemini API kullanarak yazılı soruya yanıt üretir."""
    api_key = api_anahtari_al()
    if not api_key:
        return "Gemini API anahtarı bulunamadı. Lütfen Streamlit Secrets ayarını kontrol edin."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
    baslik = {"Content-Type": "application/json"}

    tam_mesaj = f"{sistem_mesaji}\n\nÖğrencinin Sorusu: {soru}"
    veri = {
        "contents": [
            {"parts": [{"text": tam_mesaj}]}
        ]
    }

    try:
        cevap = requests.post(url, json=veri, headers=baslik, timeout=35)
        if cevap.status_code == 200:
            sonuc = cevap.json()
            return sonuc["candidates"][0]["content"]["parts"][0]["text"]
        else:
            return f"Gemini Hatası ({cevap.status_code}): {cevap.text}"
    except requests.exceptions.Timeout:
        return "Yapay zeka yanıt verirken zaman aşımına uğradı. Lütfen tekrar deneyin."
    except Exception as e:
        return f"Bağlantı hatası: {e}"


def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.",
                      sistem_mesaji="Sen Süper Hoca'sın. Fotoğraftaki soruyu adım adım, net ve anlaşılır şekilde çözen uzman bir öğretmensin."):
    """Gemini Flash Vision kullanarak fotoğraftaki soruyu okur ve çözer."""
    api_key = api_anahtari_al()
    if not api_key:
        return "Gemini API anahtarı bulunamadı."

    b64_data = base64.b64encode(resim_bytes).decode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
    baslik = {"Content-Type": "application/json"}

    tam_mesaj = f"{sistem_mesaji}\n\nÖğrencinin Talebi: {soru}\nLütfen fotoğraftaki soruyu dikkatle oku, şıkları incele, çözüm adımlarını detaylıca yaz ve doğru şıkkı belirt."

    veri = {
        "contents": [
            {
                "parts": [
                    {"text": tam_mesaj},
                    {
                        "inlineData": {
                            "mimeType": mime_type,
                            "data": b64_data
                        }
                    }
                ]
            }
        ]
    }

    try:
        cevap = requests.post(url, json=veri, headers=baslik, timeout=45)
        if cevap.status_code == 200:
            sonuc = cevap.json()
            return sonuc["candidates"][0]["content"]["parts"][0]["text"]
        else:
            return f"Gemini Hatası ({cevap.status_code}): {cevap.text}"
    except requests.exceptions.Timeout:
        return "Fotoğraf analiz edilirken zaman aşımına uğradı. Lütfen tekrar deneyin."
    except Exception as e:
        return f"Görsel analiz hatası: {e}"