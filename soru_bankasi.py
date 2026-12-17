# -*- coding: utf-8 -*-
import os, json, re, datetime
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- SINAV VE DERSLERE GÖRE KAPSAMLI AÇIK UÇLU YORUM SORU HAVUZU ---
VARSAYILAN_SORU_HAVUZU = {
    "Türkçe & Paragraf": [
        {
            "no": 1,
            "baslik": "Kelimelerin Sessiz Mimarisi",
            "soru": "Bir yazar şöyle der: 'Yapay zekanın ürettiği metinler kusursuz bir dilbilgisine sahip olabilir ancak bir insanın kırık dökük cümlelerindeki yaşanmışlık sızısını asla taklit edemez.' Yazarın bu görüşünü edebi yaratıcılıkta 'kusursuz teknik' ile 'öznel insani deneyim' ilişkisi açısından yorumlayınız.",
            "cevap": "Edebiyat yalnızca kurallara uygun cümle dizimi değil; duyguların, zaafların ve öznel travmaların aktarımıdır. Yapay zeka var olan şablonları harmanlarken insan kendi kırılganlıklarından özgün bir üslup doğurur. Edebiyatta kusur samimiyetin göstergesidir."
        },
        {
            "no": 2,
            "baslik": "Sokağın Dili ve Kalıcılık",
            "soru": "Kalıcı yazarların sadece kendi fildişi kulelerindeki iç dünyalarını değil, sokağın sesini ve halkın canlı dilini de eserlerine taşımasının edebiyatın kalıcılığı üzerindeki etkisini gerekçelendirerek tartışınız.",
            "cevap": "Toplumsal gerçeklikle temas etmeyen metinler dönemsel bir heves olarak kalır. İnsanlığın ortak acılarına, sokağın nabzına ve dilin yaşayan zenginliğine dokunan metinler zamana direnerek evrenselleşir."
        }
    ],
    "Edebiyat": [
        {
            "no": 1,
            "baslik": "Divan ve Garip Şiiri Karşıtlığı",
            "soru": "Divan şiirindeki 'ağır mazmunlar ve saray estetiği' ile Garip akımının (Orhan Veli ve arkadaşları) 'nasır ve kundura' gibi sıradan unsurları şiire sokma hamlesini edebi bir zihniyet devrimi açısından kıyaslayınız.",
            "cevap": "Divan şiiri seçkin zümreye hitap eden soyut ve katı kurallı bir yapıdayken; Garip akımı şiiri sokağa indirmiş, vezin ve kafiyeyi reddederek sıradan insanın günlük dertlerini şiirin merkezine oturtan radikal bir estetik kırılma yaratmıştır."
        },
        {
            "no": 2,
            "baslik": "Modern Romanda Bireyin Yabancılaşması",
            "soru": "Modern Türk romanında (özellikle Yusuf Atılgan'ın Aylak Adam'ı ve Oğuz Atay'ın Tutunamayanlar'ında) ana karakterlerin toplumdan izole olup iç monologlara çekilmelerinin altındaki sosyo-kültürel nedenleri değerlendiriniz.",
            "cevap": "Hızlı modernleşme ve Doğu-Batı çatışması arasında sıkışan Türk aydını; geleneksel bağları kopmuş fakat Batılı bireyciliği de tam oturtamamış olmanın getirdiği kimlik bunalımı ve varoluşsal yabancılaşmayı yaşar."
        }
    ],
    "Felsefe & Mantık": [
        {
            "no": 1,
            "baslik": "Wason Dört Kart Seçim Mantığı",
            "soru": "Masanın üzerinde 4 kart durmaktadır: [E], [K], [4], [7]. Kural: 'Bir kartın bir yüzünde sesli harf varsa diğer yüzünde çift sayı olmalıdır.' Bu kuralın doğruluğunu test etmek için en az hangi kartları çevirmek zorundasınız? Mantığını kurunuz.",
            "cevap": "[E] ve [7] kartları çevrilmelidir. [E] seslidir, arkasında çift sayı olup olmadığı test edilmelidir. [7] tek sayıdır, arkasında sesli harf çıkarsa kural doğrudan bozulur. [4] ve [K] kartları kuralı mantıksal olarak bozamaz."
        },
        {
            "no": 2,
            "baslik": "Yalancılar Adası ve Tek Soru",
            "soru": "Biri hep doğru, diğeri hep yalan söyleyen iki kardeş bir yol ayrımında durmaktadır. Yollardan biri hedefe, diğeri uçuruma gider. Kardeşlerden birine sorulacak TEK BİR SORU ile doğru yol nasıl kesin olarak bulunur?",
            "cevap": "'Diğer kardeşine doğru yolu sorsaydım bana nereyi gösterirdi?' sorusu sorulur. Her iki kardeş de kesinlikle YANLIŞ yolu gösterir. Gösterilen yolun tersine gidilerek doğru yol bulunur."
        }
    ],
    "Tarih": [
        {
            "no": 1,
            "baslik": "Amasya Genelgesi ve İhtilal Kararı",
            "soru": "Amasya Genelgesi'nde yer alan 'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddesi, Osmanlı mutlakiyet rejimine karşı üstü örtülü bir milli egemenlik ve ihtilal çağrısı mıdır? Tarihsel bağlamda açıklayınız.",
            "cevap": "Evet, doğrudan bir ihtilal bildirgesidir. İstanbul Hükümeti'nin görevini yapamadığı açıkça belirtilmiş; kurtuluşun adresi saray değil 'milletin azim ve kararı' olarak tanımlanarak ileride kurulacak TBMM ve cumhuriyet rejiminin meşruiyet zemini atılmıştır."
        },
        {
            "no": 2,
            "baslik": "Sanayi İnkılabı ve Lonca Sistemi",
            "soru": "Sanayi Devrimi'nin Osmanlı Devleti üzerindeki etkisini sadece askeri zayıflıkla değil, geleneksel lonca teşkilatının çöküşü ve hammadde ihracatçısı açık pazar haline geliş süreci açısından yorumlayınız.",
            "cevap": "Osmanlı el tezgahları Avrupa'nın ucuz fabrika ürünleriyle rekabet edemeyip çökmüş; 1838 Baltalimanı Antlaşması ile ülke gümrüksüz bir açık pazar haline gelerek hammadde satan, mamul madde alan ekonomik bağımlı bir yapıya evrilmiştir."
        }
    ],
    "Coğrafya": [
        {
            "no": 1,
            "baslik": "Dirençli Şehirler ve Zemin Mekaniği",
            "soru": "Bir bölgenin aktif deprem kuşağında olması tek başına bir felaket sebebi midir, yoksa afet riski zemin mekaniği ve yapısal denetim eksikliğinin bir sonucu mudur? Japonya örneği üzerinden tartışınız.",
            "cevap": "Deprem bir doğa olayıdır, afete dönüşmesi ise zemin etüdü yapılmayan alüvyal arazilere imar izni verilmesi ve yapısal mühendislik zaaflarından kaynaklanır. Japonya gibi esnek mimari ve sismik izolatör kullanan ülkelerde aynı büyüklükteki depremler can kaybı yaratmaz."
        }
    ],
    "Matematik & Mantık": [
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
        }
    ]
}


