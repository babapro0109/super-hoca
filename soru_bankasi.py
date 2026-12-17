# -*- coding: utf-8 -*-
import os, json, re
import streamlit as st
import streamlit.components.v1 as components
import gemini

VARSAYILAN_MANTIK_SORULARI = [
    {
        "no": 1,
        "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
        "soru": "Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin ifadeleri şöyledir:\n\n"
                "• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n"
                "• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n"
                "• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n"
                "• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\n\n"
                "Dedektif bu 4 kişiden SADECE BİRİNİN DOĞRU, diğer üçünün ise tamamen yalan söylediğini tespit etmiştir. Buna göre evrakları çalan kimdir? İfadelerin doğruluk analizini adım adım yaparak gerekçelendiriniz.",
        "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda Ahmet ve Deniz yalan söylemiş, Burak ise doğru söylemiş olur; tek doğru şartı sağlanır."
    },
    {
        "no": 2,
        "baslik": "1000 İlaç Şişesi ve İkili Mantık",
        "soru": "Bir laboratuvarda 1000 adet şurup şişesinden 1 tanesi ölümcül virüs içermektedir. Virüslü damlayı tadan bir fare tam 24 saat sonra ölmektedir. Elinizde 10 adet denek faresi ve sadece 24 saatlik tek bir test süresi vardır. İkili sayı sistemi (binary) mantığını kurarak zehirli şişeyi tek seferde nasıl kesin olarak bulursunuz?",
        "cevap": "1000 şişe 10 bitlik binary kodla (2^10 = 1024 > 1000) numaralandırılır. 10 farenin her biri bir biti temsil eder. Örneğin 5 numaralı şişe (binary 0000000101), 1. ve 3. fareye içirilir. 24 saat sonra ölen fareler '1', yaşayanlar '0' kabul edilerek 10 haneli binary sayı okunur ve zehirli şişe doğrudan bulunur."
    },
    {
        "no": 3,
        "baslik": "Üç Bilge ve Renkli Şapkalar",
        "soru": "Birbirini gören ancak kendi şapkasını göremeyen 3 bilgeye 3 kırmızı ve 2 mavi şapka arasından rastgele birer şapka takılır. Gardiyan sırayla sorar:\n1. Bilge: 'Kendi rengimi bilmiyorum.'\n2. Bilge: 'Ben de bilmiyorum.'\nSıra 3. Bilgeye geldiğinde ise 'Ben şapkamın rengini kesinlikle biliyorum!' der. 3. Bilgenin şapkası ne renktir ve diğer iki bilgenin cevabından bunu nasıl çıkarmıştır?",
        "cevap": "KIRMIZI renktir. Eğer 2. ve 3. bilgenin ikisi birden mavi olsaydı 1. bilge kalan maviler bittiği için hemen kendi renginin kırmızı olduğunu anlardı. 1. bilmediğine göre ikisi birden mavi değildir. 2. bilge de sırası geldiğinde bilemediğine göre 3. bilge mavi olamaz; bunu anlayan 3. bilge kendi şapkasının kesinlikle kırmızı olduğunu anlar."
    },
    {
        "no": 4,
        "baslik": "Gece Köprü Geçişi ve Tek Meşale",
        "soru": "Dört dağcı (A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dk) karanlıkta en fazla 2 kişi taşıyan bir asma köprüden tek meşaleyle geçecektir. İki kişi birlikte geçerken yavaş olanın hızında yürünür ve meşalenin birisi tarafından geri getirilmesi şarttır. Dördü en az kaç dakikada karşıya geçebilir? Dakika dakika geçiş planını kurunuz.",
        "cevap": "En kısa süre 17 dakikadır. 1) A ve B geçer (2 dk). 2) A meşaleyi geri getirir (1 dk, toplam 3 dk). 3) En yavaş ikili olan C ve D birlikte geçer (10 dk, toplam 13 dk). 4) Karşıdaki B meşaleyi geri getirir (2 dk, toplam 15 dk). 5) A ve B birlikte karşıya geçer (2 dk, toplam 17 dk)."
    },
    {
        "no": 5,
        "baslik": "Üç Şalter ve Kapalı Oda",
        "soru": "Dışarıdaki 1, 2, 3 numaralı şalterlerden sadece biri kapalı odadaki klasik akkor telli ampulü yakmaktadır. Odaya yalnızca BİR KEZ girme hakkınız olduğuna göre doğru şalteri kesin olarak nasıl anlarsınız?",
        "cevap": "1. şalteri açıp 10 dakika bekleyin (ampulün ısınmasını sağlayın) ve kapatın. Hemen 2. şalteri açıp odaya girin. Lamba yanıyorsa doğru anahtar 2'dir. Lamba sönük ama ampul sıcaksa doğru anahtar 1'dir. Lamba sönük ve soğuksa hiç dokunulmayan 3 numaradır."
    },
    {
        "no": 6,
        "baslik": "Yalancılar Adası ve Yol Ayrımı",
        "soru": "Biri hep doğru, diğeri hep yalan söyleyen iki kardeş bir yol ayrımında durmaktadır. Yollardan biri hedefe, diğeri uçuruma gider. Kardeşlerden birine sorulacak TEK BİR SORU ile doğru yol nasıl kesin olarak bulunur?",
        "cevap": "'Diğer kardeşine doğru yolu sorsaydım bana nereyi gösterirdi?' sorusu sorulur. Her iki kardeş de kesinlikle YANLIŞ yolu gösterir. Gösterilen yolun tersine gidilerek doğru yol bulunur."
    },
    {
        "no": 7,
        "baslik": "Monty Hall Kapı Değiştirme Paradoksu",
        "soru": "3 kapıdan birinde araba, ikisinde keçi vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu içinde keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' der. Kazanma şansını artırmak için kapı değiştirilmeli midir? İhtimal hesabı ile açıklayınız.",
        "cevap": "KESİNLİKLE değiştirilmelidir. İlk seçilen kapının kazanma ihtimali 1/3'tür. Sunucu keçiyi bilerek elediği için kalan diğer kapının kazanma ihtimali 2/3'e (2 katına) çıkar. Kapıyı değiştirmek şansı %33'ten %66'ya katlar."
    },
    {
        "no": 8,
        "baslik": "Wason Dört Kart Seçim Mantığı",
        "soru": "Masanın üzerinde 4 kart durmaktadır: [E], [K], [4], [7]. Kural: 'Bir kartın bir yüzünde sesli harf varsa diğer yüzünde çift sayı olmalıdır.' Bu kuralın doğruluğunu test etmek için en az hangi kartları çevirmek zorundasınız?",
        "cevap": "[E] ve [7] kartları çevrilmelidir. [E] seslidir, arkasında çift sayı olup olmadığı test edilmelidir. [7] tek sayıdır, arkasında sesli harf çıkarsa kural bozulur. [4] ve [K] kartları kuralı bozamaz."
    },
    {
        "no": 9,
        "baslik": "Sonsuz Otel ve Yeni Müşteri Paradoksu",
        "soru": "Sonsuz sayıda odası olan ve her odası tamamen dolu bir Hilbert Oteli'ne yeni bir müşteri gelir. Müdür kimseyi dışarı atmadan ve tek kişilik oda kuralını bozmadan yeni müşteriye nasıl yer açar?",
        "cevap": "Her müşteriye 'Oda numaranız n ise n+1 numaralı odaya geçin' anonsu yapılır. Herkes bir sonraki odaya kayar; böylece 1 numaralı oda tamamen boşalır ve yeni müşteri oraya yerleştirilir."
    },
    {
        "no": 10,
        "baslik": "İki Kum Saati ile 15 Dakika Ölçümü",
        "soru": "Biri 7 dakikalık, diğeri 11 dakikalık iki kum saatini kullanarak tam 15 dakikalık süreyi nasıl ölçersiniz?",
        "cevap": "İkisini aynı anda başlatın. 7 bittiğinde 11'likte 4 dk kalır (bu anda süreyi başlatın). 11'lik bittiğinde 4 dk geçmiştir. Hemen 11'liği ters çevirip tam bitmesini bekleyin: 4 + 11 = 15 dakika ölçülür."
    }
]

