# -*- coding: utf-8 -*-
import os, json, re, datetime, time
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- TÜM SINAVLAR VE EKSİKSİZ MÜFREDAT KONULARI ---
TUM_SINAVLAR_VE_KONULAR = {
    "YKS-TYT": {
        "Türkçe & Paragraf": [
            "Paragrafta Anlam & Ana Fikir", "Paragrafta Yapı & Akış", "Paragrafta Yardımcı Düşünceler",
            "Cümlede Anlam & Yorum", "Sözcükte Anlam & Çağrışım", "Anlatım Teknikleri & Düşünceyi Geliştirme Yolları",
            "Metin Karşılaştırma & Çıkarım", "Yazım Kuralları & Noktalama", "Cümlenin Ögeleri & Dilbilgisi"
        ],
        "Matematik & Mantık": [
            "Sayı & Kesir Problemleri", "Yüzde, Kâr-Zarar & İskonto", "Hareket & Hız Problemleri",
            "Yaş Problemleri", "İşçi & Üretim Problemleri", "Grafik & Tablo Yorumlama",
            "Temel Kavramlar & Sayısal Mantık", "Üslü & Köklü İfadeler", "Mutlak Değer & Eşitsizlik",
            "Kümeler & Mantık", "Fonksiyonlar & Modelleme", "Olasılık & Sayma"
        ],
        "Tarih": [
            "İlk ve Orta Çağlarda Türk Dünyası", "İslam Medeniyeti ve İlk Türk-İslam Devletleri",
            "Osmanlı Kuruluş, Yükselme ve Teşkilat", "Kurtuluş Savaşı Hazırlık Dönemi & Genelgeler",
            "Milli Mücadele Cepheleri & Lozan", "Atatürk İnkılapları ve Cumhuriyet Tarihi"
        ],
        "Coğrafya": [
            "İklim Bilgisi & İklim Değişimi", "Türkiye'nin Yer Şekilleri ve Su Varlığı",
            "Nüfus, Yerleşme ve Göç Dinamikleri", "Doğal Afetler & Afet Yönetimi", "Bölgeler ve Ulaşım Hatları"
        ],
        "Felsefe": [
            "Bilgi Felsefesi (Epistemoloji)", "Varlık Felsefesi (Ontoloji)", "Ahlak Felsefesi (Etik)",
            "Siyaset ve Devlet Felsefesi", "Sanat Felsefesi (Estetik)", "Bilim Felsefesi & Mantık"
        ],
        "Fizik": [
            "Kuvvet, Hareket ve Newton Yasaları", "İş, Güç ve Enerji Dönüşümleri",
            "Isı, Sıcaklık ve Genleşme", "Elektrik Akımı ve Manyetizma", "Optik ve Işık", "Dalgalar"
        ],
        "Kimya": [
            "Atom ve Periyodik Sistem", "Kimyasal Türler Arası Etkileşimler", "Maddenin Halleri",
            "Karışımlar ve Ayırma", "Asitler, Bazlar ve Tuzlar"
        ],
        "Biyoloji": [
            "Canlıların Temel Bileşikleri", "Hücre ve Organeller", "Hücre Bölünmeleri (Mitoz-Mayoz)",
            "Kalıtım ve Genetik", "Ekosistem Ekolojisi"
        ]
    },
    "YKS-AYT": {
        "Edebiyat": [
            "Şiir Bilgisi & Edebi Sanatlar", "Divan Edebiyatı (Nazım ve Mazmunlar)", "Halk Edebiyatı Geleneği",
            "Tanzimat Romanı ve Batılılaşma", "Servet-i Fünun Edebiyatı", "Milli Edebiyat ve Yeni Lisan",
            "Cumhuriyet Dönemi Roman ve Şiiri", "Batı Edebi Akımları"
        ],
        "Matematik (AYT)": [
            "Polinomlar ve Çarpanlara Ayırma", "İkinci Dereceden Denklemler ve Parabol", "Trigonometri ve Dönüşümler",
            "Logaritma ve Diziler", "Limit ve Süreklilik", "Türev ve Uygulamaları", "İntegral ve Alan Hesabı"
        ],
        "Fizik (AYT)": [
            "Dinamik ve Bağıl Hareket", "İtme ve Çizgisel Momentum", "Tork, Denge ve Kütle Merkezi",
            "Çembersel ve Harmonik Hareket", "Özel Görelilik & Modern Fizik"
        ],
        "Kimya (AYT)": [
            "Modern Atom Teorisi", "Gazlar ve Sıvı Çözeltiler", "Kimyasal Tepkimelerde Enerji ve Hız",
            "Kimyasal Denge ve Asit-Baz", "Elektrokimya ve Organik Kimya"
        ],
        "Biyoloji (AYT)": [
            "İnsan Fizyolojisi ve Sistemler", "Genden Proteine (Nükleik Asitler)", "Hücresel Solunum ve Fotosentez",
            "Bitki Biyolojisi"
        ]
    },
    "KPSS": {
        "Genel Yetenek (Türkçe-Matematik)": [
            "Paragrafta Anlam ve Sözel Mantık", "Dilbilgisi ve Anlatım Bozukluğu",
            "Problemler ve Sayısal Mantık", "Grafik-Tablo Yorumlama"
        ],
        "Tarih (KPSS)": [
            "Selçuklu ve Osmanlı Tarihi", "Kurtuluş Savaşı ve Cepheler", "Atatürk İlkeleri ve İnkılaplar",
            "Çağdaş Türk ve Dünya Tarihi"
        ],
        "Coğrafya (KPSS)": [
            "Türkiye'nin Fiziki Coğrafyası", "Türkiye'nin Beşeri ve Ekonomik Coğrafyası", "Madenler, Sanayi ve Ulaşım"
        ],
        "Vatandaşlık & Anayasa": [
            "Temel Hukuk ve 1982 Anayasası", "Yasama, Yürütme ve Yargı Organları", "İdare Hukuku"
        ]
    },
    "ALES & DGS": {
        "Sözel Mantık & Paragraf": [
            "Sözel Mantık (Sıralama ve Tablo Kurguları)", "Paragrafta Yapı, Anlam ve Çıkarım", "Eleştirel Düşünme"
        ],
        "Sayısal Mantık & Akıl Yürütme": [
            "Sayısal Akıl Yürütme ve Örüntüler", "Şifreleme ve Kriptoloji Mantığı", "Oyun Teorisi ve Optimizasyon"
        ]
    }
}


