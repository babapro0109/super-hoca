# -*- coding: utf-8 -*-
import os, json, re, datetime
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- BRANŞLARA ÖZEL HAZIR ÖRNEK AÇIK UÇLU MUHAKEME SORULARI ---
BRANS_SORULARI = {
    "Türkçe & Paragraf": [
        {
            "no": 1,
            "baslik": "Kelimelerin Sessiz Mimarisi",
            "soru": "Bir yazar şöyle der: 'Yapay zekanın ürettiği metinler kusursuz bir dilbilgisine sahip olabilir ancak bir insanın kırık dökük cümlelerindeki yaşanmışlık sızısını asla taklit edemez.' Yazarın bu görüşünü edebi yaratıcılıkta 'kusursuz teknik' ile 'insani kusur' ilişkisi açısından yorumlayınız.",
            "cevap": "Edebiyat yalnızca kurallara uygun cümle dizimi değil; duyguların, zaafların ve öznel deneyimlerin aktarımıdır. Yapay zeka var olan kalıpları harmanlarken insan kendi kırılganlıklarından özgün bir üslup doğurur. Edebiyatta kusur samimiyetin işaretidir."
        },
        {
            "no": 2,
            "baslik": "Sokağın Sesi ve Kalıcılık",
            "soru": "Kalıcı yazarların sadece kendi fildişi kulelerindeki iç dünyalarını değil, sokağın karmaşasını ve halkın dilini de eserlerine taşımasının kalıcılık üzerindeki etkisini gerekçelendirerek tartışınız.",
            "cevap": "Toplumsal gerçeklikle bağ kurmayan eserler dönemsel bir heves olarak kalır. İnsanlığın ortak acılarına, diline ve sokağın nabzına dokunan metinler zamana direnerek evrensel bir nitelik kazanır."
        }
    ],
    "Edebiyat": [
        {
            "no": 1,
            "baslik": "Divan ve Garip Şiiri Karşıtlığı",
            "soru": "Divan şiirindeki 'ağır mazmunlar ve saray estetiği' ile Garip akımının (Orhan Veli ve arkadaşları) 'nasır ve kundura' gibi sıradan unsurları şiire sokma hamlesini edebi bir zihniyet devrimi açısından kıyaslayınız.",
            "cevap": "Divan şiiri seçkin zümreye hitap eden soyut ve kuralcı bir yapıdayken; Garip akımı şiiri sokağa indirmiş, vezin ve kafiyeyi reddederek sıradan insanın günlük dertlerini şiirin merkezine oturtan radikal bir estetik kırılma yaratmıştır."
        },
        {
            "no": 2,
            "baslik": "Romanda Bireyin Yabancılaşması",
            "soru": "Modern Türk romanında (özellikle Yusuf Atılgan ve Oğuz Atay'da) ana karakterlerin toplumdan izole olup kendi iç monologlarına çekilmelerinin altındaki sosyo-kültürel nedenleri değerlendiriniz.",
            "cevap": "Hızlı modernleşme ve Doğu-Batı çatışması arasında sıkışan Türk aydını; geleneksel bağları kopmuş fakat Batılı rasyonalizmi de tam içselleştirememiş olmanın getirdiği kimlik bunalımı ve varoluşsal yabancılaşmayı yaşar."
        }
    ],
    "Tarih": [
        {
            "no": 1,
            "baslik": "Amasya Genelgesi ve İhtilal Mantığı",
            "soru": "Amasya Genelgesi'nde yer alan 'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddesi, Osmanlı mutlakiyet rejimine karşı üstü örtülü bir milli egemenlik ve ihtilal çağrısı mıdır? Tarihsel bağlamda açıklayınız.",
            "cevap": "Evet, doğrudan bir ihtilal bildirgesidir. İstanbul Hükümeti'nin görevini yapamadığı açıkça belirtilmiş; kurtuluşun adresi saray değil 'milletin azim ve kararı' olarak tanımlanarak ileride kurulacak TBMM ve cumhuriyet rejiminin meşruiyet zemini atılmıştır."
        },
        {
            "no": 2,
            "baslik": "Sanayi İnkılabı ve Coğrafi Dönüşüm",
            "soru": "Sanayi Devrimi'nin Osmanlı Devleti üzerindeki etkisini sadece askeri zayıflıkla değil, geleneksel lonca teşkilatının çöküşü ve hammadde ihracatçısı açık pazar haline geliş süreci açısından yorumlayınız.",
            "cevap": "Osmanlı el tezgahları Avrupa'nın ucuz fabrika ürünleriyle rekabet edemeyip çökmüş; 1838 Baltalimanı Antlaşması ile ülke gümrüksüz bir açık pazar haline gelerek hammadde satan, mamul madde alan ekonomik bağımlı bir yapıya evrilmiştir."
        }
    ],
    "Coğrafya": [
        {
            "no": 1,
            "baslik": "Dirençli Şehirler ve Fay Hatları",
            "soru": "Bir bölgenin aktif deprem kuşağında olması tek başına bir felaket sebebi midir, yoksa afet riski zemin mekaniği ve yapısal denetim eksikliğinin bir sonucu mudur? Japonya örneği üzerinden tartışınız.",
            "cevap": "Deprem bir doğa olayıdır, afete dönüşmesi ise zemin etüdü yapılmayan alüvyal arazilere imar izni verilmesi ve yapısal mühendislik zaaflarından kaynaklanır. Japonya gibi esnek mimari ve sismik izolatör kullanan ülkelerde aynı büyüklükteki depremler can kaybı yaratmaz."
        }
    ],
    "Felsefe & Mantık": [
        {
            "no": 1,
            "baslik": "Kritik Wason Dört Kart Kuralı",
            "soru": "Masanın üzerinde [E], [K], [4], [7] kartları durmaktadır. 'Bir yüzde sesli harf varsa diğer yüzde çift sayı olmalıdır' kuralını doğrulamak için en az hangi iki kartı çevirmek zorundasınız? Mantığını kurunuz.",
            "cevap": "[E] ve [7] kartları çevrilmelidir. [E] seslidir, arkasında çift sayı olduğunu teyit etmek gerekir. [7] tek sayıdır; eğer arkasında sesli harf çıkarsa kural kesinlikle çöker. [4] ve [K] kartları mantıksal olarak kuralı bozamaz."
        }
    ],
    "Matematik & Mantık": [
        {
            "no": 1,
            "baslik": "Gizli Zam ve Birim Maliyet Analizi",
            "soru": "Bir üretici etiket fiyatını değiştirmeden paket gramajını %20 azalttığında tüketicinin birim başına ödediği tutardaki reel artış yüzdesini matematiksel bağıntıyla ispatlayınız.",
            "cevap": "Eski fiyat 100 TL / 100 gr = 1 TL/gr. Yeni fiyat 100 TL / 80 gr = 1.25 TL/gr. Birim fiyat 1'den 1.25'e çıktığı için reel artış tam %25'tir."
        }
    ],
    "Fizik & Doğa": [
        {
            "no": 1,
            "baslik": "Görecelilik ve İkizler Paradoksu",
            "soru": "Işık hızına yakın bir hızla uzay yolculuğu yapıp Dünya'ya dönen bir astronotun, Dünya'da kalan ikizinden neden biyolojik olarak daha genç kaldığını Einstein'ın zaman genişlemesi ilkesiyle açıklayınız.",
            "cevap": "Özel görelilik teorisine göre hız arttıkça hareketli referans sisteminde zaman durgun gözlemciye göre daha yavaş akar. Astronot uzay gemisinde ivmelenme ve yüksek hız deneyimlediği için onun uzay-zaman çizgisi Dünya'dakinden daha kısa bir süre kaydeder."
        }
    ]
}


