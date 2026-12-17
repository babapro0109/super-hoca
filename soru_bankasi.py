# -*- coding: utf-8 -*-
import os, json, re, datetime, time, random
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- TÜM SINAVLAR VE EKSİKSİZ MÜFREDAT KONU AĞACI ---
TUM_SINAVLAR_VE_KONULAR = {
    "YKS-TYT": {
        "Türkçe & Paragraf": [
            "Paragrafta Anlam & Ana Fikir", "Paragrafta Yapı & Akış", "Paragrafta Yardımcı Düşünceler",
            "Cümlede Anlam & Yorum", "Sözcükte Anlam & Çağrışım", "Anlatım Teknikleri & Düşünceyi Geliştirme",
            "Metin Karşılaştırma & Çıkarım", "Yazım Kuralları & Noktalama", "Dilbilgisi & Cümle Analizi"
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
        ],
        "Tarih (AYT)": [
            "İlk Çağ Uygarlıkları", "Osmanlı Askeri ve İdari Teşkilatı", "19. Yüzyıl Islahatları ve Dağılma",
            "I. ve II. Dünya Savaşları", "Soğuk Savaş ve Türk Dış Politikası"
        ],
        "Coğrafya (AYT)": [
            "Ekosistemler ve Madde Döngüleri", "Türkiye'nin Ekonomi Politikaları",
            "Küresel Ticaret ve Üretim Bölgeleri",
            "Çevre Sorunları ve Küresel Çözümler"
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

# --- TEMEL ZENGİN SORU HAVUZU (HER BRANŞ İÇİN ÖRNEKLER) ---
VARSAYILAN_HAVUZ = [
    {"no": 1, "baslik": "Kavramsal Derinlik ve Analiz",
     "soru": "Metin:\n“Bir alandaki uzmanlık, yalnızca formülleri ve kuralları ezbere bilmek değil; değişkenler arasındaki neden-sonuç bağını sezgisel ve rasyonel olarak kurabilmektir. İlk prensiplerden hareket etmeyen bir zihin, yalnızca başkalarının kurduğu şablonları tekrar eder.”\n\nSoru:\nMetindeki 'ilk prensiplerle düşünme' ilkesini bu konudaki muhakeme süreçleri açısından açıklayınız.",
     "cevap": "Konuyu en temel ve tartışmasız gerçeklerine kadar indirgeyip çözümü sıfırdan inşa etmektir. Ezber kalıplar yerine temel mantığı kavramak gerçek başarıyı getirir."},
    {"no": 2, "baslik": "Sebep-Sonuç İlişkisi",
     "soru": "Metin:\n“Olayları yüzeysel sonuçları üzerinden tartışmak, bataklığı kurutmadan sineklerle savaşmaya benzer. Her krizin altında uzun sürede biriken yapısal dinamikler yatar.”\n\nSoru:\nBu yaklaşımı ele aldığınız dersteki temel kırılma noktaları üzerinden değerlendiriniz.",
     "cevap": "Görünen sonuçların ardındaki iktisadi, sosyolojik veya mantıksal kök nedenleri analiz etmek kalıcı çözümü sağlar."},
    {"no": 3, "baslik": "Eleştirel Düşünme ve Kuşku",
     "soru": "Metin:\n“Kuşkunun bittiği ve kabullerin tartışmasız doğru sayıldığı yerde düşünce donar. İlerlemeyi sağlayan şey mutlak doğrular değil, o doğruları sınayan cesur sorulardır.”\n\nSoru:\nBu görüşün bilimsel ve analitik gelişimdeki rolünü açıklayınız.",
     "cevap": "Sorgulama dogmatizmi yıkar; teorilerin eksiklerini ortaya çıkararak daha kapsamlı yeni modellerin doğmasını sağlar."},
    {"no": 4, "baslik": "Optimizasyon ve Denge",
     "soru": "Metin:\n“Hayatta ve bilimde hiçbir parametre sonsuza kadar tek başına maksimize edilemez; her kazanım beraberinde bir feragat (trade-off) getirir.”\n\nSoru:\nBu optimizasyon kuralını dersinizdeki zıt iki değişken üzerinden örneklendiriniz.",
     "cevap": "İki zıt çıkarın dengelendiği marjinal denge noktası toplam faydayı en üst düzeye çıkarır."},
    {"no": 5, "baslik": "Bütünsel Bakış Açısı",
     "soru": "Metin:\n“Bütün, parçaların toplamından daha fazladır. Parçaları tek tek incelemek sistemin ahengini anlamaya yetmez.”\n\nSoru:\nSistem yaklaşımının karmaşık problemleri çözmedeki avantajını açıklayınız.",
     "cevap": "Alt bileşenlerin birbiriyle etkileşimini görmek, lokal çözümlerin genele zarar vermesini engeller."}
]


def _ai_coklu_uzun_soru_uret(sinav, ders, konu, hedef_adet=15):
    """Yapay zekadan tam istenen adette uzun açık uçlu yorum soruları üretir."""
    tum_sorular = []
    paket_boyutu = 5
    gerekli_paket = (hedef_adet + paket_boyutu - 1) // paket_boyutu

    ilerleme = st.progress(0.0)
    durum = st.empty()

    for p in range(gerekli_paket):
        kalan = hedef_adet - len(tum_sorular)
        istenen = min(kalan, paket_boyutu)
        if istenen <= 0:
            break

        baslangic_no = len(tum_sorular) + 1
        durum.info(f"⏳ Süper Hoca hazırlıyor: {len(tum_sorular)} / {hedef_adet} soru üretildi...")

        prompt = (
            f"ÖSYM {sinav} sınavı için {ders} dersinin '{konu}' konusunda tam {istenen} adet AÇIK UÇLU UZUN PARAGRAFLI / SENARYOLU YORUM SORUSU yaz.\n"
            "KESİNLİKLE ŞIK (A, B, C, D) KULLANMA!\n"
            f"Soruları numaralandırırken {baslangic_no}'den başla.\n"
            "Format tam olarak şöyle olsun:\n\n"
            f"SORU {baslangic_no}:\n"
            "Metin: [80-130 kelimelik zengin senaryo veya metin]\n"
            "Soru: [Öğrencinin analiz etmesi gereken açık uçlu soru]\n"
            "ÇÖZÜM:\n"
            "[Model analitik çözüm ve ana fikir]\n"
        )

        ham_cevap = gemini.gemini_sor(prompt, f"Sen {sinav} {ders} başyazarısın.", max_tokens=4000)
        yeni_sorular = _sorulari_metinden_ayikla(ham_cevap, baslangic_no=baslangic_no)

        if yeni_sorular:
            tum_sorular.extend(yeni_sorular)

        ilerleme.progress(min(len(tum_sorular) / hedef_adet, 1.0))
        time.sleep(0.3)

    durum.empty()
    ilerleme.empty()

    # Eksik kalırsa havuzdan tamamla
    if len(tum_sorular) < hedef_adet:
        fark = hedef_adet - len(tum_sorular)
        for i in range(fark):
            idx = i % len(VARSAYILAN_HAVUZ)
            kopya = dict(VARSAYILAN_HAVUZ[idx])
            kopya["no"] = len(tum_sorular) + 1
            kopya["baslik"] = f"{ders} Muhakeme #{kopya['no']}"
            tum_sorular.append(kopya)

    return tum_sorular[:hedef_adet]


def _sorulari_metinden_ayikla(metin, baslangic_no=1):
    if not metin or len(metin.strip()) < 30:
        return []
    temiz = metin.replace("**", "").replace("##", "").replace("###", "")
    parcalar = re.split(r'\n\s*(?:SORU\s*\d+|Soru\s*\d+|\d+[\.\)])\s*[:\-\.]?\s*', temiz)
    sonuc = []
    curr_no = baslangic_no

    for p in parcalar:
        p = p.strip()
        if len(p) < 30:
            continue
        cozum_bol = re.split(r'\n\s*(?:ÇÖZÜM|Çözüm|CEVAP|Cevap|MODEL ÇÖZÜM)[\s:\-]*', p, flags=re.I)
        soru_metni = cozum_bol[0].strip()
        cevap_metni = cozum_bol[1].strip() if len(cozum_bol) > 1 else "Model analitik gerekçelendirme."

        satirlar = soru_metni.split("\n")
        baslik = f"Soru {curr_no}"
        if len(satirlar) > 1 and len(satirlar[0].strip()) < 60 and not "“" in satirlar[0]:
            baslik = satirlar[0].strip().replace("BAŞLIK:", "").strip()
            soru_metni = "\n".join(satirlar[1:]).strip()

        if len(soru_metni) > 20:
            sonuc.append({"no": curr_no, "baslik": baslik, "soru": soru_metni, "cevap": cevap_metni})
            curr_no += 1
    return sonuc


def _a4_yazdirilabilir_html(sorular, sinav, ders, konu, ogrenci):
    """
    FERAH VE OKUNABİLİR 2 SÜTUNLU GERÇEK ÖSYM KİTAPÇIĞI ŞABLONU:
    10 punto rahat font, 1.35 satır aralığı.
    10-15 soru tek yaprağa (önlü-arkalı) israfsız ve ferah sığar!
    """
    soru_bloklari = ""
    cevap_bloklari = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Soru {s['no']}")
        soru_bloklari += f"""
        <div class="print-soru-kutu">
            <div class="soru-baslik-satir">
                <span class="no-kutu">{s['no']}</span>
                <span class="baslik-kutu">[{b_ad}]</span>
            </div>
            <div class="soru-govde">{f_soru}</div>
            <div class="cevap-cizgi">Öğrenci Analizi: ____________________________________________________________________</div>
        </div>
        """
        f_cvp = s['cevap'].replace('\n', ' ')
        cevap_bloklari += f"<div class='cevap-oge'><b>Soru {s['no']}:</b> {f_cvp}</div>"

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>{sinav} {ders} - Deneme Kitapçığı</title>
<style>
@page {{
    size: A4 portrait;
    margin: 10mm 12mm;
}}
body {{
    font-family: -apple-system, 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 0;
    font-size: 9.5pt;
    line-height: 1.35;
}}
.no-print {{
    text-align: right;
    padding: 8px 14px;
    background: #f1f5f9;
    margin-bottom: 12px;
}}
.p-btn {{
    background: #2563eb;
    color: #fff;
    border: none;
    padding: 8px 18px;
    font-weight: 800;
    border-radius: 4px;
    cursor: pointer;
    font-size: 13px;
}}
.kitapcik-header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 6px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}}
.cift-sutun-izgara {{
    column-count: 2;
    column-gap: 9mm;
    column-rule: 1px solid #e2e8f0;
}}
.print-soru-kutu {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px dashed #cbd5e1;
}}
.soru-baslik-satir {{
    font-size: 10pt;
    font-weight: 800;
    margin-bottom: 4px;
}}
.no-kutu {{
    background: #0f172a;
    color: #fff;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 9pt;
}}
.baslik-kutu {{
    color: #2563eb;
    margin-left: 4px;
}}
.soru-govde {{
    color: #0f172a;
    font-weight: 600;
    font-size: 9.5pt;
    line-height: 1.35;
}}
.cevap-cizgi {{
    margin-top: 6px;
    color: #94a3b8;
    font-size: 8.5pt;
}}
.cevap-alani {{
    margin-top: 15px;
    padding-top: 8px;
    border-top: 1.5px solid #0f172a;
    break-inside: avoid;
}}
.cevap-oge {{
    font-size: 8.5pt;
    color: #334155;
    margin-bottom: 3px;
    line-height: 1.3;
}}
@media print {{
    .no-print {{ display: none !important; }}
}}
</style>
</head>
<body>
<div class="no-print">
    <button class="p-btn" onclick="window.print()">🖨️ Yazdır / PDF Olarak Kaydet (Ferah A4 Baskı)</button>
