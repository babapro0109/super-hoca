# -*- coding: utf-8 -*-
import os, json, random
import streamlit as st
import gemini

# --- SINAVLARA GÖRE KAPSAMLI SORU VERİTABANI ---
VARSAYILAN_SORULAR = {
    "YKS-TYT": {
        "Matematik": [
            {
                "konu": "Problemler",
                "soru": "Bir kırtasiyede A marka defterin fiyatı 30 TL, B marka defterin fiyatı 45 TL'dir. Bu kırtasiyeden toplam 10 adet defter alan bir öğrenci 360 TL ödediğine göre, kaç adet B marka defter almıştır?",
                "A": "3", "B": "4", "C": "5", "D": "6", "E": "7",
                "dogru": "B",
                "cozum": "B marka defter sayısına x dersek, A marka defter sayısı (10 - x) olur.\n30(10 - x) + 45x = 360\n300 - 30x + 45x = 360\n15x = 60  ==>  x = 4 adet B marka defter alınmıştır."
            },
            {
                "konu": "Üslü Sayılar",
                "soru": "2^(x+1) + 2^(x+2) = 48 olduğuna göre, x kaçtır?",
                "A": "1", "B": "2", "C": "3", "D": "4", "E": "5",
                "dogru": "C",
                "cozum": "2^(x+1) = 2^x · 2\n2^(x+2) = 2^x · 4\nToplarsak: 2^x · 2 + 2^x · 4 = 6 · 2^x = 48\n2^x = 8 = 2^3  ==>  x = 3 bulunur."
            },
            {
                "konu": "Köklü Sayılar",
                "soru": "√(48) + √(75) - √(108) işleminin sonucu kaçtır?",
                "A": "2√3", "B": "3√3", "C": "4√3", "D": "5√3", "E": "6√3",
                "dogru": "B",
                "cozum": "√48 = 4√3, √75 = 5√3, √108 = 6√3\n4√3 + 5√3 - 6√3 = 3√3 bulunur."
            }
        ],
        "Türkçe": [
            {
                "konu": "Paragrafta Anlam",
                "soru": "Sanatçı, çağına ayna tutan değil; o aynayı kırıp parçalarından yepyeni bir dünya kuran kişidir. Olanı olduğu gibi yansıtmak zanaattır, onu yeniden üretmek ise sanattır.\nBu parçaya göre sanatçıyı zanaatkârdan ayıran temel nitelik aşağıdakilerden hangisidir?",
                "A": "Toplumsal gerçekleri olduğu gibi yansıtması",
                "B": "Hayatı özgün ve yaratıcı bir bakışla yeniden şekillendirmesi",
                "C": "Eserlerini yalnızken üretmesi",
                "D": "Geleneksel kurallara bağlı kalması",
                "E": "Zanaatkârlarla iş birliği yapması",
                "dogru": "B",
                "cozum": "'Aynayı kırıp parçalarından yepyeni bir dünya kurmak' ifadesi özgünlük ve yaratıcı üretimi temsil eder."
            }
        ]
    },
    "YKS-AYT": {
        "Matematik": [
            {
                "konu": "Türev",
                "soru": "f(x) = 2x³ - 6x² + 5 fonksiyonunun yerel minimum noktasının apsisi kaçtır?",
                "A": "0", "B": "1", "C": "2", "D": "3", "E": "4",
                "dogru": "C",
                "cozum": "f'(x) = 6x² - 12x = 0  ==>  6x(x - 2) = 0\nx = 0 (yerel maksimum), x = 2 (yerel minimum). Cevap: 2."
            }
        ],
        "Fizik": [
            {
                "konu": "Kuvvet ve Hareket",
                "soru": "Sürtünmesiz yatay düzlemde durmakta olan 4 kg kütleli bir cisme 20 N'luk yatay kuvvet 6 saniye boyunca uygulanıyor. Cismin 6. saniye sonundaki hızı kaç m/s olur?",
                "A": "15", "B": "20", "C": "25", "D": "30", "E": "35",
                "dogru": "D",
                "cozum": "F = m · a  ==>  20 = 4 · a  ==>  a = 5 m/s²\nv = a · t  ==>  v = 5 · 6 = 30 m/s bulunur."
            }
        ]
    },
    "KPSS": {
        "Genel Yetenek": [
            {
                "konu": "Tarih",
                "soru": "Milli Mücadele Dönemi'nde 'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' kararı ilk kez hangi belgede yer almıştır?",
                "A": "Amasya Genelgesi",
                "B": "Erzurum Kongresi",
                "C": "Sivas Kongresi",
                "D": "Misak-ı Milli",
                "E": "Havza Genelgesi",
                "dogru": "A",
                "cozum": "Kurtuluş Savaşı'nın amacı, gerekçesi ve yöntemi ilk kez 22 Haziran 1919 Amasya Genelgesi'nde ilan edilmiştir."
            }
        ]
    }
}


