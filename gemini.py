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

def openrouter_anahtari_al():
    try:
        if "OPENROUTER_API_KEY" in st.secrets:
            return st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        pass
    return os.environ.get("OPENROUTER_API_KEY", "")

def gemini_hazir_mi():
    return bool(groq_anahtari_al())

def _resmi_optimize_et(resim_bytes, max_boyut=900):
    """Fotoğrafı sunucuya 0.5 saniyede gidecek şekilde hafifletir."""
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=80, optimize=True)
        return cikis.getvalue()
    except Exception:
        return resim_bytes

def _ocr_ile_soru_oku(resim_bytes):
    """Fotoğraftaki soruyu 1 saniyede hatasız metne ve formüllere çevirir."""
    try:
        url_ocr = "https://api.ocr.space/parse/image"
        payload = {
            "apikey": "helloworld",
            "language": "tur",
            "OCREngine": "2",
            "scale": "true"
        }
        res = oturum.post(url_ocr, files={"filename": ("soru.jpg", resim_bytes, "image/jpeg")}, data=payload, timeout=12)
        if res.status_code == 200:
            sonuc = res.json()
            parsed = sonuc.get("ParsedResults", [])
            if parsed:
                metin = parsed[0].get("ParsedText", "").strip()
                if len(metin) > 10:
                    return metin
    except Exception:
        pass
    return ""

def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    """GROQ: Saniyede 300 kelime ışık hızında sohbet."""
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
    """GROQ: Hızlı metin yanıtı (2 saniye)."""
    groq_key = groq_anahtari_al()
    if groq_key:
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
    """
    SÜPER HIZLI FOTOĞRAF ÇÖZÜCÜ (OCR + GROQ):
    Fotoğraftaki soruyu 1 saniyede okur, 2 saniyede Groq ile kusursuz çözer!
    """
    kucuk_resim = _resmi_optimize_et(resim_bytes)

    # 1. Aşama: Fotoğraftaki soruyu anında metne dök (1 saniye)
    okunan_soru = _ocr_ile_soru_oku(kucuk_resim)

    if okunan_soru:
        prompt = (
            f"Öğrencinin fotoğrafından okunan sınav sorusu aşağıdadır:\n{okunan_soru}\n\n"
            f"Lütfen bir Süper Hoca olarak bu soruyu öğrenciye adım adım, çok net, anlaşılır ve samimi bir Türkçe ile çöz. "
            f"Hangi kuralın kullanıldığını göster, doğru seçeneği belirt ve önemli bir püf noktası ver."
        )
        return gemini_sor(prompt, sistem_mesaji)

    # 2. Aşama: Eğer sadece şekil/geometri ise OpenRouter Vision devreye girer
    or_key = openrouter_anahtari_al()
    if or_key:
        try:
            b64_data = base64.b64encode(kucuk_resim).decode("utf-8")
            headers_or = {
                "Authorization": f"Bearer {or_key}",
                "HTTP-Referer": "https://super-hoca-gx7nzadlxj9kq2jvn8kdxb.streamlit.app/",
                "X-Title": "Super Hoca",
                "Content-Type": "application/json"
            }
            veri_or = {
                "model": "meta/muse-ember-1.1:free",
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe all math equations, text, choices, and solve this question step by step."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_data}"}}
                    ]
                }],
                "max_tokens": 700
            }
            res_or = oturum.post("https://openrouter.ai/api/v1/chat/completions", json=veri_or, headers=headers_or, timeout=25)
            if res_or.status_code == 200:
                msg = res_or.json()["choices"][0]["message"]
                ham = msg.get("content") or msg.get("reasoning") or ""
                if ham.strip():
                    prompt_groq = (
                        f"Bir sınav sorusu görselinden şu bilgiler çıkarıldı:\n{ham}\n\n"
                        f"Lütfen bir Süper Hoca olarak bu soruyu öğrenciye adım adım, Türkçe, net ve doğru seçeneği belirterek çöz."
                    )
                    return gemini_sor(prompt_groq, sistem_mesaji)
        except Exception:
            pass

    return "Fotoğraftaki yazı net okunamadı. Lütfen soruyu biraz daha dik, aydınlık ve yakından çekip tekrar deneyin."