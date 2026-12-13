import os
import time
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


def _guvenli_istek_at(url, veri, baslik, timeout=40, max_deneme=3):
    """Google sunucusu 503 (yoğunluk) verirse arkada otomatik olarak tekrar dener."""
    son_cevap = None
    for deneme in range(max_deneme):
        try:
            cevap = requests.post(url, json=veri, headers=baslik, timeout=timeout)
            if cevap.status_code == 200:
                return cevap
            # 503 (Sunucu Yoğun) veya 429 (Hız sınırı) durumunda 2 saniye bekle ve tekrar dene
            elif cevap.status_code in (503, 429):
                time.sleep(2)
                son_cevap = cevap
                continue
            else:
                return cevap
        except requests.exceptions.Timeout:
            if deneme < max_deneme - 1:
                time.sleep(1.5)
                continue
            raise
    return son_cevap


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
        cevap = _guvenli_istek_at(url, veri, baslik, timeout=45, max_deneme=3)
        if cevap and cevap.status_code == 200:
            sonuc = cevap.json()
            return sonuc["candidates"][0]["content"]["parts"][0]["text"]
        elif cevap and cevap.status_code == 503:
            return "Google sunucularında anlık küresel bir yoğunluk var. Lütfen 3-5 saniye sonra tekrar deneyin."
        else:
            hata_kod = cevap.status_code if cevap else "Bilinmiyor"
            hata_metin = cevap.text if cevap else "Cevap yok"
            return f"Gemini Hatası ({hata_kod}): {hata_metin}"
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
        cevap = _guvenli_istek_at(url, veri, baslik, timeout=50, max_deneme=3)
        if cevap and cevap.status_code == 200:
            sonuc = cevap.json()
            return sonuc["candidates"][0]["content"]["parts"][0]["text"]
        elif cevap and cevap.status_code == 503:
            return "Google görsel sunucularında anlık küresel bir yoğunluk var. Lütfen birkaç saniye sonra tekrar deneyin."
        else:
            hata_kod = cevap.status_code if cevap else "Bilinmiyor"
            hata_metin = cevap.text if cevap else "Cevap yok"
            return f"Gemini Hatası ({hata_kod}): {hata_metin}"
    except requests.exceptions.Timeout:
        return "Fotoğraf analiz edilirken zaman aşımına uğradı. Lütfen tekrar deneyin."
    except Exception as e:
        return f"Görsel analiz hatası: {e}"