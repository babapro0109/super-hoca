# -*- coding: utf-8 -*-
import os, json, re, random, time
import streamlit as st
import gemini

# Standart Başlangıç Soruları (Kompakt Format)
VARSAYILAN_SORULAR = [
    {
        "no": 1,
        "konu": "Problemler",
        "soru": "Bir kırtasiyede A marka defterin fiyatı 30 TL, B marka defterin fiyatı 45 TL'dir. Toplam 10 adet defter alan bir öğrenci 360 TL ödediğine göre, kaç adet B marka defter almıştır?",
        "A": "3", "B": "4", "C": "5", "D": "6", "E": "7",
        "dogru": "B",
        "cozum": "45x + 30(10 - x) = 360 ==> 15x = 60 ==> x = 4 bulunur."
    },
    {
        "no": 2,
        "konu": "Üslü Sayılar",
        "soru": "2^(x+1) + 2^(x+2) = 48 olduğuna göre, x kaçtır?",
        "A": "1", "B": "2", "C": "3", "D": "4", "E": "5",
        "dogru": "C",
        "cozum": "2^x(2 + 4) = 48 ==> 6 · 2^x = 48 ==> 2^x = 8 ==> x = 3."
    },
    {
        "no": 3,
        "konu": "Köklü Sayılar",
        "soru": "√(48) + √(75) - √(108) işleminin sonucu kaçtır?",
        "A": "2√3", "B": "3√3", "C": "4√3", "D": "5√3", "E": "6√3",
        "dogru": "B",
        "cozum": "4√3 + 5√3 - 6√3 = 3√3."
    },
    {
        "no": 4,
        "konu": "Mutlak Değer",
        "soru": "|2x - 6| + |x - 3| = 12 denklemini sağlayan x değerlerinin toplamı kaçtır?",
        "A": "4", "B": "6", "C": "8", "D": "10", "E": "12",
        "dogru": "B",
        "cozum": "2|x - 3| + |x - 3| = 3|x - 3| = 12 ==> |x - 3| = 4 ==> x = 7 veya x = -1. Toplam = 6."
    }
]


