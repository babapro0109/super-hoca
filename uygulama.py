import json, datetime
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import bellek, efekt, kocluk, analiz, pratik, ekstra, kamera, gemini
from beyin import beyin
import sayfa1, sayfa2

st.set_page_config(page_title="Süper Hoca AI", page_icon="⚡",
                   layout="wide", initial_sidebar_state="expanded")

# --- YENİ NESİL DİJİTAL KOMUTA MERKEZİ TASARIMI (CYBER HUD & GLASS) ---
DIJITAL_SISTEM_CSS = """
<style>
/* 1. DERİN SİBER UZAY ARKA PLANI */
.stApp {
    background: radial-gradient(circle at 10% 20%, rgba(37, 99, 235, 0.18) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(245, 158, 11, 0.15) 0%, transparent 40%),
                radial-gradient(circle at 50% 50%, rgba(139, 92, 246, 0.12) 0%, transparent 60%),
                #070a12 !important;
    color: #F8FAFC !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}

/* 2. MENÜ BUTONU (SİBER NEON BUTON) */
header[data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stSidebarCollapseButton"] button {
    background: linear-gradient(135deg, #2563EB, #7C3AED) !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
    box-shadow: 0 0 15px rgba(124, 58, 237, 0.5) !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
}

/* 3. SOL SİBER PANEL */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(11, 17, 32, 0.95) 0%, rgba(7, 10, 18, 0.98) 100%) !important;
    border-right: 1px solid rgba(59, 130, 246, 0.25) !important;
    backdrop-filter: blur(12px) !important;
}

/* 4. CANLI RADAR / NABIZ EFEKTİ (ONLINE DOT) */
@keyframes cyber-pulse {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
    70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}
.online-pulse {
    display: inline-block;
    width: 10px;
    height: 10px;
    background-color: #10B981;
    border-radius: 50%;
    margin-right: 8px;
    animation: cyber-pulse 1.8s infinite;
}

/* 5. BUZLU CAM VE NEON PARILTI KARTLARI (.kart) */
.kart {
    background: rgba(17, 24, 39, 0.65) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-left: 4px solid #3B82F6 !important;
    border-radius: 16px !important;
    padding: 18px 22px !important;
    margin-bottom: 15px !important;
    backdrop-filter: blur(10px) !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    position: relative;
    overflow: hidden;
}
.kart:hover {
    transform: translateY(-4px) scale(1.01) !important;
    border-left: 4px solid #F59E0B !important;
    box-shadow: 0 12px 40px rgba(59, 130, 246, 0.25), 0 0 15px rgba(245, 158, 11, 0.2) !important;
}
.kart .b1 {
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 1.2px !important;
    text-transform: uppercase !important;
    color: #94A3B8 !important;
    display: block !important;
    margin-bottom: 6px !important;
}
.kart .b2 {
    font-size: 28px !important;
    font-weight: 900 !important;
    background: linear-gradient(135deg, #FFFFFF 0%, #38BDF8 60%, #F59E0B 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    display: block !important;
    letter-spacing: -0.5px !important;
}
.kart .b3 {
    font-size: 11px !important;
    font-weight: 600 !important;
    color: #38BDF8 !important;
    background: rgba(56, 189, 248, 0.15) !important;
    border: 1px solid rgba(56, 189, 248, 0.3) !important;
    padding: 3px 12px !important;
    border-radius: 20px !important;
    display: inline-block !important;
    margin-top: 8px !important;
    text-transform: uppercase !important;
}

/* 6. DİJİTAL NEON BUTONLAR */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563EB 0%, #7C3AED 50%, #F59E0B 100%) !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
    font-size: 15px !important;
    letter-spacing: 0.5px !important;
    border-radius: 14px !important;
    border: none !important;
    padding: 12px 28px !important;
    box-shadow: 0 0 20px rgba(37, 99, 235, 0.45) !important;
    transition: all 0.25s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 0 25px rgba(245, 158, 11, 0.6) !important;
}
.stButton > button:not([kind="primary"]) {
    background: rgba(17, 24, 39, 0.8) !important;
    color: #E2E8F0 !important;
    border-radius: 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    backdrop-filter: blur(8px) !important;
}
.stButton > button:not([kind="primary"]):hover {
    border-color: #38BDF8 !important;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.3) !important;
    color: #38BDF8 !important;
}

/* 7. FÜTÜRİSTİK SOHBET BALONLARI */
[data-testid="stChatMessage"] {
    background: rgba(17, 24, 39, 0.75) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 18px !important;
    padding: 16px 20px !important;
    margin-bottom: 14px !important;
    backdrop-filter: blur(8px) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    border-left: 4px solid #10B981 !important;
    box-shadow: 0 4px 20px rgba(16, 185, 129, 0.1) !important;
}

/* 8. SİBER METİN KUTULARI */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
    background: rgba(11, 17, 32, 0.85) !important;
    border: 1px solid rgba(59, 130, 246, 0.35) !important;
    border-radius: 14px !important;
    color: #FFFFFF !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #38BDF8 !important;
    box-shadow: 0 0 15px rgba(56, 189, 248, 0.4) !important;
}
</style>
"""
st.markdown(DIJITAL_SISTEM_CSS, unsafe_allow_html=True)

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
        <div style='margin-bottom:12px;'>
            <h2 style='color:#F59E0B; margin:0; font-size:24px; font-weight:800; letter-spacing:-0.5px;'>⚡ SÜPER HOCA AI</h2>
            <div style='font-size:12px; color:#94A3B8; margin-top:4px;'>
                <span class='online-pulse'></span>SİSTEM AKTİF • CANLI KOKPİT
            </div>
        </div>
    """, unsafe_allow_html=True)

    if YAPAY_ZEKA_AKTIF:
        st.markdown("<div style='background:rgba(16,185,129,0.12); border:1px solid #10B981; border-radius:10px; padding:6px 12px; font-size:12px; color:#10B981; font-weight:700;'>⚡ Groq NPU & OCR Aktif (2.7s)</div>", unsafe_allow_html=True)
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

st.markdown(f"<h1 style='font-size:28px; font-weight:800; letter-spacing:-0.5px; margin-bottom:20px;'>{ADLAR.get(sayfa, sayfa)}</h1>", unsafe_allow_html=True)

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