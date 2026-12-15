import json, datetime
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import bellek, efekt, kocluk, analiz, pratik, ekstra, kamera, gemini
from beyin import beyin
import sayfa1, sayfa2

st.set_page_config(page_title="Süper Hoca", page_icon="🎓",
                   layout="wide", initial_sidebar_state="expanded")

# --- İÇ AÇICI, RENKLİ VE MODERN TASARIM MOTORU ---
MODERN_RENKLI_CSS = """
<style>
/* 1. FERAH VE CANLI ARKA PLAN (Karanlık havayı yok eder) */
.stApp {
    background: radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.12) 0px, transparent 50%),
                radial-gradient(at 100% 0%, rgba(245, 158, 11, 0.15) 0px, transparent 50%),
                radial-gradient(at 50% 100%, rgba(16, 185, 129, 0.10) 0px, transparent 50%),
                #0b0f19 !important;
    color: #F8FAFC !important;
}

/* 2. MENÜ AÇMA / KAPAMA BUTONUNU KORU VE CANLANDIR */
header[data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stSidebarCollapseButton"] button {
    background: linear-gradient(135deg, #3B82F6, #F59E0B) !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4) !important;
    border: none !important;
}

/* 3. SOL MENÜ: ŞIK SİYAH/LACİVERT VE SARI/MAVİ PARILTI */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1527 0%, #080c16 100%) !important;
    border-right: 1px solid rgba(59, 130, 246, 0.2) !important;
}

/* 4. RENGARENK VE MODERN KARTLAR (.kart) */
.kart {
    background: linear-gradient(145deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.95)) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-top: 3px solid #3B82F6 !important;
    border-radius: 18px !important;
    padding: 18px 22px !important;
    margin-bottom: 15px !important;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3), 0 0 15px rgba(59, 130, 246, 0.1) !important;
    transition: all 0.25s ease-in-out !important;
}
.kart:hover {
    transform: translateY(-3px) !important;
    border-top: 3px solid #F59E0B !important;
    box-shadow: 0 15px 30px -5px rgba(0, 0, 0, 0.4), 0 0 20px rgba(245, 158, 11, 0.2) !important;
}
.kart .b1 {
    font-size: 13px !important;
    font-weight: 700 !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    color: #94A3B8 !important;
    display: block !important;
    margin-bottom: 6px !important;
}
.kart .b2 {
    font-size: 26px !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, #FFFFFF 30%, #F59E0B 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    display: block !important;
}
.kart .b3 {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #38BDF8 !important;
    background: rgba(56, 189, 248, 0.12) !important;
    padding: 3px 10px !important;
    border-radius: 20px !important;
    display: inline-block !important;
    margin-top: 8px !important;
}

/* 5. GÖZ ALICI CANLI BUTONLAR (MAVİ & SARI GEÇİŞLİ) */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563EB 0%, #3B82F6 50%, #F59E0B 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    border-radius: 14px !important;
    border: none !important;
    padding: 10px 24px !important;
    box-shadow: 0 4px 15px rgba(37, 99, 235, 0.35) !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 6px 20px rgba(245, 158, 11, 0.45) !important;
}
.stButton > button:not([kind="primary"]) {
    background: rgba(30, 41, 59, 0.7) !important;
    color: #E2E8F0 !important;
    border-radius: 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
}
.stButton > button:not([kind="primary"]):hover {
    border-color: #38BDF8 !important;
    color: #38BDF8 !important;
}

/* 6. CHAT MESAJLARI (HOCAYA SOR ALANI) */
[data-testid="stChatMessage"] {
    background: rgba(30, 41, 59, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    padding: 14px 18px !important;
    margin-bottom: 12px !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    border-left: 4px solid #F59E0B !important;
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9)) !important;
}

/* 7. FORM KUTULARI VE GİRDİ ALANLARI */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
    background: rgba(15, 23, 42, 0.8) !important;
    border: 1px solid rgba(59, 130, 246, 0.3) !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #F59E0B !important;
    box-shadow: 0 0 10px rgba(245, 158, 11, 0.3) !important;
}
</style>
"""
st.markdown(MODERN_RENKLI_CSS, unsafe_allow_html=True)

try:
    G = ({"width": "stretch"} if tuple(map(int, st.__version__.split(".")[:2])) >= (1, 49) else {"use_container_width": True})
except Exception:
    G = {"use_container_width": True}

