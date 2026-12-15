import json, datetime
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import bellek, efekt, kocluk, analiz, pratik, ekstra, kamera, gemini
from beyin import beyin
import sayfa1, sayfa2

st.set_page_config(page_title="Süper Hoca AI", page_icon="⚡",
                   layout="wide", initial_sidebar_state="expanded")

# --- ULTRA SİBER KOKPİT & HOLOGRAFİK MENÜ MOTORU ---
SİBER_EFEKT_CSS = """
<style>
/* 1. SİBER KOORDİNAT ARKA PLANI */
.stApp {
    background-color: #060913 !important;
    background-image: 
        linear-gradient(to right, rgba(59, 130, 246, 0.06) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(59, 130, 246, 0.06) 1px, transparent 1px),
        radial-gradient(circle at 15% 15%, rgba(59, 130, 246, 0.22) 0%, transparent 45%),
        radial-gradient(circle at 85% 85%, rgba(245, 158, 11, 0.18) 0%, transparent 45%),
        radial-gradient(circle at 50% 50%, rgba(139, 92, 246, 0.14) 0%, transparent 60%) !important;
    background-size: 38px 38px, 38px 38px, 100% 100%, 100% 100%, 100% 100% !important;
    color: #F8FAFC !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}

/* 2. MENÜ AÇMA / KAPAMA BUTONU */
header[data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stSidebarCollapseButton"] button {
    background: linear-gradient(135deg, #1E40AF, #7C3AED) !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
    box-shadow: 0 0 15px rgba(59, 130, 246, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.25) !important;
}

/* 3. SOL MENÜ SİBER PANELİ */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(8, 13, 26, 0.96) 0%, rgba(5, 8, 16, 0.98) 100%) !important;
    border-right: 1px solid rgba(59, 130, 246, 0.3) !important;
    box-shadow: 10px 0 30px rgba(0, 0, 0, 0.5) !important;
    backdrop-filter: blur(16px) !important;
}

/* 4. CANLI RADAR VE EKOLAYZER */
@keyframes cyber-pulse {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.8); }
    70% { box-shadow: 0 0 0 12px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}
.online-pulse {
    display: inline-block;
    width: 10px;
    height: 10px;
    background-color: #10B981;
    border-radius: 50%;
    margin-right: 8px;
    animation: cyber-pulse 1.6s infinite;
}
@keyframes eq-dance {
    0%, 100% { height: 4px; }
    50% { height: 18px; }
}
.eq-container {
    display: inline-flex;
    align-items: flex-end;
    gap: 3px;
    height: 18px;
    margin-left: 8px;
}
.eq-bar {
    width: 3px;
    background: linear-gradient(to top, #3B82F6, #F59E0B);
    border-radius: 2px;
    animation: eq-dance 1.2s ease-in-out infinite;
}
.eq-bar:nth-child(2) { animation-delay: 0.2s; }
.eq-bar:nth-child(3) { animation-delay: 0.4s; }
.eq-bar:nth-child(4) { animation-delay: 0.1s; }

/* 5. =================== HOLOGRAFİK SİBER MENÜ BUTONLARI =================== */
/* Standart yuvarlak radyo ikonlarını tamamen kaldır */
div[data-testid="stRadio"] > label {
    display: none !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 7px !important;
    display: flex !important;
    flex-direction: column !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] > label {
    background: rgba(15, 23, 42, 0.65) !important;
    border: 1px solid rgba(59, 130, 246, 0.18) !important;
    border-radius: 12px !important;
    padding: 10px 16px !important;
    margin: 0 !important;
    cursor: pointer !important;
    transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1) !important;
    display: flex !important;
    align-items: center !important;
    position: relative !important;
    overflow: hidden !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25) !important;
}
/* Radyonun kendi iç dairesini gizle */
div[data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child {
    display: none !important;
}
/* Menü Yazısı */
div[data-testid="stRadio"] div[role="radiogroup"] > label div[data-testid="stMarkdownContainer"] p {
    font-size: 13.5px !important;
    font-weight: 700 !important;
    color: #CBD5E1 !important;
    letter-spacing: 0.4px !important;
    margin: 0 !important;
    transition: color 0.2s ease !important;
}

/* MENÜ ÜZERİNE GELİNDİĞİNDE (HOVER: SAĞA KAY VE PARLA) */
div[data-testid="stRadio"] div[role="radiogroup"] > label:hover {
    transform: translateX(6px) !important;
    background: linear-gradient(90deg, rgba(30, 58, 138, 0.45) 0%, rgba(15, 23, 42, 0.85) 100%) !important;
    border-color: #38BDF8 !important;
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.35), inset 0 0 10px rgba(56, 189, 248, 0.1) !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] > label:hover div[data-testid="stMarkdownContainer"] p {
    color: #38BDF8 !important;
    text-shadow: 0 0 8px rgba(56, 189, 248, 0.6) !important;
}

/* SEÇİLİ / AKTİF OLAN MENÜ (NEON HOLOGRAM KİLİDİ) */
div[data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(37, 99, 235, 0.38) 0%, rgba(245, 158, 11, 0.18) 100%) !important;
    border: 1px solid #38BDF8 !important;
    border-left: 5px solid #F59E0B !important;
    transform: translateX(8px) !important;
    box-shadow: 0 0 25px rgba(56, 189, 248, 0.4), inset 0 0 15px rgba(245, 158, 11, 0.15) !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) div[data-testid="stMarkdownContainer"] p {
    color: #FFFFFF !important;
    font-weight: 900 !important;
    text-shadow: 0 0 12px rgba(245, 158, 11, 0.8), 0 0 20px rgba(56, 189, 248, 0.6) !important;
}

/* 6. HOLOGRAM VE KAYAN IŞIK EFEKTLİ KARTLAR */
.kart {
    background: linear-gradient(135deg, rgba(20, 30, 52, 0.65), rgba(10, 16, 32, 0.85)) !important;
    border: 1px solid rgba(59, 130, 246, 0.2) !important;
    border-top: 2px solid #38BDF8 !important;
    border-radius: 18px !important;
    padding: 20px 24px !important;
    margin-bottom: 16px !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4), inset 0 0 15px rgba(56, 189, 248, 0.05) !important;
    position: relative;
    overflow: hidden;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
.kart::before {
    content: '';
    position: absolute;
    top: 0; left: -150%;
    width: 80%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.08), transparent);
    transform: skewX(-25deg);
    transition: 0.6s ease;
}
.kart:hover::before {
    left: 180%;
}
.kart:hover {
    transform: translateY(-4px) scale(1.015) !important;
    border-top-color: #F59E0B !important;
    border-color: rgba(245, 158, 11, 0.4) !important;
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5), 0 0 25px rgba(56, 189, 248, 0.25) !important;
}
.kart .b1 {
    font-size: 11.5px !important;
    font-weight: 800 !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    color: #94A3B8 !important;
    display: block !important;
    margin-bottom: 8px !important;
}
.kart .b2 {
    font-size: 30px !important;
    font-weight: 900 !important;
    background: linear-gradient(135deg, #FFFFFF 20%, #38BDF8 65%, #F59E0B 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    display: block !important;
    text-shadow: 0 0 20px rgba(56, 189, 248, 0.4) !important;
}
.kart .b3 {
    font-size: 11px !important;
    font-weight: 700 !important;
    color: #38BDF8 !important;
    background: rgba(56, 189, 248, 0.12) !important;
    border: 1px solid rgba(56, 189, 248, 0.35) !important;
    padding: 3px 12px !important;
    border-radius: 20px !important;
    display: inline-block !important;
    margin-top: 10px !important;
}

/* 7. DİJİTAL NEON BUTONLAR */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563EB 0%, #7C3AED 50%, #F59E0B 100%) !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
    font-size: 15px !important;
    border-radius: 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    padding: 12px 28px !important;
    box-shadow: 0 0 20px rgba(37, 99, 235, 0.45), 0 0 35px rgba(245, 158, 11, 0.25) !important;
    transition: all 0.25s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 0 30px rgba(245, 158, 11, 0.6) !important;
}

/* 8. LAZER İLERLEME ÇUBUĞU */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #3B82F6 0%, #10B981 50%, #F59E0B 100%) !important;
    box-shadow: 0 0 15px rgba(16, 185, 129, 0.6) !important;
    border-radius: 10px !important;
}
</style>
"""
st.markdown(SİBER_EFEKT_CSS, unsafe_allow_html=True)

