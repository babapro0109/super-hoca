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
    """Ağır fotoğrafları hafifleterek sunucuya 1 saniyede ulaşmasını sağlar."""
    try:
        img = Image.open(io.BytesIO(resim_bytes)).convert("RGB")
        img.thumbnail((max_boyut, max_boyut), Image.Resampling.LANCZOS)
        cikis = io.BytesIO()
        img.save(cikis, format="JPEG", quality=75, optimize=True)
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
    GARANTİLİ VE YEDEKLİ FOTOĞRAF ÇÖZÜCÜ (50 Saniye Genişletilmiş Süre)
    """
    kucuk_resim = _resmi_optimize_et(resim_bytes)
    b64_data = base64.b64encode(kucuk_resim).decode("utf-8")

    # 1. DENEME: Google Gemini Flash (En iyi Türkçe matematik çözücüsü)
    gem_key = gemini_anahtari_al()
    if gem_key:
        url_gem = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={gem_key}"
        tam_talimat = f"{sistem_mesaji}\n\nÖğrencinin Talebi: {soru}\nFotoğraftaki soruyu ve şıklarını dikkatle oku, doğru seçeneği belirt ve adım adım Türkçe çözümü yaz."
        veri_gem = {
            "contents": [{
                "parts": [
                    {"text": tam_talimat},
                    {"inlineData": {"mimeType": "image/jpeg", "data": b64_data}}
                ]
            }],
            "generationConfig": {"maxOutputTokens": 1000, "temperature": 0.2}
        }
        # 503 verirse arkada 2.5 saniye bekleyip bir kez daha dener:
        for deneme in range(2):
            try:
                res_gem = oturum.post(url_gem, json=veri_gem, headers={"Content-Type": "application/json"}, timeout=45)
                if res_gem.status_code == 200:
                    metin = res_gem.json()["candidates"][0]["content"]["parts"][0]["text"]
                    if metin and len(metin.strip()) > 15:
                        return metin.strip()
                elif res_gem.status_code in (503, 429):
                    time.sleep(2.5)
                    continue
            except Exception:
                time.sleep(1.5)

    # 2. DENEME: OpenRouter Vision (Yedek Güç)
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
                        {"type": "text", "text": "Describe all math equations, text, choices, and solve this question step by step."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_data}"}}
                    ]
                }],
                "max_tokens": 800
            }
            res_or = oturum.post("https://openrouter.ai/api/v1/chat/completions", json=veri_or, headers=headers_or, timeout=45)
            if res_or.status_code == 200:
                msg = res_or.json()["choices"][0]["message"]
                ham = msg.get("content") or msg.get("reasoning") or ""
                if ham.strip():
                    prompt_groq = (
                        f"Bir sınav sorusu fotoğrafından şu soru bilgileri çıkarıldı:\n{ham}\n\n"
                        f"Lütfen bir Süper Hoca olarak bu soruyu öğrenciye adım adım, çok net, anlaşılır ve samimi bir Türkçe ile çöz. "
                        f"Doğru seçeneği açıkça belirt ve önemli bir püf noktası ver."
                    )
                    return gemini_sor(prompt_groq, "Sen Süper Hoca'sın. Sınav sorularını adım adım net çözen öğretmensin.")
        except Exception:
            pass

    return "Fotoğraf şu an yoğunluk nedeniyle analiz edilemedi. Lütfen 3-5 saniye sonra tekrar deneyin veya soruyu 'Hocaya Sor' sayfasına yazarak sorun."