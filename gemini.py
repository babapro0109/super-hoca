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
    return bool(groq_anahtari_al() or openrouter_anahtari_al())

def _resmi_optimize_et(resim_bytes, max_boyut=900):
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=80, optimize=True)
        return cikis.getvalue()
    except Exception:
        return resim_bytes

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
    """GROQ: Hızlı metin yanıtı."""
    groq_key = groq_anahtari_al()
    if groq_key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
        veri = {
            "model": GROQ_MODEL,
            "messages": [{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": soru}],
            "temperature": 0.7, "max_tokens": 700
        }
        try:
            cevap = oturum.post(url, json=veri, headers=headers, timeout=15)
            if cevap.status_code == 200:
                return cevap.json()["choices"][0]["message"]["content"]
        except Exception: pass
    return "Yapay zeka şu an yanıt üretemedi."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """
    KUSURSUZ FOTOĞRAF ÇÖZÜCÜ (VISION + GROQ TÜRKÇE MOTORU):
    Görsel model soruyu okur; Groq ise ışık hızında Türkçe ve adım adım çözümü yazar!
    """
    or_key = openrouter_anahtari_al()
    if not or_key:
        return "Fotoğraf çözümü için OPENROUTER_API_KEY bulunamadı."

    kucuk_resim = _resmi_optimize_et(resim_bytes)
    b64_data = base64.b64encode(kucuk_resim).decode("utf-8")

    headers = {
        "Authorization": f"Bearer {or_key}",
        "HTTP-Referer": "https://super-hoca-gx7nzadlxj9kq2jvn8kdxb.streamlit.app/",
        "X-Title": "Super Hoca",
        "Content-Type": "application/json"
    }

    tam_talimat = (
        "Sen uzman bir sınav öğretmenisin. Fotoğraftaki soruyu ve şıklarını çok dikkatli oku. "
        "Soruyu adım adım çöz, doğru seçeneği belirt ve açıklamayı TAMAMEN TÜRKÇE olarak yaz. "
        "İngilizce tek bir kelime dahi kullanma. Doğrudan çözüme başla."
    )

    # Türkçe ve mantıkta en güçlü modeller:
    modeller = [
        "google/gemma-4-26b-a4b-it:free",
        "google/gemma-4-31b-it:free",
        "meta/muse-ember-1.1:free"
    ]

    ham_cevap = ""
    for model_adi in modeller:
        veri = {
            "model": model_adi,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": tam_talimat},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_data}"}}
                    ]
                }
            ],
            "max_tokens": 1200
        }
        try:
            cevap = oturum.post("https://openrouter.ai/api/v1/chat/completions", json=veri, headers=headers, timeout=35)
            if cevap.status_code == 200:
                msg = cevap.json()["choices"][0]["message"]
                icerik = msg.get("content") or msg.get("reasoning") or ""
                if icerik.strip():
                    ham_cevap = icerik.strip()
                    break
        except Exception:
            continue

    if not ham_cevap:
        return "Fotoğraf analiz edilirken sunucu yanıt vermedi. Lütfen fotoğrafı biraz daha net çekip tekrar deneyin."

    # EĞER MODEL İNGİLİZCE veya PLAN VERDİYSE, BİZİM TÜRKÇE CANAVARI GROQ DEVREYE GİRER VE ŞAHESERE DÖNÜŞTÜRÜR:
    if len(ham_cevap) < 250 or "Solving" in ham_cevap or "equation" in ham_cevap.lower():
        prompt = (
            f"Bir öğrenci sınav sorusu fotoğrafı yükledi ve soru analizi şöyle yapıldı:\n'{ham_cevap}'\n\n"
            f"Lütfen bir Süper Hoca olarak bu soruyu öğrenciye adım adım, çok net ve samimi bir Türkçe ile çöz. "
            f"Formülleri açıkla, doğru şıkkı net şekilde belirt."
        )
        return gemini_sor(prompt, "Sen Süper Hoca'sın. Sınav sorularını adım adım, net ve motive edici şekilde çözen uzman bir öğretmensin.")

    return ham_cevap