def _ai_yeni_sorular_uret(sinav, ders, kategori):
    prompt = (
        f"{sinav} standartlarında {ders} dersinin '{kategori}' konusunda 10 adet zihin zorlayıcı, analitik ve hikayeli AÇIK UÇLU MANTIK/YORUM SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D GİBİ ŞIKLAR KULLANMA!\n"
        "Formatı kesinlikle şöyle yap:\n"
        "[SORU] [Başlık] Soru metni buraya\n"
        "[CEVAP] Kısa ve net mantıksal çözüm açıklaması\n"
    )
    ham = gemini.gemini_sor(prompt, f"Sen {sinav} sınavı {ders} komisyonu başyazarısın.")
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
            c_metin = "Mantıksal gerekçelendirme ve analiz beklenmektedir."
        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()
        if len(s_metin) > 20:
            sorular.append({"no": no, "baslik": f"{ders} Muhakeme #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 4 else VARSAYILAN_SORU_HAVUZU.get(ders,
                                                                        VARSAYILAN_SORU_HAVUZU["Matematik & Mantık"])


def _a4_yazdirilabilir_html(sorular, sinav, ders, ogrenci):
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
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">{sinav} • {ders.upper()} ({len(sorular)} SORU)</div>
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
    # Üst Kontrol Alanı (Sınav, Ders ve Alan Seçimi)
    c1, c2, c3 = st.columns([1.2, 1.5, 1.2], gap="small")
    with c1:
        sinav = st.selectbox("🎓 Sınav Seç:", ["YKS-TYT", "YKS-AYT", "KPSS", "ALES & DGS"])
    with c2:
        ders_listesi = list(VARSAYILAN_SORU_HAVUZU.keys())
        ders = st.selectbox("📚 Ders / Branş Seç:", ders_listesi)
    with c3:
        kategori = st.selectbox("🎯 Alan / Odak:",
                                ["Genel Muhakeme", "Eleştirel Düşünme", "Sebep-Sonuç Analizi", "Vaka İncelemesi"])

    session_key = f"sb_v2_{sinav}_{ders}"
    if session_key not in st.session_state:
        st.session_state[session_key] = VARSAYILAN_SORU_HAVUZU.get(ders, VARSAYILAN_SORU_HAVUZU["Matematik & Mantık"])

    # Yeni Soru Üret Butonu
    col_u1, col_u2 = st.columns([2, 1])
    with col_u1:
        st.markdown(f"**Aktif Test:** `{sinav}` • `{ders}` ({len(st.session_state[session_key])} Soru)")
    with col_u2:
        if st.button(f"⚡ {ders} İçin 10 Yeni Soru Üret", use_container_width=True, type="primary"):
            with st.spinner(f"Yapay zeka {sinav} {ders} için 10 yeni analitik soru hazırlıyor..."):
                yeni = _ai_yeni_sorular_uret(sinav, ders, kategori)
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.rerun()

    aktif_sorular = st.session_state.get(session_key, VARSAYILAN_SORU_HAVUZU.get(ders, []))
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # İKİ AYRI DÜNYA: EKRANDA ÇÖZ vs YAZICIDAN ÇIKART
    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {sinav} {ders} sorularını oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana kaydedilir!")
        v_num = st.session_state.get(f"v_{session_key}", 0)

        for i, s in enumerate(aktif_sorular):
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:18px 22px; margin-top:16px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', ders)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.6; margin-top:10px;'>
                        {s['soru']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} İçin Çözüm ve Analiz Yorumun:",
                key=f"cevap_v2_{session_key}_{v_num}_{i}",
                height=130,
                placeholder=f"Bu {ders} sorusu hakkındaki çözüm adımlarını, çıkarımını ve mantığını buraya yaz..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Yorumumu Puanla & Kaydet (Soru {s['no']})", key=f"btn_p_v2_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"DERS: {ders}\n"
                                f"SORU: {s['soru']}\n"
                                f"İDEAL ÇÖZÜM: {s['cevap']}\n"
                                f"ÖĞRENCİNİN YORUMU: '{ogrenci_cevap}'\n"
                                "Öğrencinin cevabını 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). "
                                "Doğru yakaladığı noktaları ve geliştirmesi gereken yerleri motive edici bir koç gibi açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman bir {ders} sınav koçusun.")
                            st.info(degerlendirme)

                            # --- BAŞARILARIM, HAFTALIK RAPOR VE SORU TAKİBİNE OTOMATİK KAYIT ---
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})

                            # Günlük çözülen soru sayısını artır
                            veri["gunluk_soru"][bugun_tarih][ders] = veri["gunluk_soru"][bugun_tarih].get(ders, 0) + 1

                            # Sistem günlüğüne işle
                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{sinav} - {ders} soru bankasında Soru {s['no']} çözüldü ve değerlendirildi."
                            })

                            # Puanı metinden yakala (6'dan düşükse Hata Defteri'ne de seçenek aç)
                            puan_eslesme = re.search(r'PUAN:\s*(\d+)', degerlendirme, re.I)
                            alinan_puan = int(puan_eslesme.group(1)) if puan_eslesme else 8

                            kaydet(veri, True)
                            st.success(
                                f"🏆 Tebrikler! Bu soru 'Haftalık Rapor', 'Başarılarım' ve 'Soru Takibi' karnene başarıyla işlendi! (+1 Soru, +15 XP)")

                            if alinan_puan < 6:
                                st.warning(
                                    "💡 Bu soruda bazı eksiklerin var gibi görünüyor. İstersen aşağıdaki butona basıp Hata Defteri'ne ekleyebilirsin:")
                                if st.button(f"📕 Soru {s['no']}'yi Hata Defterime Ekle",
                                             key=f"btn_hata_ekle_{session_key}_{v_num}_{i}"):
                                    veri.setdefault("hatalar", []).append({
                                        "id": int(datetime.datetime.now().timestamp() * 1000),
                                        "ders": ders,
                                        "konu": s.get("baslik", "Açık Uçlu Yorum"),
                                        "sebep": "Yorum ve Muhakeme Eksikliği",
                                        "aciklama": s["soru"],
                                        "tarih": bugun_tarih
                                    })
                                    kaydet(veri, True)
                                    st.info("Hata Defteri'ne eklendi!")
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
            st.markdown(
                f"📄 **{sinav} • {ders} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında her sorunun altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, sinav, ders, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {sinav} {ders} A4 Kitapçığı İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{sinav}_{ders}_Kitapcik.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        # Temiz ve izole A4 önizleme penceresi
        components.html(pdf_html, height=1200, scrolling=True)