def sayfa(veri, kaydet, kart, G):
    # --- EKRANI KOMPLE BEYAZ YAPAN GERÇEK DENEME KAĞIDI CSS'İ ---
    BEYAZ_EKRAN_CSS = """
    <style>
    /* BÜTÜN EKRANI BEMBEYAZ YAP */
    .stApp {
        background-color: #FFFFFF !important;
        background-image: none !important;
        color: #000000 !important;
    }
    header[data-testid="stHeader"] {
        background: #FFFFFF !important;
    }

    /* YAZILARI VE BAŞLIKLARI SİMSİYAH YAP */
    h1, h2, h3, h4, p, span, label, div {
        color: #000000 !important;
    }

    /* KİTAPÇIK ÜST BİLGİ ALANI */
    .kitapcik-ust {
        border-bottom: 3px solid #000000;
        padding-bottom: 12px;
        margin-bottom: 25px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .kitapcik-baslik {
        font-size: 20px;
        font-weight: 900;
        letter-spacing: 1px;
        color: #000000 !important;
        text-transform: uppercase;
    }
    .kitapcik-tur {
        border: 2px solid #000000;
        font-weight: 900;
        font-size: 16px;
        padding: 4px 14px;
        border-radius: 4px;
        color: #000000 !important;
    }

    /* SORU KUTULARI (BEYAZ SAYFA DÜZENİ) */
    .soru-blogu {
        border-bottom: 1px solid #E2E8F0;
        padding-bottom: 25px;
        margin-bottom: 25px;
    }
    .soru-numarasi {
        display: inline-block;
        background: #000000;
        color: #FFFFFF !important;
        font-size: 14px;
        font-weight: 900;
        padding: 2px 10px;
        border-radius: 4px;
        margin-right: 10px;
    }
    .soru-metni {
        font-size: 17px;
        font-weight: 600;
        color: #000000 !important;
        line-height: 1.6;
        margin-top: 10px;
    }

    /* SEÇİM KUTULARI VE GİRDİLERİ BEYAZ TEMAYA UYARLA */
    .stSelectbox div[data-baseweb="select"] {
        background-color: #F8FAFC !important;
        border: 1px solid #94A3B8 !important;
        color: #000000 !important;
    }
    .stSelectbox div[data-baseweb="select"] span {
        color: #000000 !important;
    }

    /* RADYO ŞIKLARI (A, B, C, D, E) */
    div[role="radiogroup"] label {
        background: #F8FAFC !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        color: #000000 !important;
    }
    div[role="radiogroup"] label:hover {
        background: #F1F5F9 !important;
        border-color: #000000 !important;
    }
    div[role="radiogroup"] label p {
        color: #000000 !important;
        font-weight: 700 !important;
        font-size: 15px !important;
    }
    </style>
    """
    st.markdown(BEYAZ_EKRAN_CSS, unsafe_allow_html=True)

    # 1. KİTAPÇIK ÜST BAŞLIĞI
    st.markdown("""
        <div class='kitapcik-ust'>
            <div class='kitapcik-baslik'>T.C. ÖSYM / MEB SINAV KİTAPÇIĞI</div>
            <div class='kitapcik-tur'>KİTAPÇIK TÜRÜ: A</div>
        </div>
    """, unsafe_allow_html=True)

    # 2. SINAV, DERS VE KONU SEÇİMİ (KOMPLE BEYAZ EKRANDA)
    c1, c2, c3 = st.columns(3)
    with c1:
        sinav_kategori = st.selectbox("Sınav Kategorisi Seç:", ["YKS-TYT", "YKS-AYT", "KPSS"])
    with c2:
        sinav_verisi = VARSAYILAN_SORULAR.get(sinav_kategori, VARSAYILAN_SORULAR["YKS-TYT"])
        secilen_ders = st.selectbox("Ders Seç:", list(sinav_verisi.keys()))
    with c3:
        soru_listesi = sinav_verisi.get(secilen_ders, [])
        konular = list(set(s.get("konu", "Genel") for s in soru_listesi))
        secilen_konu = st.selectbox("Konu:", ["Tümü"] + konular)

    st.markdown(
        f"<div style='text-align:center; font-size:22px; font-weight:900; color:#000; margin:20px 0;'>--- {sinav_kategori} {secilen_ders.upper()} TESTİ ---</div>",
        unsafe_allow_html=True)

    if secilen_konu != "Tümü":
        gosterilecek_sorular = [s for s in soru_listesi if s.get("konu") == secilen_konu]
    else:
        gosterilecek_sorular = soru_listesi

    # 3. SORULAR VE ANINDA DOĞRU / YANLIŞ UYARISI
    for i, s in enumerate(gosterilecek_sorular):
        st.markdown(f"""
            <div class='soru-blogu'>
                <span class='soru-numarasi'>{i + 1}</span>
                <span style='font-size:13px; font-weight:700; color:#475569;'>[{s.get("konu", "Soru")}]</span>
                <div class='soru-metni'>{s["soru"]}</div>
            </div>
        """, unsafe_allow_html=True)

        # Şıklar (A, B, C, D, E)
        secim = st.radio(
            f"Soru {i + 1} Cevabın:",
            [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
            key=f"tam_beyaz_{sinav_kategori}_{secilen_ders}_{i}",
            index=None,
            horizontal=True
        )

        # Bastığı an Doğru veya Yanlış der!
        if secim:
            verilen = secim[0]
            if verilen == s["dogru"]:
                st.success(f"✅ DOĞRU CEVAP! ({s['dogru']}) — Tebrikler, +1 Net!")
            else:
                st.error(f"❌ YANLIŞ CEVAP! — Doğru Şık: {s['dogru']}")

        # İsteğe bağlı çözüm
        with st.expander("📝 Çözümü İncele"):
            st.write(s["cozum"])

        st.write("")

    # 4. YENİ SORU ÜRET (BEYAZ EKRANDA)
    st.write("---")
    if st.button("➕ Yapay Zekadan Bu Derse Yeni Soru Ekle", type="primary", **G):
        with st.spinner("Yeni soru hazırlanıyor..."):
            prompt = (
                f"{sinav_kategori} sınavı için {secilen_ders} dersinden kaliteli bir çoktan seçmeli soru yaz. "
                f"A, B, C, D, E şıkları olsun. En altta DOĞRU CEVAP ve ÇÖZÜMÜ belirt."
            )
            yeni = gemini.gemini_sor(prompt, "Sen uzman bir soru yazarısın.")
            st.markdown("### 📄 Eklenen Yeni Soru:")
            st.write(yeni)