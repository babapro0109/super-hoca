# -*- coding: utf-8 -*-
import os, json, re, datetime, time, random
import streamlit as st
import gemini

# --- TÜM SINAVLAR VE MÜFREDAT KONULARI ---
TUM_SINAVLAR = {
    "YKS-TYT": {
        "Türkçe & Paragraf": ["Paragrafta Anlam & Ana Fikir", "Cümlede Anlam & Çıkarım", "Anlatım Teknikleri", "Metin Yorumlama"],
        "Matematik & Mantık": ["Sayı & Kesir Problemleri", "Yüzde & Kâr-Zarar", "Grafik & Tablo Yorumlama", "Sayısal Mantık"],
        "Tarih": ["İlk Türk Devletleri", "Osmanlı Devleti Teşkilatı", "Kurtuluş Savaşı & İnkılaplar"],
        "Coğrafya": ["İklim Bilgisi & Değişim", "Türkiye'nin Doğal Yapısı", "Afetler & Nüfus Dinamikleri"],
        "Felsefe": ["Bilgi Felsefesi", "Ahlak Felsefesi (Etik)", "Varlık ve Siyaset Felsefesi"]
    },
    "YKS-AYT": {
        "Edebiyat": ["Divan Şiiri & Mazmunlar", "Tanzimat Romanı & Batılılaşma", "Cumhuriyet Dönemi Roman ve Hikayesi"],
        "Matematik (AYT)": ["Fonksiyonlar ve Parabol", "Türev ve Yorumu", "İntegral ve Modelleme"],
        "Tarih (AYT)": ["Osmanlı Islahatları ve Dağılma", "20. Yüzyıl Savaşları", "Cumhuriyet Dış Politikası"],
        "Coğrafya (AYT)": ["Küresel Ticaret ve Üretim", "Ekosistemler ve Çevre", "Türkiye Ekonomisi"]
    },
    "KPSS": {
        "Genel Yetenek (Türkçe-Matematik)": ["Paragrafta Anlam & Sözel Mantık", "Problemler & Sayısal Akıl Yürütme"],
        "Tarih (KPSS)": ["Selçuklu ve Osmanlı Medeniyeti", "Milli Mücadele Dönemi", "Atatürk İlkeleri"],
        "Vatandaşlık & Anayasa": ["Temel Hukuk İlkeleri", "1982 Anayasası & Yasama-Yürütme-Yargı"]
    },
    "ALES & DGS": {
        "Sözel Mantık & Paragraf": ["Sözel Akıl Yürütme", "Eleştirel Düşünme & Metin Analizi"],
        "Sayısal Mantık": ["Sayısal Mantık & Örüntüler", "Oyun Teorisi & Optimizasyon"]
    }
}

