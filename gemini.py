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

def gemini_anahtari_al():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "")

def gemini_hazir_mi():
    return bool(groq_anahtari_al() or openrouter_anahtari_al() or gemini_anahtari_al())

def _resmi_optimize_et(resim_bytes, max_boyut=800):
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=75, optimize=True)
        return cikis.getvalue()
    except Exception:
        return resim_bytes

def gemini_sor_akis(soru, sistem_mesaji="Sen Süper Hoca'sın. Samimi, net ve motive edici bir sınav koçusun."):
    """GROQ: 1 saniyede canlı akış."""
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
            "temperature": 0.7, "max_tokens": 800
        }
        try:
            cevap = oturum.post(url, json=veri, headers=headers, timeout=15)
            if cevap.status_code == 200:
                return cevap.json()["choices"][0]["message"]["content"]
        except Exception: pass
    return "Yapay zeka şu an yanıt üretemedi."

def gemini_gorsel_sor(resim_bytes, mime_type="image/jpeg", soru="Fotoğraftaki soruyu adım adım çöz.", sistem_mesaji="Sen Süper Hoca'sın."):
    """
    ÇİFT MOTORLU ZIRH:
    1. Önce OpenRouter dener.
    2. Olmazsa arka planda Gemini dener.
    3. Alınan sonucu Groq ile ışık hızında Türkçe çözüme dönüştürür!
    """
    kucuk_resim = _resmi_optimize_et(resim_bytes)
    b64_data = base64.b64encode(kucuk_resim).decode("utf-8")
    ham_analiz = ""

    # 1. PLAN: OpenRouter
    or_key = openrouter_anahtari_al()
    if or_key:
        try:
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
                        {"type": "text", "text": "Describe all math equations, text, choices, and solve this question."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_data}"}}
                    ]
                }],
                "max_tokens": 800
            }
            res_or = oturum.post("https://openrouter.ai/api/v1/chat/completions", json=veri_or, headers=headers_or, timeout=25)
            if res_or.status_code == 200:
                msg = res_or.json()["choices"][0]["message"]
                ham_analiz = msg.get("content") or msg.get("reasoning") or ""
        except Exception:
            pass

    # 2. PLAN: Eğer OpenRouter geciktiyse hemen Gemini devreye girsin
    gem_key = gemini_anahtari_al()
    if not ham_analiz.strip() and gem_key:
        try:
            url_gem = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={gem_key}"
            veri_gem = {
                "contents": [{
                    "parts": [
                        {"text": "Bu fotoğraftaki soruyu, şıkları ve denklemleri oku, adım adım Türkçe çöz."},
                        {"inlineData": {"mimeType": "image/jpeg", "data": b64_data}}
                    ]
                }]
            }
            res_gem = oturum.post(url_gem, json=veri_gem, headers={"Content-Type": "application/json"}, timeout=25)
            if res_gem.status_code == 200:
                ham_analiz = res_gem.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass

    # Eğer iki motor da bir şey çıkaramadıysa
    if not ham_analiz.strip():
        return "Fotoğraf net okunamadı veya sunucu yoğun. Lütfen soruyu daha aydınlık bir ortamda, dik ve net çekip tekrar deneyin."

    # 3. ADIM: Sonucu bizim süper hızlı Groq ile Türkçe çözüme dök
    prompt = (
        f"Öğrencinin fotoğrafından şu soru bilgileri çıkarıldı:\n{ham_analiz}\n\n"
        f"Lütfen bir Süper Hoca olarak bu soruyu öğrenciye adım adım, çok net, anlaşılır ve samimi bir Türkçe ile çöz. "
        f"Doğru seçeneği açıkça belirt ve soruyla ilgili önemli bir ipucu ver."
    )
    return gemini_sor(prompt, "Sen Süper Hoca'sın. Sınav sorularını adım adım net ve motive edici çözen uzman bir öğretmensin.")