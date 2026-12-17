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
    # --- KRİSTAL NETLİĞİNDE BEYAZ SINAV KAĞIDI CSS'İ ---
    NET_OKUNUR_CSS = """
    <style>
    /* 1. BÜTÜN SAYFA BEYAZ */
    .stApp {
        background-color: #F8FAFC !important;
        background-image: none !important;
    }
    header[data-testid="stHeader"] {
        background: #F8FAFC !important;
    }

    /* 2. KATEGORİ, DERS, KONU ETİKETLERİ (SİMSİYAH VE KALIN) */
    div[data-testid="stSelectbox"] label,
    div[data-testid="stSelectbox"] label p {
        color: #0F172A !important;
        font-size: 15px !important;
        font-weight: 800 !important;
        margin-bottom: 6px !important;
    }

    /* 3. AÇILIR KUTULARIN İÇİ (BEMBEYAZ, MAVİ ÇERÇEVELİ, SİYAH YAZILI) */
    div[data-testid="stSelectbox"] div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border: 2px solid #2563EB !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08) !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
        color: #0F172A !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        background-color: transparent !important;
    }

    /* 4. AÇILAN LİSTE ELEMANLARI (POPOVER MENÜ) */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] li {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        font-size: 14px !important;
        font-weight: 700 !important;
    }
    div[data-baseweb="popover"] li:hover {
        background-color: #DBEAFE !important;
        color: #1D4ED8 !important;
    }

    /* 5. KİTAPÇIK ÜST BAŞLIĞI */
    .kitapcik-header {
        background: #FFFFFF;
        border: 2px solid #0F172A;
        border-radius: 8px;
        padding: 16px 20px;
        margin: 15px 0 25px 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 4px 10px rgba(0,0,0,0.06);
    }
    .kitapcik-baslik {
        font-size: 18px;
        font-weight: 900;
        color: #0F172A !important;
        letter-spacing: 0.5px;
    }
    .kitapcik-tur {
        background: #0F172A;
        color: #FFFFFF !important;
        font-size: 14px;
        font-weight: 800;
        padding: 4px 12px;
        border-radius: 4px;
    }

    /* 6. BEYAZ SORU KARTLARI */
    .soru-kutusu {
        background: #FFFFFF;
        border: 2px solid #E2E8F0;
        border-left: 6px solid #2563EB;
        border-radius: 12px;
        padding: 22px 26px;
        margin-bottom: 16px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    }
    .soru-no-etiket {
        background: #2563EB;
        color: #FFFFFF !important;
        font-size: 13px;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 6px;
        margin-right: 10px;
    }
    .soru-konu-etiket {
        color: #64748B !important;
        font-size: 13px;
        font-weight: 800;
    }
    .soru-metni {
        color: #0F172A !important;
        font-size: 17px;
        font-weight: 600;
        line-height: 1.65;
        margin-top: 14px;
    }

    /* 7. CEVAP ŞIKLARI (A, B, C, D, E) */
    div[role="radiogroup"] {
        background: #FFFFFF !important;
        padding: 10px !important;
        border-radius: 8px !important;
    }
    div[role="radiogroup"] label {
        background: #F1F5F9 !important;
        border: 2px solid #CBD5E1 !important;
        border-radius: 8px !important;
        padding: 10px 18px !important;
        margin-right: 8px !important;
        transition: all 0.2s ease !important;
    }
    div[role="radiogroup"] label:hover {
        border-color: #2563EB !important;
        background: #EFF6FF !important;
    }
    div[role="radiogroup"] label p {
        color: #0F172A !important;
        font-size: 15px !important;
        font-weight: 800 !important;
    }
    </style>
    """
    st.markdown(NET_OKUNUR_CSS, unsafe_allow_html=True)

    # 1. KİTAPÇIK ÜST BAŞLIĞI
    st.markdown("""
        <div class='kitapcik-header'>
            <div class='kitapcik-baslik'>📄 T.C. ÖSYM & MEB SINAV KİTAPÇIĞI</div>
            <div class='kitapcik-tur'>KİTAPÇIK: A</div>
        </div>
    """, unsafe_allow_html=True)

    # 2. SINAV, DERS VE KONU SEÇİMİ (NET, AYDINLIK VE OKUNUR)
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        sinav_kategori = st.selectbox("1. Sınav Kategorisi:", ["YKS-TYT", "YKS-AYT", "KPSS"])
    with c2:
        sinav_verisi = VARSAYILAN_SORULAR.get(sinav_kategori, VARSAYILAN_SORULAR["YKS-TYT"])
        secilen_ders = st.selectbox("2. Ders:", list(sinav_verisi.keys()))
    with c3:
        soru_listesi = sinav_verisi.get(secilen_ders, [])
        konular = list(set(s.get("konu", "Genel") for s in soru_listesi))
        secilen_konu = st.selectbox("3. Konu:", ["Tümü"] + konular)

    st.markdown(f"<div style='text-align:center; font-size:20px; font-weight:900; color:#0F172A; margin:20px 0;'>— {sinav_kategori} {secilen_ders.upper()} BÖLÜMÜ —</div>", unsafe_allow_html=True)

    if secilen_konu != "Tümü":
        gosterilecek_sorular = [s for s in soru_listesi if s.get("konu") == secilen_konu]
    else:
        gosterilecek_sorular = soru_listesi

    # 3. SORULAR VE İNTERAKTİF ÇÖZÜM
    for i, s in enumerate(gosterilecek_sorular):
        st.markdown(f"""
            <div class='soru-kutusu'>
                <span class='soru-no-etiket'>SORU {i+1}</span>
                <span class='soru-konu-etiket'>[ {s.get("konu", "Soru")} ]</span>
                <div class='soru-metni'>{s["soru"]}</div>
            </div>
        """, unsafe_allow_html=True)

        # Şıklar (A, B, C, D, E)
        secim = st.radio(
            f"Soru {i+1} İşaretle:",
            [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
            key=f"net_ans_{sinav_kategori}_{secilen_ders}_{i}",
            index=None,
            horizontal=True
        )

        # Doğru / Yanlış Kontrolü
        if secim:
            verilen = secim[0]
            if verilen == s["dogru"]:
                st.success(f"✅ TEBRİKLER! DOĞRU CEVAP: ({s['dogru']}) — +1 NET!")
            else:
                st.error(f"❌ YANLIŞ! Doğru Seçenek: {s['dogru']}")

        with st.expander("📝 Çözümü ve Açıklamayı Gör"):
            st.markdown(f"**Doğru Cevap:** **{s['dogru']}**")
            st.write(s["cozum"])

        st.write("")

    # 4. YENİ SORU EKLEME BUTONU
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