# --- HER BRANŞ İÇİN 10 ADET DERİN OKUDUĞUNU ANLAMA VE ANALİZ SORUSU ---
VARSAYILAN_SORULAR = [
    {
        "no": 1, "baslik": "Dijital Bellek ve Unutma Hakkı",
        "soru": "Metin:\n“Geleneksel çağlarda unutmak zihnin kusuru değil, insanı geçmişin ağırlığından kurtaran biyolojik bir arınma kalkanıydı. İnsan unutabildiği için affeder, yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucularıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız, gençlik yanılgılarımız dijital bir dövme gibi üzerimize kazınıyor. Dijital bellek depolar ama hissetmez; insan ise unutabildiği nispette kendini yeniden inşa eder. Bugün mahkemelerin tartıştığı 'unutulma hakkı', insanın kendi hikayesini geçmişin dijital prangalarından kurtarma feryadıdır.”\n\nSoru:\nYazarın 'unutma' eylemine yüklediği psikolojik işlevi, dijital belleğin dayattığı kalıcılıkla karşılaştırarak 'geçmişin dijital prangaları' ifadesini analiz ediniz.",
        "cevap": "Unutmak insan ruhunun kendini yenilemesi için zorunludur. Dijital bellek insanı geçmiş hatalarıyla ebediyen yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır."
    },
    {
        "no": 2, "baslik": "Hız Kültürü ve Sabırsızlığın Estetiği",
        "soru": "Metin:\n“Günümüz insanı, süresi birkaç dakikayı geçen bir videoya bile tahammül edemeyen bir dikkat erozyonunun kurbanıdır. Her şeyin anında tüketildiği bir dünyada 'beklemek' zaman israfı sayılmaktadır. Halbuki derin düşünce ve hakiki bir sanat eseriyle temas kurmak; sabırla oyalanmayı, durmayı ve zihinsel bir kuluçka dönemini şart koşar. Sayfalarını çevirirken durup düşündürmeyen bir metin ancak anlık bir eğlenceliktir. Hızın kutsandığı yerde bilgelik körelir, geriye yalnızca enformasyon kırıntıları kalır.”\n\nSoru:\nBu parçada eleştirilen modern 'hız kültürü'nün bireyin düşünme derinliği ve sanat algısı üzerindeki tahribatını değerlendiriniz.",
        "cevap": "Hız yüzeyselliği besler ve derinleşmeyi engeller. Sanat ve felsefe sabır ister; her şeyi hızlıca tüketmeye alışan zihin, emek isteyen hakiki bilgelik ve estetik deneyimden yoksun kalır."
    },
    {
        "no": 3, "baslik": "Mekan, Beton ve Yabancılaşma",
        "soru": "Metin:\n“Geleneksel mahallede evler birbirinin güneşini kesmeyecek şekilde konumlanır, sokaklar komşuların selamlaşacağı insani ölçekte kıvrılırdı. Avlular gökyüzünü çerçeveler, toprakla temas ruhu diri tutardı. Bugün ise gökyüzünü yırtan gökdelenler bireyi yalıtılmış birer cam kafese hapsetti. Asansörde yanındakiyle göz teması kurmaktan çekinen modern insan, beton bloklar yükseldikçe yalnızlığın derinliğinde boğulmaktadır. Mekan yalnızca oturulan bir alan değildir; insan ruhunu biçimlendiren mimari bir ahlaktır.”\n\nSoru:\n'Mekan insan ruhunu biçimlendiren mimari bir ahlaktır' tezini geleneksel ve modern şehir dokusu kıyası üzerinden yorumlayınız.",
        "cevap": "Geleneksel mimari insan ölçeğine ve komşuluk dayanışmasına göre tasarlanırken, modern dikey betonlaşma bireyi yalnızlaştırmıştır. Mekanın tasarımı doğrudan insanın sosyalleşme ve empati ahlakını şekillendirir."
    },
    {
        "no": 4, "baslik": "Dilde Kavram Yoksullaşması ve Düşünce",
        "soru": "Metin:\n“George Orwell'ın '1984' romanındaki en dehşet verici buluş, totaliter rejimin dili basitleştirerek ürettiği 'Yenisöylem' dilidir. Rejim kelimeleri yok ettikçe, insanların itiraz üretme kapasitesi de fiziksel olarak imkansızlaşır; zira dilde kelimesi olmayan bir duygu zihinde inşa edilemez. Günümüzde de emojilerin ve kısaltmaların istilasıyla benzer bir 'kavram yoksullaşması' yaşanmaktadır. Hüzün, keder, yeis ve kahır arasındaki muhteşem nüansları tek bir ağlayan sarı surata indirgeyen bir neslin derin tahliller yapması beklenemez.”\n\nSoru:\nYazarın Orwell kurgusu ile günümüz dijital dil kullanımı arasında kurduğu bağı, dilin düşünce üretme gücü ekseninde açıklayınız.",
        "cevap": "Dilin zenginliği düşüncenin sınırlarını belirler. Nüanslı kelimelerin yok edilip basit simgelere indirgenmesi, zihnin incelikli düşünme, eleştirme ve hissetme yetisini köreltir."
    },
    {
        "no": 5, "baslik": "Yapay Zeka ve Sanatta Özgünlük",
        "soru": "Metin:\n“Bir algoritma milyonlarca tabloyu tarayarak Rembrandt üslubunda kusursuz bir portre çizebilir ya da Beethoven senfonilerini andıran notalar dizebilir. Fakat makinenin bu üretimi bir sanat eseri midir, yoksa devasa bir matematiksel olasılık kolajı mıdır? Sanatı değerli kılan şey tablonun kusursuzluğu değil; sanatçının o tuvale aktardığı varoluşsal sancı, ölüm korkusu ve acılardır. Sanatçı ruhundan bir parça kanatır; algoritma ise yalnızca pikselleri sıralar.”\n\nSoru:\nBu parçaya göre yapay zekanın ürettiği kusursuz kopyaların 'gerçek bir sanat eseri' sayılamamasının temel gerekçesini açıklayınız.",
        "cevap": "Sanatın özü teknik kusursuzlukta değil, sanatçının varoluşsal sancısında ve insani yaşanmışlığında yatar. Yapay zekada bilinç ve acı çekme gibi öznel duygular olmadığı için üretimi sadece mekanik veri montajıdır."
    },
    {
        "no": 6, "baslik": "Kasa Soygunu ve Mantıksal İspat",
        "soru": "Metin:\n“Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin ifadeleri şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\nDedektif bu 4 kişiden SADECE BİRİNİN DOĞRU söylediğini tespit etmiştir.”\n\nSoru:\nEvrakları çalan kimdir? İfadelerin doğruluk analizini yaparak gerekçeli ispatını yazınız.",
        "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer ifadelerin tamamı yalan çıkar ve tek doğru kuralı sağlanır."
    },
    {
        "no": 7, "baslik": "Divan ve Garip Şiirinde Zihniyet",
        "soru": "Metin:\n“Divan edebiyatında şair, saray çevresinin yüksek zevkine hitap eden soyut mazmunlar dünyasında aşkı kutsardı. 1941'de Orhan Veli ve arkadaşları Garip hareketiyle; 'Hiçbir şeyden çekmedi dünyada / Nasırdan çektiği kadar' diyerek Süleyman Efendi'nin nasırını şiirin başköşesine oturttu. Şiir, sarayın mermer avlularından sokağa ve mahalle kahvesine indi.”\n\nSoru:\nDivan şiirinin seçkinci dili ile Garip akımının sokak dili arasındaki zihniyet devrimini şiir anlayışları üzerinden karşılaştırınız.",
        "cevap": "Divan şiiri biçimsel kurallarla seçkinlere hitap ederken; Garip akımı vezin ve kafiyeyi yıkarak şiiri demokratikleştirmiş, sıradan vatandaşın gerçek dertlerini şiirin öznesi yapmıştır."
    },
    {
        "no": 8, "baslik": "Amasya Genelgesi ve İhtilal Çağrısı",
        "soru": "Metin:\n“22 Haziran 1919'da ilan edilen Amasya Genelgesi'nin 'Vatanın bütünlüğü tehlikededir. İstanbul Hükümeti görevini yapamamaktadır. Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddeleri, Osmanlı monarşisine karşı verilmiş örtülü bir ültimatomdur. Kurtuluşun kaynağı olarak saray değil millet iradesi gösterilmiştir.”\n\nSoru:\nAmasya Genelgesi'nin kurtuluş savaşının amacı, gerekçesi ve yöntemini belirleyen bir 'ihtilal bildirgesi' olmasını meşruiyet açısından tahlil ediniz.",
        "cevap": "İstanbul Hükümeti'nin acziyeti gerekçe, bağımsızlık amaç, milletin azim ve kararı yöntemdir. Egemenliğin kaynağını saraydan halka devrederek cumhuriyetin meşruiyet zeminini kurmuştur."
    },
    {
        "no": 9, "baslik": "Zemin Sıvılaşması ve Deprem",
        "soru": "Metin:\n“Depremlerde en büyük yıkımlar genellikle fay hattının tam üstünde değil, faydan kilometrelerce uzaktaki alüvyal ovalarda gerçekleşir. Yüksek yeraltı su seviyesine sahip gevşek kumlu zeminler sarsıntıda taşıma gücünü kaybederek sıvı gibi davranır (zemin sıvılaşması). Binalar temeliyle batar veya devrilir.”\n\nSoru:\nZemin sıvılaşması mekanizmasını göz önüne alarak tarım ovalarının imara açılmasının afet riski açısından sonuçlarını yorumlayınız.",
        "cevap": "Alüvyal araziler sismik dalgaları büyüterek binaların dengesini bozar. Tarım arazilerinin yapılaşmaya açılması afetin şiddetini katlar; binalar sağlam kayalık zeminlere inşa edilmelidir."
    },
    {
        "no": 10, "baslik": "Platon'un Mağarası ve Algı",
        "soru": "Metin:\n“Platon'un mağara alegorisinde zincirlenmiş mahkumlar yalnızca duvara vuran gölgeleri izler ve bu siluetleri tek hakikat zannederler. İçlerinden biri zincirlerini kırıp dışarı çıktığında güneş ışığından gözleri kamaşsa da asıl hakikati (ideaları) kavrar. Geri dönüp gölgelerin sahte olduğunu söylediğinde ise mahkumlar onu delilikle suçlar.”\n\nSoru:\nPlaton'un mağarasındaki 'gölgeler' ile günümüz sosyal medya filtre balonları arasındaki benzerliği tahlil ediniz.",
        "cevap": "Kullanıcılar algoritmaların sunduğu filtrelenmiş verileri tek hakikat sanmaktadır. Mağaradaki gölgeler gibi sanal içerikler de birer illüzyondur; hakiki bilgi eleştirel sorgulamayla konfor alanından çıkmayı gerektirir."
    }
]

