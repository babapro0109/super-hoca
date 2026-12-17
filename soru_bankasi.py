# -*- coding: utf-8 -*-
import os, json, re, datetime, time, random
import streamlit as st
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

# --- BRANŞLARA GÖRE BAŞLANGIÇ SORULARI ---
BRANS_ORNEKLERI = {
    "Türkçe & Paragraf": [
        {"no": 1, "baslik": "Dijital Bellek ve İnsanın Unutma Hakkı",
         "soru": "Metin:\n“Geleneksel çağlarda unutmak zihnin bir kusuru değil, insanı geçmişin yükünden kurtaran biyolojik bir arınma kalkanıydı. İnsan unutabildiği için affeder, yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucularıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız, gençlik yanılgılarımız dijital bir dövme gibi üzerimize kazınıyor. Dijital bellek depolar ama hissetmez; insan ise unutabildiği nispette kendini yeniden inşa eder. Bugün mahkemelerin tartıştığı 'unutulma hakkı', insanın kendi hikayesini geçmişin dijital prangalarından kurtarma feryadıdır.”\n\nSoru:\nYazarın 'unutma' eylemine yüklediği psikolojik işlevi, dijital belleğin dayattığı kalıcılıkla karşılaştırarak 'geçmişin dijital prangaları' ifadesini kendi cümlelerinizle analiz ediniz.",
         "cevap": "Unutmak insan ruhunun kendini yenilemesi için zorunludur. Dijital bellek insanı geçmiş hatalarıyla ebediyen yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır."},
        {"no": 2, "baslik": "Hız Kültürü ve Sabırsızlığın Estetiği",
         "soru": "Metin:\n“Günümüz insanı, süresi birkaç dakikayı geçen bir videoya bile tahammül edemeyen bir dikkat erozyonunun kurbanıdır. Her şeyin anında tüketildiği bir dünyada 'beklemek' zaman israfı sayılmaktadır. Halbuki derin düşünce ve hakiki bir sanat eseriyle temas kurmak; sabırla oyalanmayı, durmayı ve zihinsel bir kuluçka dönemini şart koşar. Sayfalarını çevirirken durup düşündürmeyen bir metin ancak anlık bir eğlenceliktir. Hızın kutsandığı yerde bilgelik körelir, geriye yalnızca enformasyon kırıntıları kalır.”\n\nSoru:\nBu parçada eleştirilen modern 'hız kültürü'nün bireyin düşünme derinliği ve sanat algısı üzerindeki tahribatını değerlendiriniz.",
         "cevap": "Hız yüzeyselliği besler ve derinleşmeyi engeller. Sanat ve felsefe sabır ister; her şeyi hızlıca tüketmeye alışan zihin, emek isteyen hakiki bilgelik ve estetik deneyimden yoksun kalır."}
    ],
    "Edebiyat": [
        {"no": 1, "baslik": "Divan ve Garip Şiirinde Estetik Kırılma",
         "soru": "Metin:\n“Divan edebiyatında şair, saray çevresinin yüksek zevkine hitap eden, soyut mazmunlar dünyasında aşkı kutsayan bir profil çizerdi. 1941'de Orhan Veli ve arkadaşları Garip hareketiyle; 'Hiçbir şeyden çekmedi dünyada / Nasırdan çektiği kadar' diyerek Süleyman Efendi'nin nasırını şiirin başköşesine oturttu. Şiir, sarayın mermer avlularından sokağa ve mahalle kahvesine indi.”\n\nSoru:\nDivan şiirinin 'seçkinci soyut estetiği' ile Garip akımının 'sıradan insanı merkeze alan dili' arasındaki zihniyet devrimini karşılaştırınız.",
         "cevap": "Divan şiiri biçimsel kurallarla seçkinlere hitap ederken; Garip akımı vezin ve kafiyeyi yıkarak şiiri demokratikleştirmiş, sıradan vatandaşın gerçek dertlerini şiirin öznesi yapmıştır."},
        {"no": 2, "baslik": "Tutunamayanlar ve Türk Aydınının Yabancılaşması",
         "soru": "Metin:\n“Oğuz Atay'ın 'Tutunamayanlar' romanındaki Selim Işık, Cumhuriyet dönemi Türk aydınının trajik yarılmışlığının en derin aynasıdır. Bir tarafta çocukluktan itibaren zihnine kazınan Batılı rasyonel ilkeler, diğer tarafta Doğu toplumunun feodal ve bürokratik gerçekliği vardır. Selim ne tam anlamıyla Doğu'ya sığınabilir ne de Batı'nın soğuk pragmatizminde huzur bulabilir.”\n\nSoru:\nSelim Işık karakterinin 'tutunamama' durumunu Doğu-Batı çatışması ve aydının yabancılaşması bağlamında tahlil ediniz.",
         "cevap": "Karakter, geleneksel bağları kopmuş ancak Batı modernizmini de tam oturtamamış aydının kimliksizliğini simgeler. Riyakar düzene uymayı reddettiği için varoluşsal bir sürgüne ve intihara sürüklenir."}
    ],
    "Tarih": [
        {"no": 1, "baslik": "Amasya Genelgesi İhtilali",
         "soru": "Metin:\n“22 Haziran 1919'da ilan edilen Amasya Genelgesi'nin 'Vatanın bütünlüğü, milletin bağımsızlığı tehlikededir. İstanbul Hükümeti üzerine düşen görevi yerine getirememektedir. Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddeleri, hukuksal olarak Osmanlı monarşisine karşı verilmiş örtülü bir ültimatomdur. Kurtuluşun kaynağı olarak saray değil millet iradesi işaret edilmiştir.”\n\nSoru:\nAmasya Genelgesi'nin kurtuluş savaşının amacı, gerekçesi ve yöntemini belirleyen bir 'ihtilal bildirgesi' niteliği taşımasını siyasal meşruiyet açısından tahlil ediniz.",
         "cevap": "İstanbul Hükümeti'nin acziyeti 'gerekçe', vatanın bağımsızlığı 'amaç', milletin azim ve kararı ise 'yöntem' olarak belirlenmiştir. Egemenliğin kaynağını saraydan halka transfer ederek kurulacak cumhuriyetin meşruiyetini yaratmıştır."}
    ],
    "Matematik & Mantık": [
        {"no": 1, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
         "soru": "Metin:\n“Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin dedektife verdiği ifadeler şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\n\nDedektif bu 4 kişiden SADECE BİRİNİN DOĞRU söylediğini tespit etmiştir.”\n\nSoru:\nEvrakları çalan kişi kimdir? İfadelerin doğruluk ve yanlışlık kombinasyonlarını adım adım test ederek gerekçeli ispatını yazınız.",
         "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer tüm ifadeler yalan çıkar ve tek doğru kuralı sağlanır."}
    ]
}


