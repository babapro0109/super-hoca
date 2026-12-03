import json
import os
import time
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
    if AYAR.exists():
        try:
            d = json.loads(AYAR.read_text(encoding="utf-8"))
            if isinstance(d, dict) and d.get("anahtar"):
                return d["anahtar"]
        except Exception:
            pass
    return os.environ.get("GEMINI_API_KEY", "")


def api_anahtari_kaydet(anahtar):
    AYAR.write_text(
        json.dumps({"anahtar": anahtar.strip()}), encoding="utf-8"
    )


class Gemini:
    def __init__(self):
        self.api_key = api_anahtari_al()
        self.gecmis = []

    @property
    def hazir_mi(self):
        return bool(self.api_key)

    def konfigure_et(self, anahtar):
        self.api_key = anahtar.strip()
        api_anahtari_kaydet(self.api_key)

    def cevap(self, soru, rol="koc", uz=None, sohbet=False):
        if not self.api_key:
            yield "Önce aşağıdan API anahtarını gir."
            return

        try:
            from google import genai
        except ImportError:
            yield "google-genai kütüphanesi eksik. Terminal'e: pip install google-genai"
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
                config={
                    "max_output_tokens": uz or 800,
                    "temperature": 0.5,
                },
            )
            for parca in akis:
                if parca.text:
                    yield parca.text
        except Exception as e:
            yield f"Yapay zekâ hatası: {e}"


gemini = Gemini()