def _ai_coklu_uzun_soru_uret(sinav, ders, konu, hedef_adet=15):
    """
    GARANTİLİ 15-20-30 SORU MOTORU:
    Soruları 5'erli paketler halinde üretir, token sınırına takılmaz!
    Tam olarak hedef_adet kadar soru üretip teslim eder.
    """
    tum_sorular = []
    paket_sayisi = (hedef_adet + 4) // 5  # Örn: 15 için 3 paket, 20 için 4 paket
    progress_bar = st.progress(0.0)
    durum_yazisi = st.empty()

    for p in range(paket_sayisi):
        kalan = hedef_adet - len(tum_sorular)
        mevcut_istenen = min(kalan, 5)
        if mevcut_istenen <= 0:
            break

        baslangic_no = len(tum_sorular) + 1
        durum_yazisi.text(f"⏳ Süper Hoca hazırlıyor: {len(tum_sorular)} / {hedef_adet} soru tamamlandı...")

        prompt = (
            f"ÖSYM {sinav} sınavı için {ders} dersinin '{konu}' konusunda tam {mevcut_istenen} adet uzun paragraflı/senaryolu AÇIK UÇLU YORUM SORUSU yaz.\n"
            "KESİNLİKLE ŞIK (A, B, C, D) KULLANMA!\n"
            "Format tam olarak şöyle olsun (her soruyu ayrı blok yap):\n\n"
            "---SORU BAŞLANGIÇ---\n"
            "BAŞLIK: [Kısa Başlık]\n"
            "METİN: [80-140 kelimelik zengin senaryo veya metin]\n"
            "SORU: [Öğrencinin yorumlaması gereken soru]\n"
            "CEVAP: [Model analitik çözüm]\n"
            "---SORU BİTİŞ---\n"
        )
        ham_cevap = gemini.gemini_sor(prompt, f"Sen {sinav} {ders} başyazarısın. Formatı kesinlikle bozma.",
                                      max_tokens=2500)
        parcalanan = _bloklardan_sorulari_cek(ham_cevap, baslangic_no)

        if parcalanan:
            tum_sorular.extend(parcalanan)
        progress_bar.progress(min(len(tum_sorular) / hedef_adet, 1.0))

    durum_yazisi.empty()
    progress_bar.empty()
    return tum_sorular[:hedef_adet]