def _a4_yazdirilabilir_html(sorular, sinav, ders, konu, ogrenci):
    """
    YAZICIDA İSRAFI BİTİREN ŞABLON (TAM 1 YAPRAK / 2 SAYFA BASKI):
    Gereksiz boşluklar ve yapay sayfa atlamaları kaldırıldı.
    10 punto rahat okunur font ile tertemiz basılır.
    """
    soru_bloklari = ""
    cevap_bloklari = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Soru {s['no']}")
        soru_bloklari += f"""
        <div class="print-soru">
            <div class="soru-header">
                <span class="no-kutu">SORU {s['no']}</span>
                <span class="baslik-kutu">[{b_ad}]</span>
            </div>
            <div class="soru-metin">{f_soru}</div>
            <div class="cevap-cizgi">Öğrenci Analiz ve Çözümü: ____________________________________________________________________</div>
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
.print-soru {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px dashed #cbd5e1;
}}
.soru-header {{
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
.soru-metin {{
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
    <button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Olarak Kaydet (Çift Taraflı Baskı)</button>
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
    # CSS: SAYFA ORTASINDAKİ FİZİKSEL BEYAZ A4 KAĞIDI
    A4_KAGIT_CSS = """
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
.fiziksel-a4-kagit {
    background-color: #FFFFFF !important;
    width: 100% !important;
    max-width: 880px !important;
    margin: 15px auto 30px auto !important;
    padding: 40px 50px !important;
    border-radius: 6px !important;
    box-shadow: 0 15px 50px rgba(0, 0, 0, 0.75), 0 2px 10px rgba(0,0,0,0.3) !important;
    border: 1px solid #CBD5E1 !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Georgia, serif !important;
}
.fiziksel-a4-kagit * { color: #0F172A !important; }
.a4-soru-blogu {
    margin-bottom: 25px;
    padding-bottom: 18px;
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
    font-size: 14px;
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
    c1, c2, c3 = st.columns([1.2, 1.5, 1.8], gap="small")
    with c1:
        sinavlar = list(TUM_SINAVLAR.keys())
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)
    with c2:
        dersler = list(TUM_SINAVLAR[secilen_sinav].keys())
        secilen_ders = st.selectbox("📚 2. Ders:", dersler)
    with c3:
        konular = TUM_SINAVLAR[secilen_sinav][secilen_ders]
        secilen_konu = st.selectbox("🎯 3. Konu:", konular)

    session_key = f"a4_kesin_{secilen_sinav}_{secilen_ders}"

    # Soruları yükle (Her derste tam 10 soru hazır)
    if session_key not in st.session_state:
        st.session_state[session_key] = VARSAYILAN_SORULAR

    aktif_sorular = st.session_state.get(session_key, VARSAYILAN_SORULAR)
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # ÜST BUTONLAR: YAZDIRMA & KARIŞTIRMA
    col_dl1, col_dl2 = st.columns([2.5, 1.5])
    with col_dl1:
        st.caption(f"📌 {secilen_ders} - {secilen_konu} (Tam {len(aktif_sorular)} Soru). Cevaplarını kağıdın içindeki geniş alanlara yaz ve puanlat; başarılarına anında işlensin!")
    with col_dl2:
        pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_sinav, secilen_ders, secilen_konu, ogrenci_adi)
        st.download_button(
            label=f"🖨️ A4 Kitapçığı Yazdır / İndir",
            data=pdf_html,
            file_name=f"A4_{secilen_sinav}_{secilen_ders}_Kitapcik.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )

    # 2. İŞTE O BEMBEYAZ FİZİKSEL A4 KAĞIDI! (TAM EKRANIN ORTASINDA ALT ALTA DİZİLİ)
    st.markdown(f"""
    <div class='fiziksel-a4-kagit'>
        <div style='border-bottom: 2px solid #0F172A; padding-bottom: 10px; margin-bottom: 22px; display:flex; justify-content:space-between; align-items:flex-end;'>
            <div>
                <div style='font-size:16px; font-weight:900;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</div>
                <div style='font-size:12px; color:#2563EB; font-weight:800; margin-top:3px;'>{secilen_sinav} • {secilen_ders.upper()} — {secilen_konu.upper()}</div>
            </div>
            <div style='text-align:right; font-size:11px; color:#64748B; font-weight:700;'>
                Öğrenci: {ogrenci_adi} | Kitapçık: A
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Bütün Sorular A4 Kağıdının İçinde Alt Alta Sırayla Akıyor:
    for i, s in enumerate(aktif_sorular):
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', secilen_konu)

        # Sorunun Kendisi
        st.markdown(f"""
            <div class='a4-soru-blogu'>
                <div><span class='a4-soru-no-rozet'>SORU {s['no']}</span>
                <span class='a4-baslik-yazi'>{b_ad}</span></div>
                <div class='a4-metin-govde'>{f_soru}</div>
            </div>
        """, unsafe_allow_html=True)

        # UZATILMIŞ GENİŞ CEVAP DEFTERİ ALANI
        ogrenci_cevap = st.text_area(
            f"Soru {s['no']} Çözüm ve Analiziniz:",
            key=f"cevap_alani_{session_key}_{i}",
            height=140,
            placeholder=f"Soru {s['no']} hakkındaki detaylı çıkarımınızı, gerekçenizi ve cevabınızı buraya yazın..."
        )

        # PUANLA BUTONU VE MODEL CEVAP
        col_btn, col_exp = st.columns([1.8, 3])
        with col_btn:
            if st.button(f"🧠 Puanla & Başarılarıma Kaydet (#{s['no']})", key=f"btn_puan_{session_key}_{i}"):
                if ogrenci_cevap.strip():
                    with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                        prompt = (
                            f"SINAV: {secilen_sinav} | DERS: {secilen_ders}\n"
                            f"SORU: {s['soru']}\n\n"
                            f"İDEAL ÇÖZÜM: {s['cevap']}\n\n"
                            f"ÖĞRENCİ: '{ogrenci_cevap}'\n\n"
                            "Öğrencinin cevabını 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). Eksiklerini ve doğru yakaladığı yerleri motive edici açıkla."
                        )
                        degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman {secilen_ders} sınav koçusun.")
                        st.info(degerlendirme)

                        # Başarılarım ve Haftalık Rapor Kaydı
                        bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                        veri.setdefault("gunluk_soru", {})
                        veri["gunluk_soru"].setdefault(bugun_tarih, {})
                        veri["gunluk_soru"][secilen_ders] = veri["gunluk_soru"][bugun_tarih].get(secilen_ders, 0) + 1
                        veri.setdefault("log", []).append({
                            "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                            "islem": f"{secilen_sinav} - {secilen_ders} Soru {s['no']} çözüldü."
                        })
                        kaydet(veri, True)
                        st.success("🏆 Bu soru 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru)")
                else:
                    st.warning("Lütfen önce kutuya cevabınızı yazın.")

        with col_exp:
            with st.expander("💡 İdeal Model Çözümü Gör"):
                st.write(s['cevap'])

        st.write("")

    # A4 Kağıdının Kapanışı
    st.markdown("""
        <div style='border-top:1.5px solid #CBD5E1; padding-top:10px; margin-top:20px; display:flex; justify-content:space-between; font-size:11px; color:#64748B;'>
            <span>Süper Hoca AI Sınav ve Muhakeme Enstitüsü</span>
            <span>Test Bitti. Cevaplarınızı kontrol ediniz.</span>
        </div>
    </div>
    """, unsafe_allow_html=True)