try:
    G = ({"width": "stretch"} if tuple(map(int, st.__version__.split(".")[:2])) >= (1, 49) else {"use_container_width": True})
except Exception:
    G = {"use_container_width": True}

TEMA = {
    "Cyber HUD": ("#3B82F6", "#F59E0B", "#111827", "#070A12", "#2563EB")
}
PALET = ["#3B82F6", "#F59E0B", "#10B981", "#8B5CF6",
         "#EC4899", "#06B6D4", "#F97316", "#14B8A6"]
SOZ = ["Sistem devrede. Bugün çözdüğün her soru hedefini bir adım daha yaklaştırıyor. ⚡",
       "Hata yapmaktan korkma; algoritmalar da hatalarından öğrenir. Zihnini açık tut! 🧠",
       "Disiplin, gelecekteki başarın için yaptığın en değerli yatırımdır. 🚀",
       "Süper Hoca Kokpiti hazır! Bugün sınırlarını zorlamaya var mısın? 🎓"]
DERS = {"YKS-TYT": ["Turkce", "Matematik", "Fen", "Sosyal"],
        "YKS-AYT": ["Matematik", "Fizik", "Kimya", "Biyoloji", "Edebiyat"],
        "KPSS": ["Turkce", "Matematik", "Tarih", "Cografya", "Vatandaslik"],
        "EYT": ["Kelime", "Gramer", "Okuma", "Dinleme"],
        "UNIVERSITE": ["Bolum Dersi", "Genel Kultur", "Dil"]}
