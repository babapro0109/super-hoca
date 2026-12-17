# -*- coding: utf-8 -*-
import os, json, re, datetime
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- TÜM SINAVLARIN RESMİ VE EKSİKSİZ MÜFREDAT KONU AĞACI ---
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
            "Kümeler & Kartezyen Çarpım", "Fonksiyonlar & Modelleme", "Permütasyon, Kombinasyon & Olasılık"
        ],
        "Tarih": [
            "İlk ve Orta Çağlarda Türk Dünyası", "İslam Medeniyetinin Doğuşu ve İlk Türk-İslam Devletleri",
            "Klasik Çağda Osmanlı Toplum ve Devlet Düzeni", "Kurtuluş Savaşı Hazırlık Dönemi & Genelgeler",
            "Milli Mücadele Cepheleri & Lozan", "Atatürk İlkeleri ve İnkılap Tarihi",
            "20. Yüzyıl Başlarında Dünya ve Osmanlı"
        ],
        "Coğrafya": [
            "İklim Bilgisi & Küresel İklim Değişimi", "Yerin Şekillenmesi, İç ve Dış Kuvvetler",
            "Türkiye'nin Yer Şekilleri ve Su Varlığı", "Nüfus, Yerleşme ve Göç Hareketleri",
            "Doğal Afetler & Afet Yönetimi", "Bölgeler ve Uluslararası Ulaşım Hatları", "Çevre ve Toplum İlişkisi"
        ],
        "Felsefe": [
            "Bilgi Felsefesi (Epistemoloji)", "Varlık Felsefesi (Ontoloji)", "Ahlak Felsefesi (Etik)",
            "Siyaset Felsefesi & Devlet Kuramları", "Sanat Felsefesi (Estetik)", "Bilim Felsefesi & Mantık",
            "Felsefi Akımlar ve Metin Analizi"
        ],
        "Fizik": [
            "Fiziksel Nicelikler & Bilimsel Düşünce", "Madde ve Özkütle", "Kuvvet, Hareket ve Newton Yasaları",
            "İş, Güç ve Enerji Dönüşümleri", "Isı, Sıcaklık ve Genleşme", "Elektrik Akımı ve Manyetizma",
            "Optik (Işık, Kırılma ve Aynalar)", "Dalgalar ve Ses Fiziği"
        ],
        "Kimya": [
            "Kimya Disiplinleri ve Madde", "Atom Modelleri ve Periyodik Sistem", "Kimyasal Türler Arası Etkileşimler",
            "Maddenin Halleri ve Gazlar", "Karışımlar ve Ayırma Yöntemleri", "Asitler, Bazlar ve Tuzlar",
            "Kimya Her Yerde & Çevre Kimyası"
        ],
        "Biyoloji": [
            "Canlıların Temel Bileşikleri", "Hücre Teorisi ve Organeller", "Hücre Zarından Madde Geçişleri",
            "Canlıların Sınıflandırılması", "Hücre Bölünmeleri (Mitoz-Mayoz)", "Kalıtım ve Genetik Çeşitlilik",
            "Ekosistem Ekolojisi ve Madde Döngüleri"
        ]
    },
    "YKS-AYT": {
        "Edebiyat": [
            "Şiir Bilgisi & Edebi Sanatlar", "İslamiyet Öncesi ve Geçiş Dönemi Türk Edebiyatı",
            "Halk Edebiyatı Geleneği",
            "Divan Edebiyatı (Nazım, Nesir ve Mazmunlar)", "Tanzimat Dönemi Roman ve Tiyatrosu",
            "Servet-i Fünun ve Fecr-i Ati Edebiyatı", "Milli Edebiyat ve Yeni Lisan",
            "Cumhuriyet Dönemi Şiiri", "Cumhuriyet Dönemi Roman ve Hikayesi", "Batı Edebi Akımları ve Metin Tahlili"
        ],
        "Matematik (AYT)": [
            "Polinomlar ve Çarpanlara Ayırma", "İkinci Dereceden Denklemler ve Eşitsizlikler", "Parabol Grafikleri",
            "Trigonometri ve Dönüşümler", "Logaritma Fonksiyonu ve Uygulamaları", "Diziler ve Seriler",
            "Limit ve Süreklilik", "Türev ve Geometrik Yorumu", "Türevin Fiziksel ve Ekstremum Uygulamaları",
            "Belirli ve Belirsiz İntegral", "İntegral ile Alan Hesabı"
        ],
        "Fizik (AYT)": [
            "Vektörler ve Bağıl Hareket", "Newton'ın Hareket Yasaları (Dinamik)", "Bir ve İki Boyutta Atış Hareketi",
            "İş, Enerji ve Güç", "İtme ve Çizgisel Momentum Korunumu", "Tork, Denge ve Kütle Merkezi",
            "Düzgün Çembersel Hareket", "Basit Harmonik Hareket", "Dalga Mekaniği ve Girişim",
            "Özel Görelilik Kuramı", "Atom Fiziği, Radyoaktivite ve Modern Fizik"
        ],
        "Kimya (AYT)": [
            "Modern Atom Teorisi ve Kuantum Sayıları", "Gaz Yasaları ve Kinetik Teori",
            "Sıvı Çözeltiler ve Koligatif Özellikler",
            "Kimyasal Tepkimelerde Enerji (Entalpi)", "Kimyasal Tepkime Hızları", "Kimyasal Denge ve Le Chatelier",
            "Sulu Çözelti Dengeleri (Asit-Baz & KÇÇ)", "Elektrokimya ve Piller",
            "Organik Kimyaya Giriş & Hidrokarbonlar"
        ],
        "Biyoloji (AYT)": [
            "Denetleyici ve Düzenleyici Sistem (Sinir & Endokrin)", "Duyu Organları Fizyolojisi",
            "Destek ve Hareket Sistemi", "Sindirim ve Dolaşım Sistemi", "Solunum ve Boşaltım Sistemi",
            "Nükleik Asitler ve Protein Sentezi", "Hücresel Solunum (Glikoliz, Krebs, ETS)",
            "Fotosentez ve Kemosentez", "Bitki Biyolojisi (Doku, Organ ve Taşınma)"
        ],
        "Tarih (AYT)": [
            "İlk Çağ Uygarlıkları ve Kültür Merkezleri", "Orta Çağda Dünya ve Feodalite",
            "İlk Türk-İslam Devletleri Siyaseti",
            "Osmanlı Askeri ve İdari Teşkilatı", "Avrupa'da Rönesans, Reform ve Aydınlanma",
            "19. Yüzyıl Osmanlı Islahatları ve Dağılma", "I. ve II. Dünya Savaşları Arasında Dünya",
            "Soğuk Savaş Dönemi ve Türk Dış Politikası"
        ],
        "Coğrafya (AYT)": [
            "Ekosistemlerin İşleyişi ve Madde Döngüleri", "Şehirlerin Fonksiyonları ve Etki Alanları",
            "Türkiye'nin Ekonomi Politikaları ve Sektörel Dağılım", "Türkiye'de Tarım, Hayvancılık, Maden ve Sanayi",
            "Küresel Ticaret, Hammadde ve Üretim Bölgeleri", "Çevre Sorunları ve Küresel Çevre Sözleşmeleri"
        ]
    },
    "KPSS": {
        "Genel Yetenek (Türkçe-Matematik)": [
            "Sözcükte, Cümlede ve Paragrafta Anlam", "Sözel Mantık ve Çıkarım", "Dilbilgisi ve Anlatım Bozukluğu",
            "Sayısal Mantık ve Akıl Yürütme", "Problemler (Sayı, Kesir, Yaş, Yüzde, Hız, İşçi)",
            "Grafik ve Tablo Yorumlama", "Kümeler, Olasılık ve Fonksiyonlar"
        ],
        "Tarih (KPSS)": [
            "İslamiyet Öncesi Türk Tarihi ve Kültürü", "İlk Türk-İslam Devletleri ve Medeniyeti",
            "Osmanlı Devleti Kuruluş ve Yükselme Dönemi", "Osmanlı Kültür ve Medeniyeti",
            "Osmanlı Devleti Dağılma ve Islahat Hareketleri", "Kurtuluş Savaşı Hazırlık ve Cepheler",
            "Atatürk Dönemi İç ve Dış Politika", "Çağdaş Türk ve Dünya Tarihi"
        ],
        "Coğrafya (KPSS)": [
            "Türkiye'nin Coğrafi Konumu ve Jeopolitiği", "Türkiye'nin Yer Şekilleri, Dağları ve Ovaları",
            "Türkiye'nin İklimi ve Bitki Örtüsü", "Türkiye'nin Nüfusu ve Göç Dinamikleri",
            "Türkiye'de Tarım, Hayvancılık ve Ormancılık", "Türkiye'nin Madenleri ve Enerji Kaynakları",
            "Türkiye'de Sanayi, Ulaşım ve Ticaret"
        ],
        "Vatandaşlık & Anayasa": [
            "Temel Hukuk Kavramları", "Devlet Biçimleri ve Hükümet Sistemleri", "Türk Anayasa Tarihi",
            "1982 Anayasası Temel İlkeleri", "Temel Hak ve Hürriyetler", "Yasama (TBMM Yapısı ve İşleyişi)",
            "Yürütme (Cumhurbaşkanlığı Teşkilatı)", "Yargı Organları ve Yüksek Mahkemeler",
            "İdare Hukuku ve Mahalli İdareler"
        ]
    },
    "ALES & DGS": {
        "Sözel Mantık & Paragraf": [
            "Sözel Mantık (Sıralama ve Tablo Kurguları)", "Paragrafta Anlam ve Ana Düşünce",
            "Cümle Tamamlama ve Akışı Bozan Cümle", "Metinlerarası İlişkiler ve Çıkarım", "Eleştirel Düşünme ve Yorum"
        ],
        "Sayısal Mantık & Akıl Yürütme": [
            "Sayı Dizileri ve Örüntü Analizi", "Tablo ve Grafik Çözümleme", "Şifreleme ve Kriptoloji Mantığı",
            "Oyun Teorisi ve Optimizasyon", "Geometrik ve Şekilsel Akıl Yürütme",
            "Modüler Aritmetik ve Denklem Kurguları"
        ]
    }
}

