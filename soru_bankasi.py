# -*- coding: utf-8 -*-
import os, json, re, random
import streamlit as st
import gemini

# --- HAZIR 20 ADET KOMPAKT ÖSYM YORUM VE MUHAKEME SORUSU ---
VARSAYILAN_YORUM_SORULARI = [
    {"no": 1, "konu": "Sayısal Mantık",
     "soru": "Bir satıcı ürünün fiyatını sabit tutup paket gramajını %20 azalttığında birim fiyattaki reel artış oranını matematiksel olarak açıklayınız.",
     "cevap": "Birim fiyat 1/0.8 = 1.25 olur; yani birim fiyatta %25 reel artış yaşanır."},
    {"no": 2, "konu": "Eleştirel Düşünme",
     "soru": "'Yapay zeka dili kusursuz kullanır ama insani yaşanmışlık sızısını aktaramaz.' görüşünü edebi yaratıcılık açısından değerlendiriniz.",
     "cevap": "Edebiyat teknik kurgudan ziyade öznel kusurlardan ve duygusal derinlikten beslenir; bu insana özgüdür."},
    {"no": 3, "konu": "Optimizasyon",
     "soru": "Bir dağıtım aracının hızının artması yakıt tüketimini artırırken mesai süresini kısaltmaktadır. Minimum maliyet noktası nasıl belirlenir?",
     "cevap": "Yakıt artış maliyeti ile kazanılan mesai ücretinin eşitlendiği marjinal denge noktasında toplam maliyet minimum olur."},
    {"no": 4, "konu": "Paragrafta Anlam",
     "soru": "Kalıcı yazarların sadece kendi iç dünyalarını değil sokağın sesini de eserlerine taşımasının sebebi ne olabilir?",
     "cevap": "Toplumsal gerçeklikle temas etmeyen metinler dönemsel kalır; insanlığın ortak hafızasına hitap edenler kalıcılaşır."},
    {"no": 5, "konu": "Fonksiyonel Muhakeme",
     "soru": "Bir nüfus her 10 yılda ikiye katlanırken kaynaklar doğrusal artmaktadır. Bu iki büyüme modeli arasındaki farkın yaratacağı sonucu yorumlayınız.",
     "cevap": "Üstel büyüme doğrusal büyümeyi kısa sürede katlar ve Malthusyen kaynak yetersizliği krizine yol açar."},
    {"no": 6, "konu": "Mantık & Çıkarım",
     "soru": "'Tüm başarılı öğrenciler planlıdır' önermesinden 'Planlı olan herkes başarılı olur' sonucu çıkarılabilir mi? Gerekçelendiriniz.",
     "cevap": "Çıkarılamaz. Planlı olmak başarı için zorunlu bir koşul olabilir ancak tek başına yeterli koşul değildir."},
    {"no": 7, "konu": "Tarihsel Analiz",
     "soru": "Amasya Genelgesi'ndeki 'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır' maddesi rejim değişikliğinin ilk işareti midir?",
     "cevap": "Evet, egemenliğin saraydan alınıp millet iradesine teslim edileceğini üstü kapalı ilan eden ilk ihtilal bildirgesidir."},
    {"no": 8, "konu": "Geometrik Bakış",
     "soru": "Eşit çevre uzunluğuna sahip geometrik şekiller arasında alanı en büyük olanın daire olmasının mantığını açıklayınız.",
     "cevap": "Köşe sayısı arttıkça şekil simetrikleşir ve aynı çevreyle daha fazla hacim/alan kuşatır (izoperimetrik teorem)."},
    {"no": 9, "konu": "Felsefi Yorum",
     "soru": "Dijital ortamda her bilginin kaydedildiği bir dünyada 'unutma hakkı' neden temel bir insan hakkı olarak savunulmaktadır?",
     "cevap": "İnsanın geçmiş hatalarından bağımsız olarak kendini yeniden inşa edebilmesi ve kişisel özgürlüğü için unutulmak şarttır."},
    {"no": 10, "konu": "Olasılık & Risk",
     "soru": "Bir piyango biletinin kazanma ihtimali milyonda bir iken insanların bu bileti alma motivasyonunu rasyonellik açısından tartışınız.",
     "cevap": "Düşük olasılığa rağmen ödülün büyüklüğü ve kayıp maliyetinin düşüklüğü psikolojik olarak rasyonel kabul edilir."},
    {"no": 11, "konu": "Sebep-Sonuç",
     "soru": "Bir dilde teknik terimlerin yabancı dilden doğrudan alınması o dilin düşünce üretme kapasitesini nasıl etkiler?",
     "cevap": "Kavram üretmeyen toplumlar düşünceyi de ithal eder; dilin kavramsal türetme yeteneği zayıflar."},
    {"no": 12, "konu": "Zaman Yönetimi",
     "soru": "Sınavda takıldığın soruda inatlaşmak ile turlama taktiği uygulamak arasındaki net farkını açıklayınız.",
     "cevap": "İnatlaşmak zaman ve moral tüketir; turlama taktiği ise kolay netleri cebe atıp zihne kuluçka süresi tanır."},
    {"no": 13, "konu": "Sosyal Psikoloji",
     "soru": "Sosyal medyada yankı odalarının (echo chamber) bireylerin eleştirel düşünme becerisine etkisini açıklayınız.",
     "cevap": "Kişi sadece kendi fikrini doğrulayan içeriklere maruz kalarak dogmatikleşir ve zıt görüşleri analiz etme yetisini kaybeder."},
    {"no": 14, "konu": "Fiziksel Denge",
     "soru": "Bir binanın depremde yıkılmaması için tamamen sert mi yoksa esnek mi tasarlanması gerekir? Gerekçelendiriniz.",
     "cevap": "Aşırı sert malzemeler kırılgan olur; esneklik sismik enerjiyi salınım yaparak sönümlemesini sağlar."},
    {"no": 15, "konu": "Veri Analizi",
     "soru": "Bir araştırmada 'Dondurma tüketimi arttıkça boğulma vakaları artıyor' sonucu bulunmuştur. Bu sebep-sonuç ilişkisi midir?",
     "cevap": "Hayır, gizli değişken havaların ısınmasıdır (yaz mevsimi). Aralarında korelasyon vardır ama nedensellik yoktur."},
    {"no": 16, "konu": "Edebi Üslup",
     "soru": "Yazıda 'söz sanatlarını bolca kullanmak' ile 'anlatımda duruluk' ilkeleri nasıl dengelenmelidir?",
     "cevap": "Sanat anlamı boğmamalı; süs fikrin önüne geçtiğinde duruluk ilkesi ihlal edilir ve metin yapaylaşır."},
    {"no": 17, "konu": "Matematik Felsefesi",
     "soru": "Sıfır sayısının tarihte bir basamak değeri ve yokluk simgesi olarak kabul edilmesinin matematiğe katkısını yorumlayınız.",
     "cevap": "Sıfır olmasaydı basamaklı sayı sistemi ve cebir kurulamazdı; hesaplama kapasitesi Roma rakamları gibi tıkanırdı."},
    {"no": 18, "konu": "Bilişsel Süreç",
     "soru": "Ders çalışırken pasif okuma yapmak yerine kendi kendine anlatmanın (Feynman Tekniği) öğrenmedeki farkı nedir?",
     "cevap": "Bilgiyi geri çağırma ve sadeleştirme çabası nöronal bağları güçlendirir; kavranmayan kör noktaları anında ortaya çıkarır."},
    {"no": 19, "konu": "Ekonomik Muhakeme",
     "soru": "Piyasada bir ürünün bollaşması fiyatını düşürürken neden pırlanta gibi az bulunan maddeler hayati olmasa da pahalıdır?",
     "cevap": "Değer paradoksu (Su-Pırlanta paradoksu); fiyatı belirleyen toplam fayda değil, marjinal fayda ve nadirliktir."},
    {"no": 20, "konu": "Sınav Stratejisi",
     "soru": "Deneme sınavından sonra sadece doğru/yanlış sayısına bakıp analizi bırakmanın öğrenciye maliyeti nedir?",
     "cevap": "Yapılan hataların kök nedeni (bilgi mi, dikkatsizlik mi) teşhis edilmediği için aynı hata gerçek sınavda tekrarlanır."}
]


