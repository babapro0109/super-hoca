import json, datetime
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import bellek, efekt, kocluk, analiz, pratik, ekstra, kamera, gemini
from beyin import beyin
import sayfa1, sayfa2

st.set_page_config(page_title="Süper Hoca", page_icon="book",
                   layout="wide", initial_sidebar_state="expanded")

try:
    G = ({"width": "stretch"} if tuple(map(int, st.__version__.split(".")[:2])) >= (1, 49) else {"use_container_width": True})
except Exception:
    G = {"use_container_width": True}

TEMA = {
    "Pudra Pembesi": ("#F4AAC6", "#FFDEEB", "#684455", "#4F3442", "#563648"),
    "Gece Mavisi": ("#6D8EFF", "#A8BCFF", "#171C28", "#0C0F16", "#11151F"),
    "Mor Gece": ("#B388FF", "#D4BBFF", "#1C1726", "#100D18", "#15111F"),
    "Gul Gecesi": ("#FF8FB1", "#FFB8CE", "#221720", "#120C11", "#180F16"),
    "Zumrut": ("#4ADE80", "#8CEFAF", "#13201A", "#0A100D", "#0E1813"),
    "Komur": ("#A5ADBB", "#D5DAE2", "#1B1B20", "#0D0D11", "#131318"),
}
PALET = ["#6D8EFF", "#C77DFF", "#4ECDC4", "#FFD166",
         "#FF8FA3", "#7BE495", "#64B5F6", "#FB923C"]
SOZ = ["Bugun yaptigin kucuk sey, yarin buyuk fark yaratacak.",
       "Her calistigin saat, hayalindeki hayata bir adim.",
       "Zor olan seyler, seni ozel yapar.",
       "Kendine inan, cunku sen cok sey basardin bile."]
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
ADLAR = {"Ana Sayfa": "Ana Sayfa", "Program": "Program",
         "Bugun": "Bugun", "Konular": "Konular", "Tekrar": "Tekrar",
         "Soru Takibi": "Soru Takibi", "Pomodoro": "Pomodoro",
         "Gunluk Durum": "Gunluk Durum", "Notlar": "Notlar",
         "Soru Coz": "Fotograftan Soru Coz", "Hizli Quiz": "Hizli Quiz",
         "Kartlar": "Kartlar", "Soru Uret": "Soru Uret",
         "Sinav Modu": "Sinav Modu", "Net Takibi": "Net Takibi",
         "Puan Hesapla": "Net Hesapla", "Hata Defteri": "Hata Defteri",
         "Haftalik Rapor": "Haftalik Rapor", "Basarilarim": "Basarilarim",
         "Hocaya Sor": "Hocaya Sor", "Yapay Zeka": "Yapay Zeka",
         "Performans": "Performans",
         "Gorunum": "Gorunum", "Ayarlar": "Ayarlar"}

DOSYA = Path(__file__).resolve().with_name("veriler.json")
bellek.DOSYA = str(DOSYA)

def bos():
    return {"plan": {}, "log": [], "denemeler": [], "notlar": [],
            "pomodoro": [], "sinav": "YKS-TYT", "saat": 4, "hedef": 0,
            "isim": "", "tema": "Gece Mavisi", "model": "qwen2.5:3b",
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

ANA, ACIK, PANEL, ARKA, KENAR = TEMA.get(veri["tema"], TEMA["Gece Mavisi"])

def kart(b, d, a=""):
    m = "<div class='kart'><span class='b1'>" + str(b) + "</span><span class='b2'>" + str(d) + "</span>"
    if a:
        m += "<span class='b3'>" + str(a) + "</span>"
    st.markdown(m + "</div>", unsafe_allow_html=True)

def ciz(f, h):
    f.update_layout(height=h, template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E6EAF2"))
    return f

def cizgi(x, y):
    return go.Figure(go.Scatter(x=x, y=y, mode="lines+markers", line=dict(color=ANA, width=3)))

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
    GEMINI_HAZIR = gemini.gemini_hazir_mi()
except Exception:
    GEMINI_HAZIR = False

# OLLAMA VE GEMINI AYRIMI
AI_OLLAMA = bool(MODELLER and (beyin.model in MODELLER))
AI = AI_OLLAMA or GEMINI_HAZIR

BUGUN = datetime.date.today().strftime("%d/%m/%Y")
KALAN = kocluk.kalan_gun(veri)

if "sec" not in st.session_state:
    st.session_state.sec = "Ana Sayfa"

with st.sidebar:
    st.markdown("## 🎓 Süper Hoca")
    st.caption("calisma kocu")
    if GEMINI_HAZIR:
        st.success("Yapay zeka hazir (Bulut)")
    elif AI_OLLAMA:
        st.success("Yapay zeka hazir (Ollama)")
    elif MODELLER:
        st.warning("Model secilmedi")
    else:
        st.info("Bulut modu aktif")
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
         GEMINI_HAZIR=GEMINI_HAZIR, MODELLER=MODELLER,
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