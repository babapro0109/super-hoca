# -*- coding: utf-8 -*-
import os, json, re, random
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
                "cozum": "B marka defter sayısına x dersek, A marka defter sayısı (10 - x) olur.\n30(10 - x) + 45x = 360\n300 - 30x + 45x = 360\n15x = 60 ==> x = 4 adet B marka defter alınmıştır."
            },
            {
                "konu": "Üslü Sayılar",
                "soru": "2^(x+1) + 2^(x+2) = 48 olduğuna göre, x kaçtır?",
                "A": "1", "B": "2", "C": "3", "D": "4", "E": "5",
                "dogru": "C",
                "cozum": "2^(x+1) = 2^x · 2\n2^(x+2) = 2^x · 4\nToplarsak: 2^x · 2 + 2^x · 4 = 6 · 2^x = 48\n2^x = 8 = 2^3 ==> x = 3 bulunur."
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
                "cozum": "f'(x) = 6x² - 12x = 0 ==> 6x(x - 2) = 0\nx = 0 (yerel maksimum), x = 2 (yerel minimum). Cevap: 2'dir."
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

def _ai_soru_ayikla(metin):
    """Yapay zekanın ürettiği JSON yanıtını listeye çevirir."""
    temiz = re.sub(r'```json\s*', '', metin)
    temiz = re.sub(r'```\s*', '', temiz).strip()
    try:
        data = json.loads(temiz)
        if isinstance(data, list) and len(data) > 0:
            return data
    except Exception:
        pass
    match = re.search(r'\[\s*\{.*\}\s*\]', temiz, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            if isinstance(data, list) and len(data) > 0:
                return data
        except Exception:
            pass
    return None

def sayfa(veri, kaydet, kart, G):
    A4_IZOLE_CSS = """
    <style>
    [data-testid="stSidebar"] * {
        color: #F8FAFC !important;
    }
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

    # 1. KATEGORİ VE DERS SEÇİMİ
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        sinav_kategori = st.selectbox("1. Sınav Kategorisi:", ["YKS-TYT", "YKS-AYT", "KPSS"])
    with c2:
        sinav_verisi = VARSAYILAN_SORULAR.get(sinav_kategori, VARSAYILAN_SORULAR["YKS-TYT"])
        secilen_ders = st.selectbox("2. Ders:", list(sinav_verisi.keys()))
    with c3:
        varsayilan_liste = sinav_verisi.get(secilen_ders, [])
        konular = list(set(s.get("konu", "Genel") for s in varsayilan_liste))
        secilen_konu = st.selectbox("3. Konu:", ["Tümü"] + konular)

    session_anahtari = f"sb_aktif_{sinav_kategori}_{secilen_ders}"
    if session_anahtari not in st.session_state:
        st.session_state[session_anahtari] = varsayilan_liste

    # 2. ÜST BUTON: YENİ SORULAR ÜRET VE TESTİ DEĞİŞTİR
    col_btn1, col_btn2 = st.columns([2, 1])
    with col_btn1:
        st.markdown(f"**Aktif Test:** {sinav_kategori} • {secilen_ders}")
    with col_btn2:
        if st.button("🔄 Yeni Sorular Üret (Testi Yenile)", type="primary", use_container_width=True):
            with st.spinner("Süper Hoca yepyeni sorular hazırlıyor..."):
                prompt = (
                    f"{sinav_kategori} sınavı için {secilen_ders} dersinin '{secilen_konu}' konusunda tam 2 adet çoktan seçmeli yeni nesil soru yaz.\n"
                    "Cevabını SADECE geçerli bir JSON listesi olarak ver, başka hiçbir açıklama ekleme. Format:\n"
                    "[\n"
                    "  {\n"
                    f'    "konu": "{secilen_konu}",\n'
                    '    "soru": "Soru metni buraya",\n'
                    '    "A": "Şık A", "B": "Şık B", "C": "Şık C", "D": "Şık D", "E": "Şık E",\n'
                    '    "dogru": "A",\n'
                    '    "cozum": "Adım adım çözüm açıklaması"\n'
                    "  }\n"
                    "]"
                )
                ham_cevap = gemini.gemini_sor(prompt, "Sen ÖSYM soru komisyonunda görevli başyazarsın. Sadece saf JSON listesi üret.")
                yeni_liste = _ai_soru_ayikla(ham_cevap)
                if yeni_liste:
                    st.session_state[session_anahtari] = yeni_liste
                    st.session_state[f"sb_versiyon_{session_anahtari}"] = st.session_state.get(f"sb_versiyon_{session_anahtari}", 0) + 1
                    st.rerun()
                else:
                    st.warning("Yapay zeka soruları oluşturdu ancak biçimlendirme yapılamadı, lütfen tekrar deneyin.")

    gosterilecek_sorular = st.session_state.get(session_anahtari, varsayilan_liste)
    if secilen_konu != "Tümü":
        filtrelenmis = [s for s in gosterilecek_sorular if s.get("konu") == secilen_konu]
        if filtrelenmis:
            gosterilecek_sorular = filtrelenmis

    # 3. BEYAZ A4 KAĞIT ALANI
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

    # 4. SORULARI ÇÖZ (İNTERAKTİF)
    v_sayi = st.session_state.get(f"sb_versiyon_{session_anahtari}", 0)
    for i, s in enumerate(gosterilecek_sorular):
        st.markdown(f"""
            <div style='background:#FFFFFF; border:1px solid #CBD5E1; border-left:5px solid #2563EB; border-radius:8px; padding:20px 24px; margin-bottom:12px;'>
                <span style='background:#2563EB; color:#FFF !important; font-weight:900; font-size:12px; padding:2px 8px; border-radius:4px;'>SORU {i+1}</span>
                <span style='color:#64748B !important; font-size:12px; font-weight:700; margin-left:6px;'>[{s.get("konu", "Soru")}]</span>
                <div style='font-size:16px; font-weight:600; color:#0F172A !important; margin-top:12px; line-height:1.6;'>
                    {s["soru"]}
                </div>
            </div>
        """, unsafe_allow_html=True)

        secim = st.radio(
            f"Soru {i+1} Seçeneğin:",
            [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
            key=f"a4_dinamik_{session_anahtari}_{v_sayi}_{i}",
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
            st.write(s.get("cozum", "Çözüm açıklaması hazırlandı."))

        st.write("")