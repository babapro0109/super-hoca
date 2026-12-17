# -*- coding: utf-8 -*-
import os, json, random
import streamlit as st
import gemini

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
                "cozum": "f'(x) = 6x² - 12x = 0  ==>  6x(x - 2) = 0\nx = 0 (yerel maksimum), x = 2 (yerel minimum). Cevap: 2'dir."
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
    A4_IZOLE_CSS = """
    <style>
    /* Sol menü renklerini kesinlikle koru */
    [data-testid="stSidebar"] * {
        color: #F8FAFC !important;
    }

    /* BEYAZ A4 TEST KAĞIDI GÖVDESİ */
    .a4-kagit-govde {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border-radius: 8px !important;
        padding: 30px 36px !important;
        margin: 15px auto 25px auto !important;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.45) !important;
        border: 1px solid #CBD5E1 !important;
    }
    .a4-kagit-govde * {
        color: #0F172A !important;
    }
    .a4-kagit-baslik {
        border-bottom: 2px solid #0F172A;
        padding-bottom: 12px;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    </style>
    """
    st.markdown(A4_IZOLE_CSS, unsafe_allow_html=True)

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

    if secilen_konu != "Tümü":
        gosterilecek_sorular = [s for s in soru_listesi if s.get("konu") == secilen_konu]
    else:
        gosterilecek_sorular = soru_listesi

    st.markdown(f"""
        <div class='a4-kagit-govde'>
            <div class='a4-kagit-baslik'>
                <span style='font-size:16px; font-weight:900; letter-spacing:0.5px;'>📄 T.C. ÖSYM & MEB DENEME TESTİ</span>
                <span style='background:#0F172A; color:#FFF !important; font-size:12px; font-weight:800; padding:3px 10px; border-radius:4px;'>KİTAPÇIK: A</span>
            </div>
            <div style='text-align:center; font-size:19px; font-weight:900; margin-bottom:20px; letter-spacing:0.5px;'>
                {sinav_kategori} • {secilen_ders.upper()} TESTİ
            </div>
        </div>
    """, unsafe_allow_html=True)

    for i, s in enumerate(gosterilecek_sorular):
        st.markdown(f"""
            <div style='background:#FFFFFF; border:1px solid #CBD5E1; border-left:5px solid #2563EB; border-radius:8px; padding:20px 24px; margin-bottom:12px;'>
                <span style='background:#2563EB; color:#FFF !important; font-weight:900; font-size:12px; padding:2px 8px; border-radius:4px;'>SORU {i + 1}</span>
                <span style='color:#64748B !important; font-size:12px; font-weight:700; margin-left:6px;'>[{s.get("konu", "Soru")}]</span>
                <div style='font-size:16px; font-weight:600; color:#0F172A !important; margin-top:12px; line-height:1.6;'>
                    {s["soru"]}
                </div>
            </div>
        """, unsafe_allow_html=True)

        secim = st.radio(
            f"Soru {i + 1} Seçeneğin:",
            [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
            key=f"a4_final_{sinav_kategori}_{secilen_ders}_{i}",
            index=None,
            horizontal=True
        )

        if secim:
            verilen = secim[0]
            if verilen == s["dogru"]:
                st.success(f"✅ TEBRİKLER! DOĞRU CEVAP: ({s['dogru']}) — +1 Net!")
            else:
                st.error(f"❌ YANLIŞ CEVAP! Doğru Şık: {s['dogru']}")

        with st.expander("💡 Çözümü İncele"):
            st.markdown(f"**Doğru Şık:** {s['dogru']}")
            st.write(s["cozum"])

        st.write("")

    st.write("---")
    if st.button("➕ Yapay Zekadan Yeni Soru Ekle", type="primary", **G):
        with st.spinner("Yeni soru hazırlanıyor..."):
            prompt = (
                f"{sinav_kategori} sınavı için {secilen_ders} dersinin '{secilen_konu}' konusunda kaliteli bir soru yaz. "
                f"A, B, C, D, E şıkları olsun. En altta DOĞRU CEVAP ve ÇÖZÜMÜ belirt."
            )
            yeni = gemini.gemini_sor(prompt, "Sen uzman bir soru yazarısın.")
            st.markdown("### 📄 Eklenen Yeni Soru:")
            st.write(yeni)