def _ai_coklu_uzun_soru_uret(sinav, ders, konu, hedef_adet=10):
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
        durum.info(f"⏳ Süper Hoca hazırlıyor: {len(tum_sorular)} / {hedef_adet} soru hazırlandı...")

        prompt = (
            f"ÖSYM {sinav} sınavı için {ders} dersinin '{konu}' konusunda tam {istenen} adet AÇIK UÇLU UZUN PARAGRAFLI / SENARYOLU YORUM SORUSU yaz.\n"
            "KESİNLİKLE ŞIK (A, B, C, D) KULLANMA!\n"
            f"Soruları numaralandırırken {baslangic_no}'den başla.\n"
            "Format tam olarak şöyle olsun:\n\n"
            f"SORU {baslangic_no}:\n"
            "Metin: [80-130 kelimelik zengin senaryo veya okuma parçası]\n"
            "Soru: [Öğrencinin analiz etmesi gereken açık uçlu soru]\n"
            "ÇÖZÜM:\n"
            "[Model analitik çözüm ve ana fikir]\n"
        )
        ham_cevap = gemini.gemini_sor(prompt, f"Sen {sinav} {ders} başyazarısın.", max_tokens=4000)
        yeni_sorular = _sorulari_metinden_ayikla(ham_cevap, baslangic_no=baslangic_no)
        if yeni_sorular:
            tum_sorular.extend(yeni_sorular)
        ilerleme.progress(min(len(tum_sorular) / hedef_adet, 1.0))
        time.sleep(0.2)

    durum.empty()
    ilerleme.empty()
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
    """Yazıcıda israf yapmayan, 2-3 sayfada tertemiz çıkan A4 şablonu."""
    soru_kartlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Soru {s['no']}")
        soru_kartlari += (
            "<div style='margin-bottom:14px; padding-bottom:10px; border-bottom:1px dashed #cbd5e1; page-break-inside:avoid;'>"
            "<div style='font-size:12px; font-weight:800; margin-bottom:4px;'>"
            f"<span style='background:#0f172a; color:#fff; padding:1px 6px; border-radius:3px;'>SORU {s['no']}</span> "
            f"<span style='color:#2563eb;'>[{b_ad}]</span>"
            "</div>"
            f"<div style='font-size:11.5px; font-weight:600; line-height:1.45; color:#0f172a;'>{f_soru}</div>"
            "<div style='margin-top:6px; color:#94a3b8; font-size:10px;'>Öğrenci Analizi: ____________________________________________________________________________________</div>"
            "</div>"
        )

    cevaplar_html = ""
    for s in sorular:
        f_cvp = s['cevap'].replace('\n', ' ')
        cevaplar_html += f"<div style='font-size:10.5px; margin-bottom:4px;'><b>Soru {s['no']}:</b> {f_cvp}</div>"

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>{sinav} {ders} - Deneme Kitapçığı</title>
<style>
@page {{ size: A4 portrait; margin: 10mm 12mm; }}
body {{ font-family: -apple-system, 'Segoe UI', Arial, sans-serif; color: #0f172a; background: #fff; margin:0; padding:0; }}
.no-print {{ text-align: right; padding: 8px 14px; background: #f1f5f9; margin-bottom: 12px; }}
.p-btn {{ background: #2563eb; color: #fff; border: none; padding: 8px 18px; font-weight: 800; border-radius: 4px; cursor: pointer; font-size: 13px; }}
@media print {{ .no-print {{ display: none !important; }} }}
</style>
</head>
<body>
<div class="no-print"><button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Olarak Kaydet</button></div>
<div style="border-bottom: 2px solid #0f172a; padding-bottom: 6px; margin-bottom: 14px; display:flex; justify-content:space-between; align-items:flex-end;">
    <div>
        <span style="font-size: 14pt; font-weight: 900;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</span>
        <div style="font-size: 10pt; color: #2563eb; font-weight: 800; margin-top: 2px;">{sinav} • {ders.upper()} — {konu.upper()} ({len(sorular)} SORU)</div>
    </div>
    <div style="font-size: 9pt; color: #475569; font-weight: 700;">Öğrenci: {ogrenci} | Kitapçık: A</div>
</div>
<div>{soru_kartlari}</div>
<div style="margin-top: 20px; padding-top: 10px; border-top: 2px solid #0f172a; page-break-before: always;">
    <div style="font-size: 12px; font-weight: 900; margin-bottom: 8px; color: #0f172a;">📌 MODEL CEVAP ANAHTARI:</div>
    {cevaplar_html}
</div>
</body>
</html>"""


def sayfa(veri, kaydet, kart, G):
    # CSS: SAYFA ORTASINDAKİ FİZİKSEL BEYAZ A4 KAĞIDI
    A4_KAGIT_CSS = """
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
.fiziksel-a4-kagit {
    background-color: #FFFFFF !important;
    width: 100% !important;
    max-width: 860px !important;
    margin: 15px auto 30px auto !important;
    padding: 38px 46px !important;
    border-radius: 6px !important;
    box-shadow: 0 15px 50px rgba(0, 0, 0, 0.75), 0 2px 10px rgba(0,0,0,0.3) !important;
    border: 1px solid #CBD5E1 !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Georgia, serif !important;
}
.fiziksel-a4-kagit * { color: #0F172A !important; }
.a4-soru-blogu {
    margin-bottom: 22px;
    padding-bottom: 16px;
    border-bottom: 1px dashed #CBD5E1;
}
.a4-soru-no-rozet {
    display: inline-block;
    background: #0F172A;
    color: #FFFFFF !important;
    font-size: 12px;
    font-weight: 900;
    padding: 2px 8px;
    border-radius: 3px;
    margin-right: 8px;
}
.a4-baslik-yazi {
    font-size: 13.5px;
    font-weight: 800;
    color: #2563EB !important;
    text-transform: uppercase;
}
.a4-metin-govde {
    font-size: 15px;
    font-weight: 600;
    color: #0F172A !important;
    line-height: 1.6;
    margin-top: 10px;
}
</style>
"""
    st.markdown(A4_KAGIT_CSS, unsafe_allow_html=True)

    # 1. KONTROL ALANI: SINAV, DERS, KONU VE ADET SEÇİMİ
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
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [10, 15, 20, 25, 30], index=1)

    session_key = f"a4_final_{secilen_sinav}_{secilen_ders}_{secilen_konu}_{hedef_adet}"

    # Butonlar
    col_u1, col_u2 = st.columns([2, 1.3])
    with col_u1:
        st.markdown(f"**Aktif Seçim:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}`")
    with col_u2:
        if st.button(f"⚡ Tam {hedef_adet} Soru Üret", use_container_width=True, type="primary"):
            yeni = _ai_coklu_uzun_soru_uret(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)
            if yeni:
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.rerun()

    # Eğer yoksa varsayılan branş sorularından doldur
    if session_key not in st.session_state:
        st.session_state[session_key] = BRANS_ORNEKLERI.get(secilen_ders, BRANS_ORNEKLERI["Türkçe & Paragraf"])

    aktif_sorular = st.session_state.get(session_key, [])
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # İNDİRME BUTONU (ÜSTTE KOLAY ERİŞİM)
    col_dl1, col_dl2 = st.columns([2.5, 1.5])
    with col_dl1:
        st.caption(
            f"📌 {secilen_ders} - {secilen_konu} ({len(aktif_sorular)} Soru). Cevaplarını kağıdın içindeki kutulara yaz ve puanlat; başarılarına anında işlensin!")
    with col_dl2:
        pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_sinav, secilen_ders, secilen_konu, ogrenci_adi)
        st.download_button(
            label=f"🖨️ A4 Kitapçığı Yazdır / İndir",
            data=pdf_html,
            file_name=f"A4_{secilen_sinav}_{secilen_ders}_{len(aktif_sorular)}Soru.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )

    # 2. İŞTE O BEMBEYAZ FİZİKSEL A4 KAĞIDI! (TAM EKRANIN ORTASINDA)
    soru_kartlari_str = ""
    for s in aktif_sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', secilen_konu)
        soru_kartlari_str += (
            "<div class='a4-soru-blogu'>"
            f"<div><span class='a4-soru-no-rozet'>SORU {s['no']}</span>"
            f"<span class='a4-baslik-yazi'>{b_ad}</span></div>"
            f"<div class='a4-metin-govde'>{f_soru}</div>"
            "</div>"
        )

    # A4 Kağıdının Resmi Üst Kısmı
    a4_tam_sayfa = (
        "<div class='fiziksel-a4-kagit'>"
        "<div style='border-bottom: 2px solid #0F172A; padding-bottom: 10px; margin-bottom: 20px; display:flex; justify-content:space-between; align-items:flex-end;'>"
        "<div>"
        "<div style='font-size:16px; font-weight:900;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU METİN ANALİZ KİTAPÇIĞI</div>"
        f"<div style='font-size:12px; color:#2563EB; font-weight:800; margin-top:3px;'>{secilen_sinav} • {secilen_ders.upper()} — {secilen_konu.upper()}</div>"
        "</div>"
        "<div style='text-align:right; font-size:11px; color:#64748B; font-weight:700;'>"
        f"Öğrenci: {ogrenci_adi} | Kitapçık: A"
        "</div>"
        "</div>"
        f"<div>{soru_kartlari_str}</div>"
        "<div style='border-top:1.5px solid #CBD5E1; padding-top:8px; margin-top:15px; display:flex; justify-content:space-between; font-size:11px; color:#64748B;'>"
        "<span>Süper Hoca AI Sınav ve Muhakeme Enstitüsü</span>"
        f"<span>Toplam {len(aktif_sorular)} Soru</span>"
        "</div>"
        "</div>"
    )
    st.markdown(a4_tam_sayfa, unsafe_allow_html=True)

    # 3. SORULARI EKRANDA CEVAPLAMA VE PUANLAMA ALANI (A4'ÜN HEMEN ALTINDA DÜZENLİ SIRALI)
    st.markdown("### ✍️ Soru Cevaplama ve Puanlama Defteri")
    v_num = st.session_state.get(f"v_{session_key}", 0)

    for i, s in enumerate(aktif_sorular):
        with st.expander(f"📝 Soru {s['no']} İçin Cevabını Yaz & Puanlat", expanded=(i < 2)):
            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Analizin:",
                key=f"cevap_kagit_{session_key}_{v_num}_{i}",
                height=130,
                placeholder=f"Soru {s['no']} hakkındaki çözümünü ve çıkarımını buraya yaz..."
            )
            c_btn, c_bos = st.columns([1.8, 3])
            with c_btn:
                if st.button(f"🧠 Puanla & Başarılarıma Ekle (#{s['no']})", key=f"btn_puan_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca inceliyor ve başarılarına kaydediyor..."):
                            prompt = (
                                f"SINAV: {secilen_sinav} | DERS: {secilen_ders}\n"
                                f"SORU: {s['soru']}\n\n"
                                f"İDEAL ÇÖZÜM: {s['cevap']}\n\n"
                                f"ÖĞRENCİ: '{ogrenci_cevap}'\n\n"
                                "Öğrencinin cevabını 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). Eksiklerini ve doğrularını motive edici açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman {secilen_ders} sınav koçusun.")
                            st.info(degerlendirme)

                            # Başarılarım ve Haftalık Rapor Kaydı
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})
                            veri["gunluk_soru"][secilen_ders] = veri["gunluk_soru"][bugun_tarih].get(secilen_ders,
                                                                                                     0) + 1
                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{secilen_sinav} - {secilen_ders} Soru {s['no']} çözüldü."
                            })
                            kaydet(veri, True)
                            st.success("🏆 Bu soru 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru)")
                    else:
                        st.warning("Lütfen önce kutuya cevabını yaz.")

            st.markdown(f"**💡 Model Analiz:** {s['cevap']}")