TEMA = {
    "Enerji & Odak": ("#3B82F6", "#F59E0B", "#1E293B", "#0B0F19", "#2563EB"),
    "Pudra Pembesi": ("#F4AAC6", "#FFDEEB", "#684455", "#4F3442", "#563648"),
    "Gece Mavisi": ("#6D8EFF", "#A8BCFF", "#171C28", "#0C0F16", "#11151F"),
    "Zumrut": ("#4ADE80", "#8CEFAF", "#13201A", "#0A100D", "#0E1813")
}
PALET = ["#3B82F6", "#F59E0B", "#10B981", "#EC4899",
         "#8B5CF6", "#06B6D4", "#F97316", "#14B8A6"]
SOZ = ["Bugün yaptığın küçük bir tekrar, yarın hayalindeki üniversiteyi getirir. ✨",
       "Zor sorular seni korkutmasın; her yanlış, doğruya giden en güçlü adımdır. 🔥",
       "Disiplin, canın istemediğinde bile o masaya oturabilme gücüdür. 🚀",
       "Kendine inan! Süper Hoca her adımda seninle. 🎓"]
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
            "Hocaya Sor", "Yapay Zeka", "Performans", "Gorunum", "Ayarlar"]
ADLAR = {"Ana Sayfa": "🏠 Ana Sayfa", "Program": "📅 Haftalık Program",
         "Bugun": "⚡ Bugün Ne Var?", "Konular": "📚 Konu Takibi", "Tekrar": "🔄 Akıllı Tekrar",
         "Soru Takibi": "📊 Soru Takibi", "Pomodoro": "⏱️ Odaklan (Pomodoro)",
         "Gunluk Durum": "🌟 Günlük Durum", "Notlar": "📝 Ders Notlarım",
         "Soru Coz": "📸 Fotoğraftan Soru Çöz", "Hizli Quiz": "🎯 Hızlı Quiz",
         "Kartlar": "🃏 Hafıza Kartları", "Soru Uret": "✨ Soru Üretici",
         "Sinav Modu": "⏳ Sınav Simülatörü", "Net Takibi": "📈 Net Takibi",
         "Puan Hesapla": "🧮 Net & Puan Hesapla", "Hata Defteri": "📕 Hata Defterim",
         "Haftalik Rapor": "📋 Haftalık Karne", "Basarilarim": "🏆 Başarı Rozetlerim",
         "Hocaya Sor": "💬 Hocaya Sor (AI)", "Yapay Zeka": "🤖 Yapay Zeka Durumu",
         "Performans": "⚡ Hız & Bellek",
         "Gorunum": "🎨 Tema Seçimi", "Ayarlar": "⚙️ Ayarlar"}

DOSYA = Path(__file__).resolve().with_name("veriler.json")
bellek.DOSYA = str(DOSYA)

def bos():
    return {"plan": {}, "log": [], "denemeler": [], "notlar": [],
            "pomodoro": [], "sinav": "YKS-TYT", "saat": 4, "hedef": 0,
            "isim": "", "tema": "Enerji & Odak", "model": "qwen2.5:3b",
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

ANA, ACIK, PANEL, ARKA, KENAR = TEMA.get(veri.get("tema", "Enerji & Odak"), TEMA["Enerji & Odak"])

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
    return go.Figure(go.Scatter(x=x, y=y, mode="lines+markers", line=dict(color="#3B82F6", width=3)))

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
    st.markdown("<h2 style='color:#F59E0B; margin-bottom:0;'>🎓 Süper Hoca</h2>", unsafe_allow_html=True)
    st.caption("✨ Kişisel Sınav Koçun & Soru Çözücü")
    if YAPAY_ZEKA_AKTIF:
        st.success("⚡ Bulut AI Aktif (Işık Hızında)")
    elif AI_OLLAMA:
        st.success("💻 Yerel AI Aktif (Ollama)")
    else:
        st.info("☁️ Bulut Modu Devrede")
    st.divider()
    st.radio("Menü", SAYFALAR, key="sec", format_func=lambda x: ADLAR.get(x, x))

sayfa = st.session_state.sec
plan = veri["plan"]
bitti = len([1 for g in plan.values() if g["durum"]])
tum = len(plan)
yuzde = int(bitti * 100 / tum) if tum else 0
st.header(ADLAR.get(sayfa, sayfa))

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
elif sayfa in ("Hocaya Sor", "Soru Uret", "Yapay Zeka", "Performans", "Gorunum", "Ayarlar"):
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