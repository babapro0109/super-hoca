# -*- coding: utf-8 -*-
import re, datetime
import streamlit as st
import gemini

# --- SINAV-DERS-KONU AĞACI ---
SISTEM = {
    "YKS-TYT": {
        "Türkçe": ["Paragraf", "Sözcükte Anlam", "Dilbilgisi"],
        "Matematik": ["Problemler", "Üslü-Köklü", "Sayısal Mantık"],
        "Tarih": ["İlk Türk Devletleri", "Osmanlı", "Milli Mücadele"],
        "Coğrafya": ["İklim", "Doğal Afetler", "Nüfus"],
        "Felsefe": ["Bilgi Felsefesi", "Ahlak Felsefesi", "Varlık Felsefesi"],
        "Fizik": ["Kuvvet", "Enerji", "Optik"],
        "Kimya": ["Atom", "Maddenin Halleri", "Asit-Baz"],
        "Biyoloji": ["Hücre", "Kalıtım", "Ekoloji"]
    },
    "YKS-AYT": {
        "Edebiyat": ["Divan Şiiri", "Tanzimat", "Cumhuriyet Edebiyatı"],
        "Matematik": ["Türev", "İntegral", "Trigonometri"],
        "Fizik": ["Dinamik", "Modern Fizik", "Elektrik"],
        "Kimya": ["Gazlar", "Organik Kimya", "Elektrokimya"],
        "Biyoloji": ["İnsan Fizyolojisi", "Genden Proteine", "Ekoloji"],
        "Tarih": ["Osmanlı Islahat", "20. Yüzyıl", "Soğuk Savaş"],
        "Coğrafya": ["Ekosistemler", "Türkiye Ekonomisi", "Küresel Ticaret"]
    },
    "KPSS": {
        "Türkçe": ["Paragraf", "Sözel Mantık", "Dilbilgisi"],
        "Matematik": ["Problemler", "Sayısal Mantık"],
        "Tarih": ["Selçuklu-Osmanlı", "Milli Mücadele", "İnkılap"],
        "Vatandaşlık": ["Temel Hukuk", "Anayasa", "İdare"]
    },
    "ALES & DGS": {
        "Sözel": ["Paragraf", "Sözel Mantık", "Eleştirel Düşünme"],
        "Sayısal": ["Sayısal Mantık", "Örüntüler", "Oyun Teorisi"]
    }
}

# --- 10 HAZIR SORU (BAŞLANGIÇ) ---
HAZIR = [
    {"n": 1,
     "s": "Dijital çağda unutmanın imkansızlaşması insanın kendini yeniden inşa etmesini nasıl etkiler? 'Unutulma hakkı' üzerinden yorumlayınız.",
     "c": "Unutmak yenilenme sağlar. Dijital kalıcılık dönüşümü kısıtlar."},
    {"n": 2,
     "s": "Kısa videolara alışan modern zihnin derin edebi metinleri okurken yaşadığı dikkat erozyonunun düşünceye etkisini açıklayınız.",
     "c": "Hız yüzeyselliği besler, derinleşmeyi engeller."},
    {"n": 3,
     "s": "'Hüzün, keder, yeis' gibi nüanslı kelimelerin tek emojiye indirgenmesinin düşünce zenginliğine zararını yorumlayınız.",
     "c": "Kavram yoksullaşması düşünceyi sığlaştırır."},
    {"n": 4,
     "s": "Geleneksel mahalle mimarisinin dayanışmayı artırması ile gökdelenlerin yalnızlaştırması arasındaki ilişkiyi 'mekan ahlakı' açısından değerlendiriniz.",
     "c": "Mekan tasarımı sosyalleşme biçimini doğrudan belirler."},
    {"n": 5,
     "s": "4 şüpheliden sadece biri doğru: Ahmet: 'Burak çaldı', Burak: 'Cemal yalan', Cemal: 'Ahmet yapmadı', Deniz: 'Burak doğru'. Hırsız kimdir? İspatlayın.",
     "c": "Hırsız AHMET'tir. Burak doğruysa Cemal yalan, dolayısıyla Ahmet çalmıştır."},
    {"n": 6, "s": "1838 Baltalimanı Antlaşması'nın Osmanlı lonca esnafını çökertme mekanizmasını açıklayınız.",
     "c": "Ucuz İngiliz malları iç pazarı istila etti, yerli esnaf iflas etti."},
    {"n": 7, "s": "Depremde alüvyal ovalarda binaların temeliyle batmasının jeolojik sebebini açıklayınız.",
     "c": "Zemin sıvılaşması: sarsıntıda gevşek kum taşıma gücünü kaybeder."},
    {"n": 8,
     "s": "Platon'un mağarasındaki gölgelerle sosyal medya filtre balonları arasındaki benzerliği tahlil ediniz.",
     "c": "Filtrelenmiş veriler yapay yanılsamadır."},
    {"n": 9, "s": "1000 şişeden 1'i zehirli. 10 fare ve 24 saatte binary kodla zehirli şişe nasıl bulunur?",
     "c": "10 bitlik binary (2^10=1024). Ölen 1, yaşayan 0."},
    {"n": 10, "s": "Kant'ın ödev ahlakında çıkar gözetmeyen dürüstlüğün ahlaki olmasının gerekçesi nedir?",
     "c": "Menfaate dayalı ahlak kırılgandır. Gerçek ahlak saf ödev bilincidir."}
]