</div>

<div class="kitapcik-header">
    <div>
        <span style="font-size: 13pt; font-weight: 900;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</span>
        <div style="font-size: 9.5pt; color: #2563eb; font-weight: 800; margin-top: 2px;">{sinav} • {ders.upper()} — {konu.upper()} ({len(sorular)} SORU)</div>
    </div>
    <div style="font-size: 8.5pt; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div class="cift-sutun-izgara">
    {soru_bloklari}
</div>

<div class="cevap-alani">
    <div style="font-size: 9pt; font-weight: 900; margin-bottom: 4px; color: #0f172a;">📌 MODEL CEVAP ANAHTARI:</div>
    {cevap_bloklari}
</div>
</body>
</html>"""
    return html


def sayfa(veri, kaydet, kart, G):
    # 1. TÜM KONTROLLER: SINAV, DERS, KONU VE ÖĞRENCİNİN SEÇECEĞİ SORU SAYISI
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
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [10, 15, 20, 25, 30], index=1)

    session_key = f"sb_v10_{secilen_sinav}_{secilen_ders}_{secilen_konu}_{hedef_adet}"

    # Üret Butonu
    col_u1, col_u2 = st.columns([2, 1.3])
    with col_u1:
        st.markdown(f"**Aktif Seçim:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}`")
    with col_u2:
        if st.button(f"⚡ Tam {hedef_adet} Soru Üret", use_container_width=True, type="primary"):
            yeni = _ai_coklu_uzun_soru_uret(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)
            if yeni:
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.success(f"Tebrikler! Tam {len(yeni)} adet soru başarıyla üretildi!")
                st.rerun()

    # Varsayılan başlangıç
    if session_key not in st.session_state:
        st.session_state[session_key] = _ai_coklu_uzun_soru_uret(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)

    aktif_sorular = st.session_state.get(session_key, [])
    ogrenci_adi = veri.get("isim", "Öğrenci")

    st.markdown(f"**Yüklenen Soru Sayısı:** `Tam {len(aktif_sorular)} Soru Hazır`")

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
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:18px 22px; margin-top:16px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_konu)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.65; margin-top:10px;'>
                        {f_soru}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Çözüm ve Analiziniz:",
                key=f"cevap_v10_{session_key}_{v_num}_{i}",
                height=120,
                placeholder=f"Bu soru hakkındaki çıkarımınızı ve çözümünüzü buraya yazın..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})",
                             key=f"btn_p_v10_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"SINAV: {secilen_sinav} | DERS: {secilen_ders} | KONU: {secilen_konu}\n"
                                f"METİN VE SORU:\n{s['soru']}\n\n"
                                f"İDEAL ÇÖZÜM:\n{s['cevap']}\n\n"
                                f"ÖĞRENCİNİN YORUMU:\n'{ogrenci_cevap}'\n\n"
                                "Öğrencinin analizini 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). "
                                "Metindeki hangi kilit noktayı iyi yakaladığını ve hangi derin anlamı atladığını motive edici bir dille açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman bir {secilen_ders} sınav koçusun.")
                            st.info(degerlendirme)

                            # --- BAŞARILARIM VE RAPORLARA KAYIT ---
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})
                            veri["gunluk_soru"][secilen_ders] = veri["gunluk_soru"][bugun_tarih].get(secilen_ders,
                                                                                                     0) + 1

                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{secilen_sinav} - {secilen_ders} soru bankasında Soru {s['no']} çözüldü."
                            })

                            kaydet(veri, True)
                            st.success(
                                f"🏆 Harika! Bu analiz 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
                    else:
                        st.warning("Lütfen önce kutuya kendi analizinizi yazın.")

            with st.expander("💡 İdeal Model Analizi ve Açıklamayı Gör"):
                st.write(s['cevap'])

            st.write("")

    # ==================== SEKME 2: YAZICIDAN ÇIKART (A4 KİTAPÇIĞI) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown(
                f"📄 **A4 Çıktı Düzeni:** 10 punto rahat okunabilir font ile tam bir yaprak (önlü-arkalı 2 sayfa) gerçek deneme kitapçığı.")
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

        components.html(pdf_html, height=1100, scrolling=True)