KATEGORI = ["Genel", "Matematik", "Turkce", "Fen", "Sosyal",
            "Formul", "Kelime", "Hata Defteri"]
SINAVLAR = list(kocluk.KONULAR)

SAYFALAR = ["Ana Sayfa", "Program", "Bugun", "Konular", "Tekrar",
            "Soru Takibi", "Pomodoro", "Gunluk Durum", "Notlar",
            "Soru Coz", "Hizli Quiz", "Kartlar", "Soru Uret",
            "Sinav Modu", "Net Takibi", "Puan Hesapla",
            "Hata Defteri", "Haftalik Rapor", "Basarilarim",
            "Hocaya Sor", "Yapay Zeka", "Performans", "Ayarlar"]

ADLAR = {"Ana Sayfa": "⚡ Komuta Merkezi", "Program": "📅 Haftalık Plan",
         "Bugun": "🎯 Günlük Hedef", "Konular": "📚 Konu Ağacı", "Tekrar": "🔄 Akıllı Bellek",
         "Soru Takibi": "📊 İlerleme Analizi", "Pomodoro": "⏱️ Derin Odak (HUD)",
         "Gunluk Durum": "🌟 Enerji Seviyesi", "Notlar": "📝 Dijital Notlar",
         "Soru Coz": "📸 Yapay Zeka Soru Çözücü", "Hizli Quiz": "🎯 Anlık Quiz Simülasyonu",
         "Kartlar": "🃏 Nöron Kartları", "Soru Uret": "✨ Otomatik Soru Jeneratörü",
         "Sinav Modu": "⏳ Sınav Simülatörü", "Net Takibi": "📈 Net Analizörü",
         "Puan Hesapla": "🧮 Puan Motoru", "Hata Defteri": "📕 Hata Tarayıcı",
         "Haftalik Rapor": "📋 AI Haftalık Karnesi", "Basarilarim": "🏆 Rozetler & XP",
         "Hocaya Sor": "💬 Süper Hoca AI (Canlı)", "Yapay Zeka": "🤖 Çekirdek Durumu",
         "Performans": "⚡ Bellek & Hız HUD", "Ayarlar": "⚙️ Sistem Ayarları"}