def _ai_coklu_soru_uret(sinav, ders, konu, hedef_adet=20):
    """
    Yapay zekadan 10, 20 veya 30 adet kompakt ÖSYM sorusu üretir.
    Token sınırına takılmamak için 10'ar soruluk akıllı paketler halinde çeker.
    """
    tum_sorular = []
    paketler = (hedef_adet // 10) if hedef_adet >= 10 else 1
    kalan = hedef_adet % 10

    for p in range(paketler):
        adet = 10
        prompt = (
            f"{sinav} sınavı için {ders} dersinin '{konu}' konusunda tam {adet} adet ÖSYM sınav sorusu yaz.\n"
            "Kağıt israfı olmaması için gereksiz uzatma yapma, doğrudan soruları yaz.\n"
            "FORMAT (Birebir uy):\n"
            "[Soru]\n"
            "Soru metni buraya\n"
            "A) ... B) ... C) ... D) ... E) ...\n"
            "Doğru: A\n"
            "Çözüm: Kısaca çözüm\n"
        )
        ham = gemini.gemini_sor(prompt, "Sen ÖSYM soru komisyonu yazarısın. Formatı kesinlikle bozma.")
        ayrilan = _metinden_sorulari_cek(ham, konu, len(tum_sorular) + 1)
        tum_sorular.extend(ayrilan)

    if kalan > 0 and len(tum_sorular) < hedef_adet:
        prompt = f"{sinav} sınavı için {ders} dersi '{konu}' konusunda {kalan} soru yaz. [Soru] Soru metni A) B) C) D) E) Doğru: A Çözüm: ..."
        ham = gemini.gemini_sor(prompt, "ÖSYM soru komisyonu.")
        ayrilan = _metinden_sorulari_cek(ham, konu, len(tum_sorular) + 1)
        tum_sorular.extend(ayrilan)

    return tum_sorular if len(tum_sorular) >= 3 else VARSAYILAN_SORULAR


def _metinden_sorulari_cek(metin, konu, baslangic_no=1):
    """Yapay zekanın çıktısından soruları tek tek ayıklar."""
    sorular = []
    bloklar = re.split(r'\[Soru\]|\n(?=\d+[\).\s])', metin, flags=re.I)
    curr_no = baslangic_no

    for b in bloklar:
        if not b.strip() or len(b.strip()) < 30:
            continue
        a_m = re.search(r'A\)\s*(.*?)(?=\s*B\)|$)', b, re.DOTALL)
        b_m = re.search(r'B\)\s*(.*?)(?=\s*C\)|$)', b, re.DOTALL)
        c_m = re.search(r'C\)\s*(.*?)(?=\s*D\)|$)', b, re.DOTALL)
        d_m = re.search(r'D\)\s*(.*?)(?=\s*E\)|$)', b, re.DOTALL)
        e_m = re.search(r'E\)\s*(.*?)(?=\s*(?:Doğru|Cevap|Çözüm)|$)', b, re.DOTALL | re.I)

        dogru_m = re.search(r'(?:Doğru|Cevap)[\s:]*([A-E])', b, re.I)
        cozum_m = re.search(r'(?:Çözüm|Açıklama)[\s:]*(.*)', b, re.DOTALL | re.I)

        soru_metni = b[:a_m.start()].strip() if a_m else b.strip()
        soru_metni = re.sub(r'^\d+[\).\s]*', '', soru_metni).strip()

        if a_m and b_m and c_m and d_m:
            sorular.append({
                "no": curr_no,
                "konu": konu,
                "soru": soru_metni,
                "A": a_m.group(1).strip(),
                "B": b_m.group(1).strip(),
                "C": c_m.group(1).strip(),
                "D": d_m.group(1).strip(),
                "E": e_m.group(1).strip() if e_m else "-",
                "dogru": dogru_m.group(1).upper() if dogru_m else "A",
                "cozum": cozum_m.group(1).strip() if cozum_m else "Çözüm açıklaması hazırlandı."
            })
            curr_no += 1
    return sorular


def _osym_kitapcik_html(sorular, sinav, ders, konu, ogrenci):
    """
    GERÇEK 2 SÜTUNLU ÖSYM KİTAPÇIĞI (A4 KAĞIT TASARRUFLU):
    Sayfa ortadan ikiye bölünür, yazılar 11.5px'tir.
    20-30 soru sadece 2-3 yaprağa eksiksiz sığar!
    """
    soru_bloklari_html = ""
    cevap_tablosu = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        soru_bloklari_html += f"""
        <div class="soru-oge">
            <div class="soru-baslik-satir">
                <span class="soru-no-kutu">{s['no']}</span>
                <span class="soru-konu-etiket">[{s.get('konu', 'Soru')}]</span>
            </div>
            <div class="soru-metin-alani">
                {f_soru}
            </div>
            <div class="siklar-izgara">
                <div><b>A)</b> {s['A']}</div>
                <div><b>B)</b> {s['B']}</div>
                <div><b>C)</b> {s['C']}</div>
                <div><b>D)</b> {s['D']}</div>
                <div><b>E)</b> {s['E']}</div>
            </div>
        </div>
        """
        cevap_tablosu += f"""
        <div class="cevap-kutucuk">
            <b>{s['no']}:</b> <span style="color:#2563eb;">{s['dogru']}</span>
        </div>
        """

    html = f"""<!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>{sinav} {ders} - Deneme Kitapçığı</title>
        <style>
            @page {{
                size: A4;
                margin: 10mm 12mm 12mm 12mm;
            }}
            body {{
                font-family: -apple-system, "Segoe UI", Arial, sans-serif;
                color: #0f172a;
                background: #ffffff;
                margin: 0;
                padding: 0;
            }}
            .no-print {{
                text-align: right;
                padding: 10px 0;
                background: #f1f5f9;
                margin-bottom: 15px;
            }}
            .print-btn {{
                background: #2563eb;
                color: #fff;
                border: none;
                padding: 8px 18px;
                font-weight: 800;
                border-radius: 6px;
                cursor: pointer;
            }}
            .kitapcik-header {{
                border-bottom: 2px solid #0f172a;
                padding-bottom: 8px;
                margin-bottom: 14px;
                display: flex;
                justify-content: space-between;
                align-items: flex-end;
            }}
            .header-sol {{
                font-size: 14px;
                font-weight: 900;
                letter-spacing: 0.5px;
            }}
            .header-sag {{
                font-size: 11px;
                font-weight: 700;
                color: #475569;
            }}

            /* GERÇEK ÖSYM 2 SÜTUNLU DÜZEN (A4 TASARRUFU) */
            .kitapcik-iki-sutun {{
                column-count: 2;
                column-gap: 22px;
                column-rule: 1px solid #cbd5e1;
            }}
            .soru-oge {{
                break-inside: avoid;
                margin-bottom: 14px;
                padding-bottom: 12px;
                border-bottom: 0.5px solid #e2e8f0;
            }}
            .soru-baslik-satir {{
                display: flex;
                align-items: center;
                gap: 6px;
                margin-bottom: 5px;
            }}
            .soru-no-kutu {{
                background: #0f172a;
                color: #fff;
                font-size: 11px;
                font-weight: 900;
                padding: 1px 6px;
                border-radius: 3px;
            }}
            .soru-konu-etiket {{
                font-size: 10px;
                color: #64748b;
                font-weight: 700;
            }}
            .soru-metin-alani {{
                font-size: 11.5px;
                font-weight: 600;
                line-height: 1.45;
                color: #0f172a;
                margin-bottom: 8px;
            }}
            .siklar-izgara {{
                font-size: 11px;
                font-weight: 600;
                display: flex;
                flex-direction: column;
                gap: 4px;
            }}
            .cevap-anahtari-alani {{
                break-inside: avoid;
                margin-top: 20px;
                padding-top: 10px;
                border-top: 2px solid #0f172a;
            }}
            .cevap-kutucuk {{
                display: inline-block;
                border: 1px solid #94a3b8;
                padding: 2px 8px;
                margin: 2px;
                border-radius: 4px;
                font-size: 11px;
            }}
            @media print {{
                .no-print {{ display: none !important; }}
            }}
        </style>
    </head>
    <body>
        <div class="no-print">
            <button class="print-btn" onclick="window.print()">🖨️ Yazdır / PDF Olarak Kaydet</button>
        </div>

        <div class="kitapcik-header">
            <div class="header-sol">
                T.C. ÖSYM / MEB DENEME KİTAPÇIĞI
                <div style="font-size: 12px; font-weight: 700; color: #2563eb;">{sinav} • {ders.upper()} ({len(sorular)} SORU)</div>
            </div>
            <div class="header-sag">
                <b>Öğrenci:</b> {ogrenci} | <b>Kitapçık:</b> A
            </div>
        </div>

        <div class="kitapcik-iki-sutun">
            {soru_bloklari_html}
        </div>

        <div class="cevap-anahtari-alani">
            <div style="font-size: 12px; font-weight: 900; margin-bottom: 6px;">📌 CEVAP ANAHTARI:</div>
            {cevap_tablosu}
        </div>
    </body>
    </html>
    """
    return html


def sayfa(veri, kaydet, kart, G):
    A4_KONTRAST_CSS = """
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
.a4-kagit-govde {
    background-color: #FFFFFF !important;
    border: 2px solid #CBD5E1 !important;
    border-radius: 8px !important;
    padding: 24px 30px !important;
    margin: 15px auto 20px auto !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3) !important;
}
.a4-kagit-govde * { color: #0F172A !important; }
.a4-soru-kart {
    background-color: #FFFFFF !important;
    border: 1.5px solid #E2E8F0 !important;
    border-left: 5px solid #2563EB !important;
    border-radius: 6px !important;
    padding: 16px 20px !important;
    margin-bottom: 12px !important;
}
.a4-soru-kart * { color: #0F172A !important; }
div[role="radiogroup"] label {
    background-color: #F1F5F9 !important;
    border: 1.5px solid #94A3B8 !important;
    border-radius: 6px !important;
    padding: 6px 14px !important;
}
div[role="radiogroup"] label p {
    color: #0F172A !important;
    font-size: 14px !important;
    font-weight: 700 !important;
}
</style>
"""
    st.markdown(A4_KONTRAST_CSS, unsafe_allow_html=True)

    # 1. SINAV, DERS, KONU VE SORU SAYISI SEÇİMİ
    c1, c2, c3, c4 = st.columns([1.5, 1.5, 1.5, 1.2], gap="small")
    with c1:
        sinav_kategori = st.selectbox("Sınav:", ["YKS-TYT", "YKS-AYT", "KPSS"])
    with c2:
        dersler = ["Matematik", "Türkçe", "Fizik", "Kimya", "Biyoloji", "Tarih", "Coğrafya"]
        secilen_ders = st.selectbox("Ders:", dersler)
    with c3:
        konular = ["Problemler", "Temel Kavramlar", "Üslü-Köklü", "Paragraf", "Fonksiyonlar", "Tüm Konular (Karma)"]
        secilen_konu = st.selectbox("Konu:", konular)
    with c4:
        # İŞTE 10, 20 VEYA 30 SORU SEÇİMİ!
        hedef_adet = st.selectbox("Soru Sayısı:", [10, 20, 30], index=1)

    session_key = f"kitapcik_{sinav_kategori}_{secilen_ders}"
    if session_key not in st.session_state:
        st.session_state[session_key] = VARSAYILAN_SORULAR

    # 2. ÜST BUTONLAR (PDF İNDİR VE 20-30 SORULUK YENİ DENEME ÜRET)
    b1, b2 = st.columns([1.2, 1])
    with b1:
        sorular = st.session_state.get(session_key, VARSAYILAN_SORULAR)
        pdf_html = _osym_kitapcik_html(sorular, sinav_kategori, secilen_ders, secilen_konu, veri.get("isim", "Öğrenci"))
        st.download_button(
            label=f"📄 {len(sorular)} Soruluk A4 Kitapçığı İndir / Yazdır",
            data=pdf_html,
            file_name=f"OSYM_{sinav_kategori}_{secilen_ders}_{len(sorular)}Soru.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )
    with b2:
        if st.button(f"⚡ Yapay Zekadan {hedef_adet} Yeni Soru Üret", use_container_width=True):
            with st.spinner(f"Süper Hoca tam {hedef_adet} adet ÖSYM sorusu hazırlıyor, lütfen bekleyin..."):
                yeni_test = _ai_coklu_soru_uret(sinav_kategori, secilen_ders, secilen_konu, hedef_adet)
                if yeni_test:
                    st.session_state[session_key] = yeni_test
                    st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                    st.success(f"{len(yeni_test)} soru başarıyla hazırlandı!")
                    st.rerun()

    # 3. KİTAPÇIK ÜST BAŞLIĞI
    st.markdown(f"""
        <div class='a4-kagit-govde'>
            <div style='display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid #0f172a; padding-bottom:8px;'>
                <span style='font-size:15px; font-weight:900;'>📄 T.C. ÖSYM & MEB DENEME KİTAPÇIĞI</span>
                <span style='background:#0f172a; color:#fff !important; font-size:11px; font-weight:800; padding:2px 8px; border-radius:4px;'>KİTAPÇIK: A</span>
            </div>
            <div style='text-align:center; font-size:17px; font-weight:900; margin-top:8px;'>
                {sinav_kategori} • {secilen_ders.upper()} TESTİ ({len(sorular)} SORU)
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 4. SORULARIN EKRANDA ÇÖZÜLMESİ (KOMPAKT BOYUTTA)
    versiyon = st.session_state.get(f"v_{session_key}", 0)
    for i, s in enumerate(sorular):
        f_soru = s['soru'].replace('\n', '<br>')
        st.markdown(f"""
            <div class='a4-soru-kart'>
                <div style='display:flex; align-items:center; gap:8px;'>
                    <span style='background:#2563EB; color:#fff !important; font-size:11.5px; font-weight:900; padding:2px 7px; border-radius:4px;'>SORU {s.get('no', i + 1)}</span>
                    <span style='color:#64748B !important; font-size:11px; font-weight:700;'>[{s.get('konu', 'Soru')}]</span>
                </div>
                <div style='font-size:14.5px; font-weight:600; color:#0F172A !important; margin:8px 0; line-height:1.5;'>
                    {f_soru}
                </div>
            </div>
        """, unsafe_allow_html=True)

        secim = st.radio(
            f"Soru {s.get('no', i + 1)} Şıkkı:",
            [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
            key=f"a4_kmp_{session_key}_{versiyon}_{i}",
            index=None,
            horizontal=True
        )

        if secim:
            verilen = secim[0]
            if verilen == s["dogru"]:
                st.success(f"✅ DOĞRU! ({s['dogru']}) +1 Net")
            else:
                st.error(f"❌ YANLIŞ! Doğru: {s['dogru']}")

        with st.expander("💡 Çözüm Açıklaması"):
            st.markdown(f"**Doğru Şık:** {s['dogru']}")
            st.write(s.get("cozum", "Çözüm hazırlandı."))

        st.write("")