def _ai_yeni_sorular_uret(kategori):
    prompt = (
        f"ÖSYM ALES ve mantık olimpiyatı standartlarında '{kategori}' konusunda 10 adet zihin zorlayıcı, hikayeli MANTIK SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D ŞIKLARI KULLANMA!\n"
        "Formatı kesinlikle şöyle yap:\n"
        "[SORU] [Başlık] Soru metni buraya\n"
        "[CEVAP] Kısa ve net mantıksal çözüm açıklaması\n"
    )
    ham = gemini.gemini_sor(prompt, "Sen dünyanın en iyi mantık olimpiyatı başyazarısın.")
    sorular = []
    bloklar = re.split(r'\[SORU\]|\n(?=\d+[\).\s])', ham)
    no = 1
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 30:
            continue
        c_m = re.search(r'\[CEVAP\]|CEVAP[\s:]*', b, re.I)
        if c_m:
            s_metin = b[:c_m.start()].strip()
            c_metin = b[c_m.end():].strip()
        else:
            s_metin = b.strip()
            c_metin = "Mantıksal gerekçelendirme beklenmektedir."
        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()
        if len(s_metin) > 20:
            sorular.append({"no": no, "baslik": f"Akıl Yürütme #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 5 else VARSAYILAN_MANTIK_SORULARI

def _a4_yazdirilabilir_html(sorular, kategori, ogrenci):
    """Yazıcı için 5 satır geniş çizgili cevap alanı olan gerçek A4 kağıdı."""
    soru_kartlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Senaryo {s['no']}")
        soru_kartlari += f"""
        <div class="print-soru">
            <div class="soru-header">
                <span class="no-kutu">SORU {s['no']}</span>
                <span class="baslik-kutu">{b_ad}</span>
            </div>
            <div class="soru-metin">{f_soru}</div>
            <div class="cevap-cizgi-alani">
                <div class="cizgi-etiket">ÖĞRENCİ ÇÖZÜM VE YORUM ALANI:</div>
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
            <b>SORU {s['no']} ({s.get('baslik','')}):</b> {f_cvp}
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>Süper Hoca - Mantık Sınav Kitapçığı</title>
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
    margin-bottom: 20px;
    padding-bottom: 14px;
    border-bottom: 1px dashed #cbd5e1;
}}
.soru-header {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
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
    font-size: 12.5px;
    font-weight: 800;
    color: #2563eb;
}}
.soru-metin {{
    font-size: 12px;
    font-weight: 600;
    line-height: 1.5;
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
        <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB MANTIKSAL AKIL YÜRÜTME TESTİ</div>
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">ALAN: {kategori.upper()} (10 SORULUK A4 FÖYÜ)</div>
    </div>
    <div style="text-align:right; font-size: 11px; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div>
    {soru_kartlari}
</div>

<div class="cevap-sayfasi">
    <div style="font-size: 13px; font-weight: 900; margin-bottom: 10px; color: #0f172a;">📌 AYRINTILI MANTIKSAL ÇÖZÜMLER VE İSPATLAR:</div>
    {cevaplar_html}
</div>
</body>
</html>"""

def sayfa(veri, kaydet, kart, G):
    # Üst Kontrol Alanı
    col1, col2 = st.columns([2, 1], gap="medium")
    with col1:
        alan = st.selectbox("🎯 Mantık Kategorisi:", ["Akıl Yürütme & Mantık", "Algoritma & Şifreleme", "Dedektiflik & Vaka Analizi", "Felsefe & Etik Paradokslar"])
    with col2:
        session_key = f"sb_ayrik_{alan}"
        if session_key not in st.session_state:
            st.session_state[session_key] = VARSAYILAN_MANTIK_SORULARI

        if st.button("⚡ 10 Yeni Mantık Sorusu Üret", use_container_width=True, type="primary"):
            with st.spinner("Yapay zeka 10 yeni senaryolu soru hazırlıyor..."):
                yeni = _ai_yeni_sorular_uret(alan)
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.rerun()

    aktif_sorular = st.session_state.get(session_key, VARSAYILAN_MANTIK_SORULARI)
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # İKİ AYRI DÜNYA: EKRANDA ÇÖZ vs YAZICIDAN ÇIKART
    sekme_coz, sekme_yazdir = st.tabs(["💻 Ekranda Canlı Çöz & Puanlat", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption("Soruları oku, kendi çözümünü aşağıdaki geniş alana yaz ve yapay zekaya 10 üzerinden puanlat!")
        v_num = st.session_state.get(f"v_{session_key}", 0)

        for i, s in enumerate(aktif_sorular[:10]):
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:18px 22px; margin-top:16px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', '')}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.6; margin-top:10px;'>
                        {s['soru']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            # GENİŞ CEVAP YAZMA ALANI (İSTEDİĞİ KADAR UZUN YAZABİLİR)
            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} İçin Çözüm ve Yorumun:",
                key=f"cevap_uzun_input_{session_key}_{v_num}_{i}",
                height=130,
                placeholder="Çözüm adımlarını, gerekçeni ve mantığını buraya detaylıca yaz..."
            )

            col_puan, col_bos = st.columns([1.5, 3])
            with col_puan:
                if st.button(f"🧠 Yorumumu Puanla (Soru {s['no']})", key=f"btn_puanla_uzun_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor..."):
                            prompt = (
                                f"SORU: {s['soru']}\n"
                                f"İDEAL ÇÖZÜM: {s['cevap']}\n"
                                f"ÖĞRENCİNİN YORUMU: '{ogrenci_cevap}'\n"
                                "Öğrencinin cevabını 10 üzerinden puanla (örn: 8/10), doğru yakaladığı noktaları ve eksik bıraktığı yerleri açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, "Sen uzman bir mantık sınav koçusun.")
                            st.info(degerlendirme)
                    else:
                        st.warning("Lütfen önce kutuya kendi çözümünü veya mantığını yaz.")

            with st.expander("💡 İdeal Model Çözümü Gör"):
                st.write(s['cevap'])

            st.write("")

    # ==================== SEKME 2: YAZICIDAN ÇIKART (A4 KİTAPÇIĞI) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown("📄 **A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında her sorunun altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Cevap Anahtarı** bulunur.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, alan, ogrenci_adi)
            st.download_button(
                label="🖨️ A4 Kitapçığı İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_Mantik_Kitapcik_{alan}.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        # Temiz ve izole A4 önizleme penceresi
        components.html(pdf_html, height=1200, scrolling=True)