# --- TEMEL BAŞLANGIÇ SORULARI (HER İHTİMALE KARŞI) ---
VARSAYILAN_ORNEKLER = [
    {
        "no": 1, "baslik": "Kavramsal Derinlik ve Mantıksal Çözümleme",
        "soru": "Metin:\n“Bir alandaki uzmanlık, yalnızca formülleri ve kuralları ezbere bilmek değil; değişkenler arasındaki neden-sonuç bağını sezgisel ve rasyonel olarak kurabilmektir. Bir problemi çözerken ilk prensiplerden (first principles) hareket etmeyen bir zihin, yalnızca başkalarının kurduğu şablonları tekrar eder. Gerçek öğrenme ezberin bittiği, 'Neden?' sorusunun başladığı yerde gerçekleşir.”\n\nSoru:\nMetindeki 'ilk prensiplerden hareket etmek' ifadesini, ele aldığınız dersin temel mantığı açısından açıklayınız.",
        "cevap": "İlk prensiplerle düşünmek, bir konuyu en temel ve tartışmasız gerçeklerine kadar indirgeyip çözümü oradan sıfırdan inşa etmektir. Ezbere şablonlar yerine kavramın mantığını kavramak gerçek başarıyı getirir."
    }
]


def _ai_coklu_uzun_soru_uret(sinav, ders, konu, hedef_adet=10):
    """
    ÖĞRENCİNİN SEÇTİĞİ DERS, KONU VE ADETTE UZUN METİNLİ SORULARI ÜRETİR.
    Token sınırına takılmamak için 5'erli veya 10'arlı paketler halinde çeker.
    """
    tum_sorular = []
    kalan_hedef = hedef_adet
    adim = 5 if hedef_adet <= 10 else 10

    while kalan_hedef > 0:
        mevcut_istenen = min(kalan_hedef, adim)
        prompt = (
            f"{sinav} standartlarında, {ders} dersinin '{konu}' konusuna ÖZEL tam {mevcut_istenen} adet UZUN METİNLİ, ANALİTİK ve AÇIK UÇLU OKUDUĞUNU ANLAMA/MUHAKEME SORUSU yaz.\n"
            "KURALLAR:\n"
            "1. KESİNLİKLE A, B, C, D GİBİ ŞIKLAR KULLANMA!\n"
            "2. Her soru için önce 80-150 kelimelik zengin bir metin, vaka, deney veya olay örgüsü yaz.\n"
            "3. Metnin altına derinlemesine çıkarım ve analiz gerektiren soruyu ekle.\n"
            "4. Formatı AYNEN şöyle yap (kesinlikle bozma):\n"
            "[SORU] [Başlık] Metin: “...” Soru: ...\n"
            "[CEVAP] Model analitik çözüm ve ana fikir\n"
        )
        ham = gemini.gemini_sor(prompt, f"Sen {sinav} sınavında {ders} branşının ÖSYM başyazarısın.")
        parcalanan = _metinden_sorulari_cek(ham, len(tum_sorular) + 1)
        if parcalanan:
            tum_sorular.extend(parcalanan)
            kalan_hedef -= len(parcalanan)
        else:
            break

    return tum_sorular if len(tum_sorular) >= 1 else VARSAYILAN_ORNEKLER


