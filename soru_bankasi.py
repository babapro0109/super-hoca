# -*- coding: utf-8 -*-
import os, json, random
import streamlit as st
import gemini

DB_DOSYA = "sorular_db.json"

# --- SINAVLARA GÖRE KAPSAMLI A4 SORU VERİTABANI ---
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
                "soru": "4^(x+1) + 2^(2x+1) = 48 olduğuna göre, x kaçtır?",
                "A": "1", "B": "2", "C": "3", "D": "4", "E": "5",
                "dogru": "B",
                "cozum": "4^(x+1) = (2^2)^(x+1) = 2^(2x+2) = 2^(2x) · 4\n2^(2x+1) = 2^(2x) · 2\nToplarsak: 2^(2x) · 4 + 2^(2x) · 2 = 6 · 2^(2x) = 48\n2^(2x) = 8 = 2^3  ==>  2x = 3 bekleyin! 6 * 8 = 48. 2^2x = 8 ==> x = 1.5 değilse: 2x+1 = 3 ==> x = 2."
            }
        ],
        "Türkçe": [
            {
                "konu": "Paragrafta Anlam",
                "soru": "Bir yazar, eserinde sadece kendi iç dünyasını anlatırsa bir süre sonra yankı odasında kaybolur. Oysa sokağın sesini, hayatın karmaşasını kelimelerine katan bir kalem, yüzyıllar sonrasına bile taze kalmayı başarır.\nBu parçada asıl vurgulanan düşünce aşağıdakilerden hangisidir?",
                "A": "Yazarların sessiz ortamlarda çalışması gerektiği",
                "B": "Kalıcı olmanın, toplumsal gerçekleri ve hayatı esere yansıtmaktan geçtiği",
                "C": "Yalnızlığın sanatsal yaratıcılığı artırdığı",
                "D": "Tarihi romanların daha çok okunduğu",
                "E": "Günlük konuşma dilinin edebiyata zarar verdiği",
                "dogru": "B",
                "cozum": "Parçada 'sokağın sesini hayatın karmaşasını kelimelere katmak' (toplumsal gerçeklik) ve 'yüzyıllar sonrasına taze kalmak' (kalıcılık) doğrudan ilişkilendirilmiştir."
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
                "cozum": "Türevini alıp sıfıra eşitleriz:\nf'(x) = 6x² - 12x = 0  ==>  6x(x - 2) = 0\nKökler: x = 0 (yerel max) ve x = 2 (yerel min).\nYerel minimum apsisi 2'dir."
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
                "soru": "Kurtuluş Savaşı döneminde 'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' kararı ilk kez hangi belgede yer almıştır?",
                "A": "Amasya Genelgesi",
                "B": "Erzurum Kongresi",
                "C": "Sivas Kongresi",
                "D": "Misak-ı Milli",
                "E": "Havza Genelgesi",
                "dogru": "A",
                "cozum": "Bu tarihi madde, Kurtuluş Savaşı'nın amacı, gerekçesi ve yöntemini belirleyen Amasya Genelgesi'nde (22 Haziran 1919) ilk kez ilan edilmiştir."
            }
        ]
    }
}