def _ai_yeni_sorular_uret(brans, konu):
    prompt = (
        f"ÖSYM YKS ve ALES standartlarında {brans} alanının '{konu}' konusunda tam 10 adet derinlemesine analitik, açık uçlu ve çok kaliteli YORUM VE MUHAKEME SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D GİBİ ÇOKTAN SEÇMELİ ŞIKLAR KULLANMA!\n"
        "Her soruyu şu formatta yaz:\n"
        "[SORU] [Başlık] Soru metni\n"
        "[CEVAP] Model analitik çözüm ve gerekçelendirme\n"
    )
    ham = gemini.gemini_sor(prompt, f"Sen {brans} alanında ÖSYM soru komisyonu başyazarısın.")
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
            c_metin = "Analitik gerekçelendirme beklenmektedir."
        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()
        if len(s_metin) > 20:
            sorular.append({"no": no, "baslik": f"{brans} Analizi #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 4 else BRANS_SORULARI.get(brans, BRANS_SORULARI["Türkçe & Paragraf"])


def _a4_yazdirilabilir_html(sorular, brans, ogrenci):
    soru_satirlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Senaryo {s['no']}")
        soru_satirlari += f"""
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
<title>Süper Hoca - {brans} Açık Uçlu Sınav Föyü</title>
<style>
@page {{ size: A4; margin: 12mm 15mm; }}
body {{ font-family: -apple-system, 'Segoe UI', Arial, sans-serif; color: #0f172a; background: #fff; margin:0; padding:0; }}
.no-print {{ text-align: right; padding: 10px; background: #f8fafc; margin-bottom: 15px; }}
.p-btn {{ background: #2563eb; color: #fff; border: none; padding: 9px 20px; font-weight: 800; border-radius: 4px; cursor: pointer; font-size: 13px; }}
.kitapcik-header {{ border-bottom: 2px solid #0f172a; padding-bottom: 8px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: flex-end; }}
.print-soru {{ page-break-inside: avoid; margin-bottom: 20px; padding-bottom: 14px; border-bottom: 1px dashed #cbd5e1; }}
.soru-header {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }}
.no-kutu {{ background: #0f172a; color: #fff; font-size: 11px; font-weight: 900; padding: 2px 7px; border-radius: 3px; }}
.baslik-kutu {{ font-size: 12.5px; font-weight: 800; color: #2563eb; }}
.soru-metin {{ font-size: 12px; font-weight: 600; line-height: 1.5; color: #0f172a; margin-bottom: 12px; }}
.cevap-cizgi-alani {{ margin-top: 10px; }}
.cizgi-etiket {{ font-size: 9.5px; font-weight: 800; color: #64748b; margin-bottom: 4px; }}
.satir-cizgisi {{ border-bottom: 1px solid #cbd5e1; height: 22px; }}
.cevap-sayfasi {{ page-break-before: always; margin-top: 25px; padding-top: 15px; border-top: 2px solid #0f172a; }}
@media print {{ .no-print {{ display: none !important; }} }}
</style>
</head>
<body>
<div class="no-print">
    <button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Olarak Kaydet</button>
</div>

<div class="kitapcik-header">
    <div>
        <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB AÇIK UÇLU YORUM KİTAPÇIĞI</div>
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">BRANŞ: {brans.upper()} ({len(sorular)} SORU)</div>
    </div>
    <div style="text-align:right; font-size: 11px; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div>
    {soru_kartlari}
</div>

<div class="cevap-sayfasi">
    <div style="font-size: 13px; font-weight: 900; margin-bottom: 10px; color: #0f172a;">📌 MODEL CEVAPLAR VE DEĞERLENDİRME KRİTERLERİ:</div>
    {cevaplar_html}
</div>
</body>
</html>"""


def sayfa(veri, kaydet, kart, G):
    # Üst Branş ve Konu Seçimi
    col1, col2 = st.columns([1.5, 1], gap="medium")
    with col1:
        brans_listesi = list(BRANS_SORULARI.keys())
        secilen_brans = st.selectbox("📚 Ders / Branş Seç:", brans_listesi)
    with col2:
        session_key = f"sb_brans_{secilen_brans}"
        if session_key not in st.session_state:
            st.session_state[session_key] = BRANS_SORULARI.get(secilen_brans, BRANS_SORULARI["Türkçe & Paragraf"])

        if st.button(f"⚡ {secilen_brans} İçin 10 Yeni Soru Üret", use_container_width=True, type="primary"):
            with st.spinner(f"Süper Hoca {secilen_brans} için 10 yeni açık uçlu soru hazırlıyor..."):
                yeni = _ai_yeni_sorular_uret(secilen_brans, "Yeni Nesil ÖSYM Analizi")
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.rerun()

    aktif_sorular = st.session_state.get(session_key, BRANS_SORULARI.get(secilen_brans, []))
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # İKİ AYRI DÜNYA: EKRANDA ÇÖZ vs YAZICIDAN ÇIKART
    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {secilen_brans} sorularını oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana kaydedilir!")
        v_num = st.session_state.get(f"v_{session_key}", 0)

        for i, s in enumerate(aktif_sorular):
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:18px 22px; margin-top:16px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_brans)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.6; margin-top:10px;'>
                        {s['soru']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} İçin Çözüm ve Analiz Yorumun:",
                key=f"cevap_input_{session_key}_{v_num}_{i}",
                height=130,
                placeholder="Bu soru hakkındaki çözüm adımlarını, çıkarımını ve gerekçeni buraya yaz..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Yorumumu Puanla & Kaydet (Soru {s['no']})", key=f"btn_p_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"SORU: {s['soru']}\n"
                                f"İDEAL ÇÖZÜM: {s['cevap']}\n"
                                f"ÖĞRENCİNİN YORUMU: '{ogrenci_cevap}'\n"
                                "Öğrencinin cevabını 10 üzerinden puanla (örn: 8/10). Doğru yakaladığı noktaları ve geliştirmesi gereken yerleri motive edici açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman bir {secilen_brans} sınav koçusun.")
                            st.info(degerlendirme)

                            # --- İŞTE BAŞARILARIM VE RAPORLARA KAYIT MOTORU ---
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})

                            # Günlük çözülen soru sayısını artır
                            veri["gunluk_soru"][bugun_tarih][secilen_brans] = veri["gunluk_soru"][bugun_tarih].get(
                                secilen_brans, 0) + 1

                            # Sistem günlüğüne yaz
                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{secilen_brans} soru bankasında Soru {s['no']} çözüldü ve değerlendirildi."
                            })

                            # Kaydet
                            kaydet(veri, True)
                            st.success(
                                f"🏆 Harika! Bu soru 'Günlük Durum', 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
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
                f"📄 **{secilen_brans} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında her sorunun altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_brans, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {secilen_brans} A4 Kitapçığı İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_brans}_Kitapcik.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1200, scrolling=True)