def _metinden_sorulari_cek(metin, baslangic_no=1):
    sorular = []
    bloklar = re.split(r'\[SORU\]|\n(?=\d+[\).\s])', metin, flags=re.I)
    no = baslangic_no
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 30:
            continue
        c_m = re.search(r'\[CEVAP\]|CEVAP[\s:]*', b, re.I)
        if c_m:
            s_metin = b[:c_m.start()].strip()
            c_metin = b[c_m.end():].strip()
        else:
            s_metin = b.strip()
            c_metin = "Analitik metin çözümlemesi ve gerekçelendirme beklenmektedir."

        # Başlık ve temizleme
        b_match = re.search(r'\[(.*?)\]', s_metin)
        baslik = b_match.group(1).strip() if b_match else f"Analiz #{no}"
        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()

        if len(s_metin) > 25:
            sorular.append({"no": no, "baslik": baslik, "soru": s_metin, "cevap": c_metin})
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
        <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</div>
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
    # Üst Kontrol Alanı (Sınav, Ders, Konu ve Soru Sayısı)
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
        # ÖĞRENCİNİN KENDİ BELİRLEYECEĞİ SORU SAYISI!
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [5, 10, 15, 20, 25, 30], index=1)

    session_key = f"sb_dinamik_{secilen_sinav}_{secilen_ders}_{secilen_konu}_{hedef_adet}"

    # Soruları Üret Butonu
    col_u1, col_u2 = st.columns([2, 1.2])
    with col_u1:
        st.markdown(
            f"**Aktif Seçim:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}` ({hedef_adet} Soru Hedefi)")
    with col_u2:
        if st.button(f"⚡ Bu Konudan {hedef_adet} Soru Üret", use_container_width=True, type="primary"):
            with st.spinner(
                    f"Süper Hoca {secilen_sinav} {secilen_ders} - {secilen_konu} konusunda tam {hedef_adet} soru hazırlıyor..."):
                yeni = _ai_coklu_uzun_soru_uret(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)
                if yeni:
                    st.session_state[session_key] = yeni
                    st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                    st.success(f"{len(yeni)} adet soru başarıyla üretildi!")
                    st.rerun()

    # Eğer henüz üretilmediyse ilk seferde otomatik oluştur veya varsayılan göster
    if session_key not in st.session_state:
        st.session_state[session_key] = VARSAYILAN_ORNEKLER

    aktif_sorular = st.session_state.get(session_key, VARSAYILAN_ORNEKLER)
    ogrenci_adi = veri.get("isim", "Öğrenci")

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
                f"Soru {s['no']} Metin Çıkarımınız ve Analiziniz:",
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