# CSS: F-STRING YOK, % FORMAT YOK, SADECE DÜZ METİN!
CSS = """
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
.kagit { background:#FFF !important; max-width:860px; margin:15px auto; padding:30px 40px; border:2px solid #000; box-shadow:0 10px 40px rgba(0,0,0,0.6); }
.kagit * { color:#000 !important; }
.soru-blok { border-bottom:1px dashed #000; padding-bottom:14px; margin-bottom:16px; }
.no-rozet { background:#000; color:#FFF !important; padding:2px 8px; font-weight:900; border-radius:3px; font-size:12px; margin-right:6px; }
.metin { font-size:15px; font-weight:600; line-height:1.6; margin-top:8px; }
.stTextArea textarea { background:#FFF !important; color:#000 !important; border:2px solid #000 !important; font-size:14px !important; font-weight:600 !important; }
</style>
"""

YAZICI_CSS = """
@page { size: 210mm 297mm; margin: 8mm 10mm; }
* { box-sizing: border-box; color: #000 !important; }
body { font-family: Arial, sans-serif; background: #fff !important; margin: 0; padding: 0; font-size: 8.5pt; line-height: 1.3; }
.np { text-align: right; padding: 6px; background: #f1f5f9; margin-bottom: 6px; }
.pbtn { background: #000; color: #fff !important; border: none; padding: 7px 16px; font-weight: 800; cursor: pointer; }
.ph { border-bottom: 2px solid #000; padding-bottom: 4px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: flex-end; }
.cf { display: flex; gap: 10mm; }
.sn { flex: 1; }
.ps { border: 1px solid #000; padding: 6px 8px; margin-bottom: 7px; break-inside: avoid; }
.pn { font-weight: 900; background: #000; color: #fff !important; padding: 1px 5px; border-radius: 2px; font-size: 7pt; }
.pm { font-size: 8.2pt; font-weight: 600; line-height: 1.25; margin-top: 3px; }
.pc { color: #555 !important; font-size: 7pt; margin-top: 4px; }
.ca { border-top: 1.5px solid #000; margin-top: 8px; padding-top: 4px; font-size: 7pt; }
@media print { .np { display: none !important; } }
"""


def _a4(sorular, sinav, ders, konu, ogrenci):
    # Soruları sol ve sağ sütuna böler (5+5)
    sol = ""
    sag = ""
    for i, s in enumerate(sorular[:10]):
        blok = "<div class='ps'><span class='pn'>%d.</span><div class='pm'>%s</div><div class='pc'>Cevap: ____________________________________</div></div>" % (
            s["n"], s["s"].replace("\n", " "))
        if i < 5:
            sol += blok
        else:
            sag += blok

    cvp = ""
    for s in sorular[:10]:
        cvp += "<b>%d:</b> %s | " % (s["n"], s["c"])

    # HTML: f-string YOK, sadece % format!
    sonuc = """<!DOCTYPE html><html><head><meta charset="UTF-8"><title>Deneme</title><style>%s</style></head><body>
<div class="np"><button class="pbtn" onclick="window.print()">Yazdir / PDF Kaydet</button></div>
<div class="ph"><div><b style="font-size:11pt;">T.C. OSYM & MEB ACIK UCLU DENEME</b><br><small>%s • %s — %s (10 Soru)</small></div><div><small>Ogrenci: %s | Kitapcik A</small></div></div>
<div class="cf"><div class="sn">%s</div><div class="sn">%s</div></div>
<div class="ca"><b>CEVAP ANAHTARI:</b> %s</div>
</body></html>""" % (YAZICI_CSS, sinav, ders, konu, ogrenci, sol, sag, cvp)
    return sonuc


def _uret(sinav, ders, konu):
    """Yapay zekadan 10 soru üretir, üretemezse hazır havuza döner."""
    prompt = (
                 "%s sinavi %s dersi '%s' konusunda tam 10 adet ACIK UCLU uzun paragraf sorusu yaz. "
                 "HIc sik KULLANMA! Format: 1. [Soru] ... CEVAP: [Cevap]"
             ) % (sinav, ders, konu)
    ham = gemini.gemini_sor(prompt, "Sinav komisyonu basyazarisin.")

    sorular = []
    parcalar = re.split(r"\n(?=\d+[\.\)])", ham)
    no = 1
    for p in parcalar:
        if len(p.strip()) < 25: continue
        cikti = re.split(r"CEVAP[\s:]*", p, flags=re.I)
        s = re.sub(r"^\d+[\.\)]\s*", "", cikti[0]).strip()
        c = cikti[1].strip() if len(cikti) > 1 else "Analitik model cozum."
        if len(s) > 15:
            sorular.append({"n": no, "s": s, "c": c})
            no += 1
            if len(sorular) >= 10: break

    # 10'a tamamla
    while len(sorular) < 10:
        k = dict(HAZIR[len(sorular) % len(HAZIR)])
        k["n"] = len(sorular) + 1
        sorular.append(k)

    return sorular[:10]