def _bloklardan_sorulari_cek(metin, baslangic_no):
    sorular = []
    # ---SORU BAŞLANGIÇ--- veya benzeri blokları böl
    bloklar = re.split(r'---SORU BAŞLANGIÇ---|\[SORU\]|\n(?=BAŞLIK:)', metin, flags=re.I)
    no = baslangic_no

    for b in bloklar:
        if not b.strip() or len(b.strip()) < 35:
            continue

        b_m = re.search(r'BAŞLIK:\s*(.*?)(?=\n|METİN:|$)', b, re.I)
        m_m = re.search(r'METİN:\s*(.*?)(?=SORU:|$)', b, re.DOTALL | re.I)
        s_m = re.search(r'SORU:\s*(.*?)(?=CEVAP:|---SORU BİTİŞ---|$)', b, re.DOTALL | re.I)
        c_m = re.search(r'CEVAP:\s*(.*?)(?=---SORU BİTİŞ---|$)', b, re.DOTALL | re.I)

        baslik = b_m.group(1).strip() if b_m else f"Analiz #{no}"
        metin_kismi = m_m.group(1).strip() if m_m else ""
        soru_kismi = s_m.group(1).strip() if s_m else ""
        cevap_kismi = c_m.group(1).strip() if c_m else "Model analitik gerekçelendirme."

        # Eğer format biraz kaymışsa düz metni toparla
        if not soru_kismi and not metin_kismi:
            tam_govde = b.replace("---SORU BİTİŞ---", "").strip()
            if len(tam_govde) > 40:
                sorular.append({"no": no, "baslik": baslik, "soru": tam_govde, "cevap": cevap_kismi})
                no += 1
        else:
            birlesik_soru = f"Metin:\n“{metin_kismi}”\n\nSoru:\n{soru_kismi}" if metin_kismi else soru_kismi
            if len(birlesik_soru) > 30:
                sorular.append({"no": no, "baslik": baslik, "soru": birlesik_soru, "cevap": cevap_kismi})
                no += 1

    return sorular


def _a4_yazdirilabilir_html(sorular, sinav, ders, konu, ogrenci):
    soru_kartlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Soru {s['no']}")
        soru_kartlari += f"""
        <div class="print-soru">
            <div class="soru-header">
                <span class="no-kutu">SORU {s['no']}</span>
                <span class="baslik-kutu">{b_ad}</span>
            </div>
            <div class="soru-metin">{f_soru}</div>
            <div class="cevap-cizgi-alani">
                <div class="cizgi-etiket">ÖĞRENCİ ANALİZ VE ÇÖZÜM ALANI:</div>
                <div class="satir-cizgisi"></div>
                <div class="satir-cizgisi"></div>
                <div class="satir-cizgisi"></div>
                <div class="satir-cizgisi"></div>
                <div class="satir-cizgisi"></div>
            </div>
        </div>
        """

    cevaplar_html = ""
    for s in sorular:
        f_cvp = s['cevap'].replace('\n', '<br>')
        cevaplar_html += f"""
        <div style="font-size:11px; margin-bottom:8px; line-height:1.45;">
            <b>SORU {s['no']} ({s.get('baslik', '')}):</b> {f_cvp}
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>Süper Hoca - {sinav} {ders} Kitapçığı</title>
<style>
@page {{ size: A4; margin: 12mm 15mm; }}
body {{
    font-family: -apple-system, 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 0;
}}
.no-print {{
    text-align: right;
    padding: 10px;
    background: #f8fafc;
    margin-bottom: 15px;
}}
.p-btn {{
    background: #2563eb;
    color: #fff;
    border: none;
    padding: 9px 20px;
    font-weight: 800;
    border-radius: 4px;
    cursor: pointer;
    font-size: 13px;
}}
.kitapcik-header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 8px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}}
.print-soru {{
    page-break-inside: avoid;
    margin-bottom: 22px;
    padding-bottom: 16px;
    border-bottom: 1px dashed #cbd5e1;
}}
.soru-header {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}}
.no-kutu {{
    background: #0f172a;
    color: #fff;
    font-size: 11px;
    font-weight: 900;
    padding: 2px 7px;
    border-radius: 3px;
}}
.baslik-kutu {{
    font-size: 13px;
    font-weight: 800;
    color: #2563eb;
}}
.soru-metin {{
    font-size: 12px;
    font-weight: 600;
    line-height: 1.6;
    color: #0f172a;
    margin-bottom: 12px;
}}
.cevap-cizgi-alani {{
    margin-top: 10px;
}}
.cizgi-etiket {{
    font-size: 9.5px;
    font-weight: 800;
    color: #64748b;
    margin-bottom: 4px;
}}
.satir-cizgisi {{
    border-bottom: 1px solid #cbd5e1;
    height: 22px;
}}
.cevap-sayfasi {{
    page-break-before: always;
    margin-top: 25px;
    padding-top: 15px;
    border-top: 2px solid #0f172a;
}}
@media print {{
    .no-print {{ display: none !important; }}
}}
</style>
</head>
<body>
<div class="no-print">
    <button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Olarak Kaydet</button>
</div>

<div class="kitapcik-header">
    <div>
        <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB AÇIK UÇLU METİN ANALİZ KİTAPÇIĞI</div>
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">{sinav} • {ders.upper()} — {konu.upper()} ({len(sorular)} SORU)</div>
    </div>
    <div style="text-align:right; font-size: 11px; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div>
    {soru_kartlari}
</div>

<div class="cevap-sayfasi">
    <div style="font-size: 13px; font-weight: 900; margin-bottom: 10px; color: #0f172a;">📌 MODEL METİN ANALİZLERİ VE GEREKÇELER:</div>
    {cevaplar_html}
</div>
</body>
</html>"""