DOSYA = Path(__file__).resolve().with_name("veriler.json")
bellek.DOSYA = str(DOSYA)

def bos():
    return {"plan": {}, "log": [], "denemeler": [], "notlar": [],
            "pomodoro": [], "sinav": "YKS-TYT", "saat": 4, "hedef": 0,
            "isim": "", "tema": "Cyber HUD", "model": "qwen2.5:3b",
            "hafif": False}

if DOSYA.exists():
    try:
        json.loads(DOSYA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        DOSYA.write_text("{}", encoding="utf-8")

H = [kocluk.hazirla, analiz.hazirla, pratik.hazirla,
     ekstra.hazirla, kamera.hazirla]
veri = bellek.yukle(bos, H)
for k, x in bos().items():
    veri.setdefault(k, x)
for f in H:
    veri = f(veri)

def kaydet(d=None, zorla=False):
    bellek.kaydet(d if d is not None else veri, zorla)

def log(d, m):
    d["log"].append({"tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), "islem": m})

if "gun" not in st.session_state:
    st.session_state["gun"] = datetime.date.today().isoformat()
    kocluk.seri_guncelle(veri)
    kaydet(veri)

ANA, ACIK, PANEL, ARKA, KENAR = TEMA["Cyber HUD"]

def kart(b, d, a=""):
    m = "<div class='kart'><span class='b1'>" + str(b) + "</span><span class='b2'>" + str(d) + "</span>"
    if a:
        m += "<span class='b3'>" + str(a) + "</span>"
    st.markdown(m + "</div>", unsafe_allow_html=True)

def ciz(f, h):
    f.update_layout(height=h, template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC"))
    return f

def cizgi(x, y):
    return go.Figure(go.Scatter(x=x, y=y, mode="lines+markers", line=dict(color="#38BDF8", width=3)))

def sutun(x, y):
    return go.Figure(go.Bar(x=x, y=y, text=y, textposition="outside", marker=dict(color=PALET), width=0.52))

@st.cache_data(ttl=30, show_spinner=False)
def ml():
    try:
        return beyin.modeller()
    except Exception:
        return []

beyin.model = veri["model"]
beyin.notlari_yukle(veri["notlar"])
MODELLER = ml()

try:
    YAPAY_ZEKA_AKTIF = gemini.gemini_hazir_mi()
except Exception:
    YAPAY_ZEKA_AKTIF = False

AI_OLLAMA = bool(MODELLER and (beyin.model in MODELLER))
AI = AI_OLLAMA or YAPAY_ZEKA_AKTIF

BUGUN = datetime.date.today().strftime("%d/%m/%Y")
KALAN = kocluk.kalan_gun(veri)

if "sec" not in st.session_state:
    st.session_state.sec = "Ana Sayfa"

with st.sidebar:
    st.markdown("""
        <div style='margin-bottom:14px;'>
            <div style='display:flex; align-items:center;'>
                <h2 style='color:#F59E0B; margin:0; font-size:24px; font-weight:900; letter-spacing:-0.5px;'>⚡ SÜPER HOCA AI</h2>
                <div class='eq-container'>
                    <div class='eq-bar'></div>
                    <div class='eq-bar'></div>
                    <div class='eq-bar'></div>
                    <div class='eq-bar'></div>
                </div>
            </div>
            <div style='font-size:11.5px; color:#94A3B8; margin-top:5px; font-weight:600; letter-spacing:0.5px;'>
                <span class='online-pulse'></span>KOKPİT ÇEVRİMİÇİ • NPU AKTİF
            </div>
        </div>
    """, unsafe_allow_html=True)

    if YAPAY_ZEKA_AKTIF:
        st.markdown("<div style='background:rgba(16,185,129,0.12); border:1px solid #10B981; border-radius:10px; padding:6px 12px; font-size:11.5px; color:#10B981; font-weight:800; letter-spacing:0.4px;'>⚡ GROQ ULTRA NPU (2.7s)</div>", unsafe_allow_html=True)
    elif AI_OLLAMA:
        st.success("💻 Yerel AI Aktif (Ollama)")
    else:
        st.info("☁️ Bulut Motoru Devrede")

    st.divider()
    st.radio("Menü", SAYFALAR, key="sec", format_func=lambda x: ADLAR.get(x, x))

sayfa = st.session_state.sec
plan = veri["plan"]
bitti = len([1 for g in plan.values() if g["durum"]])
tum = len(plan)
yuzde = int(bitti * 100 / tum) if tum else 0

st.markdown(f"<h1 style='font-size:28px; font-weight:900; letter-spacing:-0.5px; margin-bottom:18px;'>{ADLAR.get(sayfa, sayfa)}</h1>", unsafe_allow_html=True)

C = dict(veri=veri, kaydet=kaydet, log=log, kart=kart, ciz=ciz,
         cizgi=cizgi, sutun=sutun, G=G, ANA=ANA, ACIK=ACIK,
         PANEL=PANEL, PALET=PALET, SOZ=SOZ, DERS=DERS,
         SINAVLAR=SINAVLAR, KATEGORI=KATEGORI, TEMA=TEMA,
         BUGUN=BUGUN, KALAN=KALAN, AI=AI, AI_OLLAMA=AI_OLLAMA,
         GEMINI_HAZIR=YAPAY_ZEKA_AKTIF, MODELLER=MODELLER,
         beyin=beyin, efekt=efekt, bitti=bitti, tum=tum,
         yuzde=yuzde, bos=bos, ACIK_MI=AI)

if sayfa in ("Ana Sayfa", "Program", "Bugun", "Notlar", "Net Takibi", "Pomodoro"):
    sayfa1.goster(sayfa, C)
elif sayfa in ("Hocaya Sor", "Soru Uret", "Yapay Zeka", "Performans", "Ayarlar"):
    sayfa2.goster(sayfa, C)
elif sayfa == "Konular":
    kocluk.sayfa_konular(veri, kaydet, kart, G)
elif sayfa == "Tekrar":
    analiz.sayfa_tekrar(veri, kaydet, kart, G)
elif sayfa == "Soru Takibi":
    kocluk.sayfa_soru(veri, kaydet, kart, G, ANA, ciz)
elif sayfa == "Gunluk Durum":
    ekstra.sayfa_durum(veri, kaydet, kart, G, beyin, ciz, ANA)
elif sayfa == "Soru Coz":
    kamera.sayfa(veri, kaydet, kart, G, beyin, efekt)
elif sayfa == "Hizli Quiz":
    pratik.sayfa_quiz(veri, kaydet, kart, G, beyin, ciz, ANA)
elif sayfa == "Kartlar":
    pratik.sayfa_kart(veri, kaydet, kart, G, beyin)
elif sayfa == "Sinav Modu":
    ekstra.sayfa_sinav_modu(veri, kaydet, kart, G, efekt, PANEL, ACIK)
elif sayfa == "Puan Hesapla":
    d = st.number_input("Dogru", 0, 200, 0)
    y = st.number_input("Yanlis", 0, 200, 0)
    st.write("Net:", round(d - y / 4, 2))
elif sayfa == "Hata Defteri":
    analiz.sayfa_hata(veri, kaydet, kart, G, ciz, beyin, ANA, PALET)
elif sayfa == "Haftalik Rapor":
    analiz.sayfa_rapor(veri, kart, G, ciz, beyin, ANA)
elif sayfa == "Basarilarim":
    kocluk.sayfa_basari(veri, kart, G)