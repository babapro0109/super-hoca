# -*- coding: utf-8 -*-
import json
import os
from pathlib import Path
import streamlit as st

AYAR = Path(__file__).resolve().with_name("gemini_ayar.json")

KURAL = (
    "Türkçe konuşan bir sınav çalışma yardımcısısın. "
    "Adın Süper Hoca. Anlaşılır ve adım adım açıkla. "
    "Emin olmadığında söyle, cevap uydurma."
)
ROLLER = {
    "koc": "Kısa çalışma önerileri ver.",
    "ogretmen": "Konuyu açıkla, örnek çöz.",
    "soru": "Çoktan seçmeli soru yaz, en sona CEVAP ANAHTARI ver.",
    "analist": "Sonuçları incele, 4 madde tavsiye ver.",
    "ozetci": "Metni madde madde özetle.",
    "motivator": "Nazik ve destekleyici ol.",
    "hata": "Hatanın nedenini ve doğrusunu açıkla.",
}

def api_anahtari_al():
    # 1. Cloud Secrets - linkte buradan okur
    try:
        if "GEMINI_API_KEY" in st.secrets:
            k = str(st.secrets["GEMINI_API_KEY"]).strip().strip('"').strip("'")
            if k:
                return k
    except Exception:
        pass
    # 2. Bilgisayarındaki dosya
    try:
        if AYAR.exists():
            d = json.loads(AYAR.read_text(encoding="utf-8"))
            if isinstance(d, dict) and d.get("anahtar"):
                return str(d.get("anahtar")).strip()
    except Exception:
        pass
    # 3. Ortam değişkeni
    return os.environ.get("GEMINI_API_KEY", "").strip()

def api_anahtari_kaydet(anahtar):
    AYAR.write_text(json.dumps({"anahtar": anahtar.strip()}, ensure_ascii=False), encoding="utf-8")

class Gemini:
    def __init__(self):
        self.api_key = api_anahtari_al()
        self.gecmis = []

    @property
    def hazir_mi(self):
        k = api_anahtari_al()
        if k:
            self.api_key = k
        return bool(self.api_key)

    def konfigure_et(self, anahtar):
        self.api_key = anahtar.strip()
        api_anahtari_kaydet(self.api_key)

    def cevap(self, soru, rol="koc", uz=None, sohbet=False):
        if not self.hazir_mi:
            yield "Önce API anahtarı gir. Bilgisayarda gemini_ayar.json, Cloud'da Secrets kısmına GEMINI_API_KEY ekle."
            return
        try:
            from google import genai
        except ImportError:
            yield "google-genai kütüphanesi eksik."
            return
        try:
            istemci = genai.Client(api_key=self.api_key)
        except Exception as e:
            yield f"API bağlantı hatası: {e}"
            return
        sistem = KURAL + " " + ROLLER.get(rol, ROLLER["koc"])
        icerik = sistem + "\n\n" + str(soru)
        try:
            akis = istemci.models.generate_content_stream(
                model="gemini-2.0-flash",
                contents=icerik,
                config={"max_output_tokens": uz or 800, "temperature": 0.5},
            )
            for parca in akis:
                if getattr(parca, "text", None):
                    yield parca.text
        except Exception as e:
            yield f"Yapay zeka hatası: {e}"

gemini = Gemini()