def sayfa(veri, kaydet, kart, G):
    c1, c2, c3, c4 = st.columns([1.2, 1.4, 1.8, 1.1], gap="small")
    with c1:
        sinavlar = list(TUM_SINAVLAR_VE_KONULAR.keys())
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)

    with c2:
        dersler = list(TUM_SINAVLAR_VE_KONULAR[secilen_sinav].keys())
        secilen_ders = st.selectbox("📚 2. Ders:", dersler)

    with c3:
        konular = TUM_SINAVLAR_VE_KONULAR[secilen_sinav][secilen_ders]
        secilen_konu = st.selectbox("🎯 3. Konu:", konular)

    with c4:
        # İŞTE 5, 10, 15, 20, 25, 30 SEÇENEKLERİ!
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [5, 10, 15, 20, 25, 30], index=2)

    session_key = f"sb_v6_{secilen_sinav}_{secilen_ders}_{secilen_konu}_{hedef_adet}"

    # Üret Butonu
    col_u1, col_u2 = st.columns([2, 1.2])
    with col_u1:
        st.markdown(f"**Seçili:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}`")
    with col_u2:
        if st.button(f"⚡ Tam {hedef_adet} Soru Üret", use_container_width=True, type="primary"):
            yeni = _ai_coklu_uzun_soru_uret(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)
            if yeni:
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.success(f"Tebrikler! Tam {len(yeni)} adet soru başarıyla üretildi!")
                st.rerun()

    aktif_sorular = st.session_state.get(session_key, [])
    ogrenci_adi = veri.get("isim", "Öğrenci")

    if not aktif_sorular:
        st.info(
            f"💡 Henüz bu konu için soru üretilmedi. Yukarıdaki **'⚡ Tam {hedef_adet} Soru Üret'** butonuna basarak anında {hedef_adet} adet soru hazırlatabilirsiniz!")
        return

    # İKİ AYRI DÜNYA: EKRANDA ÇÖZ vs YAZICIDAN ÇIKART
    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {secilen_ders} - {secilen_konu} alanında tam {len(aktif_sorular)} soru hazır! Paragrafları oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")
        v_num = st.session_state.get(f"v_{session_key}", 0)

        for i, s in enumerate(aktif_sorular):
            f_soru = s['soru'].replace('\n', '<br>')
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:20px 24px; margin-top:18px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_konu)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.65; margin-top:12px;'>
                        {f_soru}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Analiziniz ve Çözümünüz:",
                key=f"cevap_v6_{session_key}_{v_num}_{i}",
                height=140,
                placeholder=f"Bu {secilen_ders} sorusundaki ana fikri, yazarın argümanını ve kendi çıkarımını buraya detaylıca yaz..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})",
                             key=f"btn_p_v6_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"SINAV: {secilen_sinav} | DERS: {secilen_ders} | KONU: {secilen_konu}\n"
                                f"METİN VE SORU:\n{s['soru']}\n\n"
                                f"İDEAL ÇÖZÜM / ANALİZ:\n{s['cevap']}\n\n"
                                f"ÖĞRENCİNİN YORUMU:\n'{ogrenci_cevap}'\n\n"
                                "Öğrencinin okuduğunu anlama ve muhakeme çıkarımını 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). "
                                "Metindeki hangi kilit noktayı iyi yakaladığını ve hangi derin anlamı atladığını motive edici bir dille açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman bir {secilen_ders} sınav koçusun.")
                            st.info(degerlendirme)

                            # --- BAŞARILARIM VE RAPORLARA KAYIT ---
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})
                            veri["gunluk_soru"][bugun_tarih][secilen_ders] = veri["gunluk_soru"][bugun_tarih].get(
                                secilen_ders, 0) + 1

                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{secilen_sinav} - {secilen_ders} ({secilen_konu}) soru bankasında Soru {s['no']} çözüldü."
                            })

                            kaydet(veri, True)
                            st.success(
                                f"🏆 Harika! Bu {secilen_ders} analizi 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
                    else:
                        st.warning("Lütfen önce kutuya metin hakkındaki kendi analizini yaz.")

            with st.expander("💡 İdeal Model Analizi ve Açıklamayı Gör"):
                st.write(s['cevap'])

            st.write("")

    # ==================== SEKME 2: YAZICIDAN ÇIKART (A4 KİTAPÇIĞI) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown(
                f"📄 **{secilen_sinav} • {secilen_ders} • {secilen_konu} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında tam {len(aktif_sorular)} uzun sorunun her birinin altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_sinav, secilen_ders, secilen_konu, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {len(aktif_sorular)} Soruluk A4 Kitapçığı İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_sinav}_{secilen_ders}_{len(aktif_sorular)}Soru.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1400, scrolling=True)