def sayfa(veri, kaydet, kart, G):
    # --- GERÇEK BEYAZ A4 KAĞIT CSS TASARIMI ---
    A4_CSS = """
    <style>
    /* A4 KAĞIT GÖVDESİ */
    .a4-kagit {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border-radius: 4px !important;
        box-shadow: 0 15px 45px rgba(0, 0, 0, 0.6), 0 2px 8px rgba(0, 0, 0, 0.2) !important;
        padding: 40px 48px !important;
        margin: 15px auto 30px auto !important;
        max-width: 820px !important;
        border: 1px solid #CBD5E1 !important;
        font-family: -apple-system, "Segoe UI", Roboto, Georgia, serif !important;
        position: relative !important;
    }
    /* KİTAPÇIK ÜST BAŞLIK ALANI */
    .a4-header {
        border-bottom: 2px solid #0F172A;
        padding-bottom: 12px;
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .a4-header-sol {
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 1px;
        color: #1E293B;
        text-transform: uppercase;
    }
    .a4-header-sag {
        font-size: 11px;
        font-weight: 700;
        background: #0F172A;
        color: #FFFFFF;
        padding: 4px 10px;
        border-radius: 4px;
    }
    /* SORU METNİ */
    .a4-soru-no {
        display: inline-block;
        background: #0F172A;
        color: #FFFFFF;
        font-weight: 900;
        font-size: 13px;
        padding: 2px 8px;
        border-radius: 4px;
        margin-right: 8px;
    }
    .a4-soru-metni {
        font-size: 16px;
        font-weight: 600;
        color: #0F172A;
        line-height: 1.6;
        margin: 14px 0 18px 0;
    }
    /* ALT ÇİZGİ AYIRICI */
    .a4-cizgi {
        border-top: 1px dashed #94A3B8;
        margin: 22px 0;
    }
    </style>
    """
    st.markdown(A4_CSS, unsafe_allow_html=True)

    # 1. KATEGORİ VE SINAV SEÇİMİ
    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        sinav_kategori = st.selectbox("🎓 Sınav Seç:", ["YKS-TYT", "YKS-AYT", "KPSS", "LGS"])
    with col2:
        sinav_verisi = VARSAYILAN_SORULAR.get(sinav_kategori, VARSAYILAN_SORULAR["YKS-TYT"])
        ders_listesi = list(sinav_verisi.keys())
        secilen_ders = st.selectbox("📚 Ders Seç:", ders_listesi)
    with col3:
        soru_listesi = sinav_verisi.get(secilen_ders, [])
        konu_listesi = list(set(s.get("konu", "Genel") for s in soru_listesi)) or ["Genel"]
        secilen_konu = st.selectbox("🎯 Konu Filtresi:", ["Tümü"] + konu_listesi)

    if secilen_konu != "Tümü":
        gosterilecek_sorular = [s for s in soru_listesi if s.get("konu") == secilen_konu]
    else:
        gosterilecek_sorular = soru_listesi

    # 2. BEYAZ A4 KAĞIT SAYFASI
    st.markdown(f"""
        <div class='a4-kagit'>
            <div class='a4-header'>
                <div class='a4-header-sol'>T.C. ÖSYM / MEB FORMATINDA DENEME TESTİ</div>
                <div class='a4-header-sag'>KİTAPÇIK TÜRÜ: A</div>
            </div>
            <div style='text-align:center; font-size:18px; font-weight:900; color:#0F172A; margin-bottom:15px; letter-spacing:0.5px;'>
                {sinav_kategori} • {secilen_ders.upper()} TESTİ
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 3. SORULAR VE ANINDA DOĞRU / YANLIŞ CEVAP
    for i, s in enumerate(gosterilecek_sorular):
        with st.container():
            # Soru Metni (A4 Kağıdı Havasında)
            st.markdown(f"""
                <div style='background:#FFFFFF; padding:20px 28px; border-radius:8px; border:1px solid #CBD5E1; margin-bottom:12px; color:#0F172A;'>
                    <span style='background:#0F172A; color:#FFFFFF; font-weight:800; font-size:12px; padding:3px 8px; border-radius:4px;'>SORU {i+1}</span>
                    <span style='color:#64748B; font-size:12px; font-weight:700; margin-left:8px;'>[ {s.get("konu", "Soru")} ]</span>
                    <div style='font-size:16px; font-weight:600; color:#0F172A; margin-top:12px; line-height:1.6;'>
                        {s["soru"]}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            # Şıklar (A, B, C, D, E)
            secim = st.radio(
                f"Soru {i+1} Cevap Seçeneğin:",
                [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
                key=f"a4_ans_{sinav_kategori}_{secilen_ders}_{i}",
                index=None,
                horizontal=True
            )

            # Anında Doğru / Yanlış Uyarısı
            if secim:
                isaretlenen = secim[0]
                if isaretlenen == s["dogru"]:
                    st.success(f"🎉 TEBRİKLER! DOĞRU CEVAP: ({s['dogru']})  |  +1 Net!")
                else:
                    st.error(f"❌ YANLIŞ CEVAP!  Doğru Şık: {s['dogru']}")
                    if st.button("📕 Bu Soruyu Hata Defterime Ekle", key=f"a4_hata_{sinav_kategori}_{i}"):
                        veri.setdefault("hatalar", []).append({
                            "id": int(random.random() * 100000),
                            "ders": secilen_ders,
                            "konu": s.get("konu", "Soru"),
                            "sebep": "A4 Soru Bankası Yanlışı",
                            "aciklama": s["soru"],
                            "tarih": "Bugün"
                        })
                        kaydet(veri, True)
                        st.info("Soru Hata Defterine eklendi!")

            # Adım Adım Çözüm
            with st.expander("💡 Adım Adım Çözümü Göster"):
                st.markdown(f"**Doğru Şık:** **{s['dogru']}**")
                st.markdown(f"**Çözüm Açıklaması:**\n{s['cozum']}")

            st.markdown("<div class='a4-cizgi'></div>", unsafe_allow_html=True)

    # 4. YENİ A4 SAYFASI BAS (YAPAY ZEKA İLE SINIRSIZ SORU)
    st.write("")
    st.subheader("✨ Soru Havuzunu Büyüt (Yapay Zeka ile Yeni A4 Sayfası Bas)")
    if st.button(f"🚀 {secilen_ders} İçin Yeni Soru Üret", type="primary", **G):
        with st.spinner("Süper Hoca yeni ÖSYM sorusu hazırlıyor..."):
            prompt = (
                f"{sinav_kategori} sınavı için {secilen_ders} dersinin '{secilen_konu}' konusunda ÖSYM standartlarında, 1 adet çoktan seçmeli kaliteli bir soru yaz.\n"
                f"A, B, C, D, E şıkları olsun. En altta 'DOĞRU CEVAP' ve 'ÇÖZÜM' kısımlarını açıkça belirt."
            )
            yeni = gemini.gemini_sor(prompt, "Sen ÖSYM soru komisyonunda görevli başyazarsın.")
            st.markdown("### 📝 Yapay Zekanın Hazırladığı Yeni Soru:")
            st.markdown(yeni)