def _ai_coklu_yorum_uret(sinav, ders, konu, hedef_adet=20):
    """Yapay zekadan tek seferde alt alta dizilecek 20-30 kompakt yorum sorusu çeker."""
    prompt = (
        f"{sinav} seviyesinde {ders} dersinin '{konu}' alanında tam {hedef_adet} adet net, kısa ve derin YORUM/MUHAKEME SORUSU yaz.\n"
        "KESİNLİKLE ŞIK (A, B, C, D) KULLANMA!\n"
        "Kağıda 20-30 soru sığabilmesi için sorular 1-2 cümlelik kompakt yapıda olsun.\n"
        "Format (Birebir uy):\n"
        "[SORU] Soru metni buraya\n"
        "[CEVAP] 1 cümlelik net analitik çözüm\n"
    )
    ham = gemini.gemini_sor(prompt, "ÖSYM soru komisyonu başyazarı.")
    ayrilan = _metinden_sorulari_cek(ham, konu)
    return ayrilan if len(ayrilan) >= 5 else VARSAYILAN_YORUM_SORULARI[:hedef_adet]


def _metinden_sorulari_cek(metin, konu):
    sorular = []
    bloklar = re.split(r'\[SORU\]|\n(?=SORU\s*\d+[:.]?)', metin, flags=re.I)
    no = 1
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 25:
            continue
        c_m = re.search(r'\[CEVAP\]|CEVAP[\s:]*', b, re.I)
        if c_m:
            soru_m = b[:c_m.start()].strip()
            cevap_m = b[c_m.end():].strip()
        else:
            soru_m = b.strip()
            cevap_m = "Analitik gerekçelendirme beklenmektedir."
        soru_m = re.sub(r'^(?:SORU\s*\d+[:.]?|\d+[\).\s]*)', '', soru_m).strip()
        if len(soru_m) > 15:
            sorular.append({"no": no, "konu": konu, "soru": soru_m, "cevap": cevap_m})
            no += 1
    return sorular