def sayfa(veri, kaydet, kart, G):
    st.markdown(CSS, unsafe_allow_html=True)

    # 1. SECIMLER
    c1, c2, c3 = st.columns([1.2, 1.5, 1.8])
    with c1:
        sinav = st.selectbox("1. Sinav Sec:", list(SISTEM.keys()))
    with c2:
        dersler = list(SISTEM[sinav].keys())
        ders = st.selectbox("2. Ders Sec:", dersler)
    with c3:
        konular = SISTEM[sinav][ders]
        konu = st.selectbox("3. Konu Sec:", konular)

    skey = "sb_%s_%s_%s" % (sinav, ders, konu)

    # Hazirla butonu
    b1, b2 = st.columns([2, 1])
    with b1:
        if st.button("10 Yeni Soru Uret", type="primary", use_container_width=True):
            with st.spinner("Soru uretiliyor..."):
                st.session_state[skey] = _uret(sinav, ders, konu)
                st.success("10 soru hazir!")
                st.rerun()
    with b2:
        if skey in st.session_state:
            html = _a4(st.session_state[skey], sinav, ders, konu, veri.get("isim", "Ogrenci"))
            st.download_button("A4 Yazdir", data=html, file_name="Deneme.html", mime="text/html",
                               use_container_width=True)

    # Sorular yuklu degilse hazir havuzu goster
    if skey not in st.session_state:
        st.session_state[skey] = HAZIR

    sorular = st.session_state[skey][:10]

    # 2. BEYAZ A4 KAĞIDI
    ust = (
              "<div class='kagit'>"
              "<div style='border-bottom:3px solid #000; padding-bottom:8px; margin-bottom:18px; display:flex; justify-content:space-between;'>"
              "<div><b style='font-size:16px; color:#000;'>T.C. OSYM & MEB ACIK UCLU DENEME</b>"
              "<br><small style='color:#000;'>%s • %s — %s (10 Soru)</small></div>"
              "<div><small style='color:#000;'>Kitapcik: A</small></div></div>"
          ) % (sinav, ders, konu)
    st.markdown(ust, unsafe_allow_html=True)

    # 3. 10 SORU - ALT ALTA
    for i, s in enumerate(sorular):
        st.markdown(
            "<div class='soru-blok'><div><span class='no-rozet'>SORU %d</span></div>"
            "<div class='metin'>%s</div></div>" % (s["n"], s["s"].replace("\n", "<br>")),
            unsafe_allow_html=True
        )

        cevap = st.text_area(
            "Soru %d Cevabiniz:" % s["n"],
            key="a_%s_%d" % (skey, i),
            height=110,
            placeholder="Cozumunuzu buraya yazin..."
        )

        cp, cc = st.columns([1.5, 3])
        with cp:
            if st.button("Puanla & Kaydet #%d" % s["n"], key="b_%s_%d" % (skey, i)):
                if cevap.strip():
                    with st.spinner("Puanlaniyor..."):
                        p = "SORU: %s\nIDEAL: %s\nOGRENCI: %s\n10 uzerinden puan ver (PUAN: X/10) ve acikla." % (s["s"],
                                                                                                                 s["c"],
                                                                                                                 cevap)
                        deg = gemini.gemini_sor(p, "%s kocususun." % ders)
                        st.info(deg)
                        bg = datetime.date.today().strftime("%d/%m/%Y")
                        veri.setdefault("gunluk_soru", {}).setdefault(bg, {})
                        veri["gunluk_soru"][bg][ders] = veri["gunluk_soru"][bg].get(ders, 0) + 1
                        veri.setdefault("log", []).append({
                            "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                            "islem": "%s Soru %d cozuldu" % (ders, s["n"])
                        })
                        kaydet(veri, True)
                        st.success("Kaydedildi! (+1 Soru)")
                else:
                    st.warning("Once cevabinizi yazin.")
        with cc:
            with st.expander("Ideal Cozum"):
                st.write(s["c"])

    # Kapanis
    st.markdown(
        "<div style='border-top:2px solid #000; padding-top:8px; margin-top:15px; "
        "display:flex; justify-content:space-between; font-size:11px; color:#000;'>"
        "<b>Super Hoca AI</b><span>Test Bitti.</span></div></div>",
        unsafe_allow_html=True
    )