def _a4_kompakt_yazdir_html(sorular, sinav, ders, ogrenci):
    """
    20-30 SORUYU A4 KAĞIDINA SIĞDIRAN MOTOR:
    Tamamen alt alta tek sütun, 9.5 punto, minimal kenar boşluğu.
    Her sorunun altında öğrencinin not alacağı tek satır şık çizgi vardır.
    """
    soru_satirlari = ""
    cevap_satirlari = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', ' ')
        soru_satirlari += f"""
        <div class="print-soru-satir">
            <span class="p-no">{s['no']}.</span>
            <span class="p-metin">{f_soru}</span>
            <div class="p-cevap-alani">Cevap / Yorum: __________________________________________________________________________________</div>
        </div>
        """
        cevap_satirlari += f"""
        <div class="p-cevap-oge"><b>{s['no']}:</b> {s['cevap']}</div>
        """

    html = f"""<!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>{sinav} {ders} - {len(sorular)} Soruluk Yorum Föyü</title>
        <style>
            @page {{
                size: A4;
                margin: 8mm 10mm 10mm 10mm;
            }}
            body {{
                font-family: -apple-system, "Segoe UI", Arial, sans-serif;
                color: #0f172a;
                background: #fff;
                margin: 0;
                padding: 0;
                font-size: 9.5pt;
                line-height: 1.25;
            }}
            .no-print {{
                text-align: right;
                padding: 8px;
                background: #f1f5f9;
                margin-bottom: 10px;
            }}
            .print-btn {{
                background: #2563eb;
                color: #fff;
                border: none;
                padding: 8px 18px;
                font-weight: 800;
                font-size: 13px;
                border-radius: 4px;
                cursor: pointer;
            }}
            .p-header {{
                border-bottom: 1.5px solid #0f172a;
                padding-bottom: 4px;
                margin-bottom: 8px;
                display: flex;
                justify-content: space-between;
                align-items: flex-end;
            }}
            .p-baslik {{
                font-size: 12pt;
                font-weight: 900;
                text-transform: uppercase;
            }}
            .p-altbaslik {{
                font-size: 9pt;
                color: #2563eb;
                font-weight: 700;
            }}
            .p-bilgi {{
                font-size: 8.5pt;
                color: #475569;
                font-weight: 600;
            }}

            /* ALT ALTA ULTRA KOMPAKT DÜZEN (20-30 SORU SIĞDIRIR) */
            .print-soru-satir {{
                margin-bottom: 6px;
                padding-bottom: 4px;
                border-bottom: 0.5px solid #e2e8f0;
                page-break-inside: avoid;
            }}
            .p-no {{
                font-weight: 900;
                color: #0f172a;
                margin-right: 4px;
            }}
            .p-metin {{
                font-weight: 600;
                color: #0f172a;
            }}
            .p-cevap-alani {{
                color: #94a3b8;
                font-size: 8pt;
                margin-top: 3px;
            }}
            .p-cevaplar-bolumu {{
                margin-top: 14px;
                padding-top: 8px;
                border-top: 1.5px solid #0f172a;
                page-break-inside: avoid;
            }}
            .p-cevap-oge {{
                font-size: 8.5pt;
                color: #334155;
                margin-bottom: 3px;
                line-height: 1.2;
            }}
            @media print {{
                .no-print {{ display: none !important; }}
            }}
        </style>
    </head>
    <body>
        <div class="no-print">
            <button class="print-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Olarak Kaydet</button>
        </div>

        <div class="p-header">
            <div>
                <div class="p-baslik">T.C. ÖSYM / MEB AÇIK UÇLU MUHAKEME VE YORUM FÖYÜ</div>
                <div class="p-altbaslik">{sinav} • {ders.upper()} ({len(sorular)} SORU)</div>
            </div>
            <div class="p-bilgi">
                <b>Öğrenci:</b> {ogrenci} | <b>Tarih:</b> 2025/2026
            </div>
        </div>

        <div>
            {soru_satirlari}
        </div>

        <div class="p-cevaplar-bolumu">
            <div style="font-weight: 900; font-size: 9.5pt; margin-bottom: 5px; color: #0f172a;">📌 MODEL CEVAP ANAHTARI:</div>
            {cevap_satirlari}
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
    padding: 18px 24px !important;
    margin: 15px auto 18px auto !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3) !important;
}
.a4-kagit-govde * { color: #0F172A !important; }
.a4-kompakt-kart {
    background-color: #FFFFFF !important;
    border: 1.5px solid #E2E8F0 !important;
    border-left: 5px solid #F59E0B !important;
    border-radius: 6px !important;
    padding: 14px 18px !important;
    margin-bottom: 10px !important;
}
.a4-kompakt-kart * { color: #0F172A !important; }
</style>
"""
    st.markdown(A4_KONTRAST_CSS, unsafe_allow_html=True)

    # 1. KATEGORİ SEÇİMİ VE SORU SAYISI
    c1, c2, c3, c4 = st.columns([1.5, 1.5, 1.5, 1.2], gap="small")
    with c1:
        sinav_kategori = st.selectbox("Sınav:", ["YKS-TYT", "YKS-AYT", "KPSS"])
    with c2:
        dersler = ["Matematik & Mantık", "Türkçe & Paragraf", "Tarih & Felsefe", "Fen Bilimleri", "Genel Kültür"]
        secilen_ders = st.selectbox("Ders:", dersler)
    with c3:
        konular = ["Eleştirel Düşünme", "Sebep-Sonuç", "Optimizasyon", "Metin Yorumlama", "Sayısal Mantık"]
        secilen_konu = st.selectbox("Konu:", konular)
    with c4:
        # İŞTE 20 VE 30 SORU SEÇENEKLERİ!
        hedef_adet = st.selectbox("Soru Sayısı:", [20, 25, 30], index=0)

    session_key = f"foy_2030_{sinav_kategori}_{secilen_ders}"
    if session_key not in st.session_state:
        st.session_state[session_key] = VARSAYILAN_YORUM_SORULARI

    sorular = st.session_state.get(session_key, VARSAYILAN_YORUM_SORULARI)

    # 2. ÜST BUTONLAR: A4 PDF İNDİR VE 20-30 SORULUK YENİ FÖY YAZDIR
    b1, b2 = st.columns([1.3, 1])
    with b1:
        pdf_html = _a4_kompakt_yazdir_html(sorular, sinav_kategori, secilen_ders, veri.get("isim", "Öğrenci"))
        st.download_button(
            label=f"📄 {len(sorular)} Soruluk A4 Föyünü İndir / Yazdır",
            data=pdf_html,
            file_name=f"OSYM_{sinav_kategori}_{secilen_ders}_{len(sorular)}Soru_Foy.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )
    with b2:
        if st.button(f"⚡ Yapay Zekadan {hedef_adet} Yeni Soru Üret", use_container_width=True):
            with st.spinner(f"Süper Hoca tam {hedef_adet} adet ÖSYM muhakeme sorusu hazırlıyor..."):
                yeni = _ai_coklu_yorum_uret(sinav_kategori, secilen_ders, secilen_konu, hedef_adet)
                if yeni:
                    st.session_state[session_key] = yeni
                    st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                    st.success(f"{len(yeni)} açık uçlu soru föye eklendi!")
                    st.rerun()

    # 3. KİTAPÇIK ÜST BAŞLIĞI
    st.markdown(f"""
        <div class='a4-kagit-govde'>
            <div style='display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid #0f172a; padding-bottom:6px;'>
                <span style='font-size:15px; font-weight:900;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU YORUM FÖYÜ</span>
                <span style='background:#0f172a; color:#fff !important; font-size:11px; font-weight:800; padding:2px 8px; border-radius:4px;'>TOPLAM {len(sorular)} SORU</span>
            </div>
            <div style='text-align:center; font-size:16px; font-weight:900; margin-top:6px;'>
                {sinav_kategori} • {secilen_ders.upper()} ({len(sorular)} SORULUK ALT ALTA DİZİLİM)
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 4. SORULAR VE ANALİZ ALANI (TAMAMEN ALT ALTA VE NET)
    v_sayi = st.session_state.get(f"v_{session_key}", 0)
    for i, s in enumerate(sorular):
        f_soru = s['soru'].replace('\n', '<br>')
        st.markdown(f"""
            <div class='a4-kompakt-kart'>
                <div style='display:flex; align-items:center; gap:8px;'>
                    <span style='background:#0F172A; color:#FFF !important; font-size:11px; font-weight:900; padding:2px 7px; border-radius:3px;'>SORU {s.get('no', i + 1)}</span>
                    <span style='color:#64748B !important; font-size:11px; font-weight:700;'>[{s.get('konu', 'Yorum')}]</span>
                </div>
                <div style='font-size:14px; font-weight:700; color:#0F172A !important; margin:6px 0; line-height:1.5;'>
                    {f_soru}
                </div>
            </div>
        """, unsafe_allow_html=True)

        ogrenci_cevap = st.text_input(
            f"Soru {s.get('no', i + 1)} Kısa Yorumun / Cevabın:",
            key=f"cevap_input_{session_key}_{v_sayi}_{i}",
            placeholder="Cevabını veya mantığını yaz..."
        )

        col_b1, col_b2 = st.columns([1, 4])
        with col_b1:
            if st.button(f"🧠 Puanla (#{s.get('no', i + 1)})", key=f"btn_p_{session_key}_{v_sayi}_{i}"):
                if ogrenci_cevap.strip():
                    with st.spinner("Puanlanıyor..."):
                        p = f"Soru: {s['soru']}\nDoğru: {s['cevap']}\nÖğrenci: {ogrenci_cevap}\n10 üzerinden puan ver ve 1 cümleyle açıkla."
                        degerlendirme = gemini.gemini_sor(p, "Sınav koçusun.")
                        st.info(degerlendirme)
                else:
                    st.warning("Önce cevabını yaz.")

        with st.expander("💡 Model Çözümü Gör"):
            st.markdown(f"**Doğru Analiz:** {s['cevap']}")

        st.write("")