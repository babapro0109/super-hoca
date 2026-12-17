# -*- coding: utf-8 -*-
import os, json, re, datetime
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- GERÇEK ÖSYM/ALES FORMATINDA UZUN PARAGRAFLI OKUDUĞUNU ANLAMA SORULARI ---
VARSAYILAN_SORU_HAVUZU = {
    "Türkçe & Uzun Paragraf": [
        {
            "no": 1,
            "baslik": "Dijital Bellek ve İnsanın Unutma Hakkı",
            "soru": "Metin:\n"
                    "“Geleneksel çağlarda unutmak, zihnin kusuru değil; aksine geçmişin ağırlığını hafifleten, insanı bugüne ve eyleme hazırlayan biyolojik bir arınma mekanizmasıydı. İnsan unutabildiği için affeder, unutabildiği için yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucuları ve arama motorlarıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız, gençlik yanılgılarımız, pişmanlıklarımız dijital bir dövme gibi üzerimize kazınıyor. Dijital bellek her şeyi depolar ama hiçbir şeyi hissetmez; insan ise unutabildiği nispette acılarını sağaltır ve kendini yeniden inşa eder. Bugün mahkemelerin gündemine giren 'unutulma hakkı' talebi, aslında insanın kendi hikayesini geçmişin dijital prangalarından kurtarma feryadından başka bir şey değildir.”\n\n"
                    "Soru:\n"
                    "Yazarın 'unutma' eylemine yüklediği insani ve psikolojik işlevi, dijital belleğin getirdiği tehlikelerle karşılaştırarak; metinde geçen 'geçmişin dijital prangalarından kurtulma' ifadesini kendi cümlelerinizle derinlemesine analiz ediniz.",
            "cevap": "Yazar unutmayı insan ruhunun kendini yenilemesi ve acılarını sağaltması için zorunlu bir savunma mekanizması olarak görmektedir. Dijital bellek ise insanı geçmişteki hatalarıyla sonsuza kadar yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır. 'Dijital prangalar', kişinin geçmiş verilerinin geleceğini ipotek altına almasını temsil eder."
        },
        {
            "no": 2,
            "baslik": "Hız Kültürü ve Sabırsızlığın Estetiği",
            "soru": "Metin:\n"
                    "“Günümüz insanı, süresi birkaç dakikayı geçen bir videoya bile tahammül edemeyen bir dikkat erozyonunun kurbanıdır. Her şeyin anında tüketildiği, kaydırılarak geçildiği (scroll kültürü) bir dünyada 'beklemek', adeta tahammül edilemez bir zaman israfı olarak kodlanmaktadır. Halbuki derin düşünce, felsefi tefekkür ve hakiki bir sanat eseriyle temas kurmak; sabırla oyalanmayı, durmayı ve zihinsel bir kuluçka dönemini şart koşar. Sayfalarını çevirirken durup düşündürmeyen, okuru yavaşlamaya zorlamayan bir metin ancak anlık bir eğlenceliktir. Hızın kutsandığı yerde bilgelik körelir; geriye yalnızca yüzeysel enformasyon kırıntıları kalır.”\n\n"
                    "Soru:\n"
                    "Bu parçada eleştirilen modern 'hız kültürü'nün bireyin düşünme ve sanat algısı üzerindeki tahribatını, metnin ana düşüncesi ekseninde değerlendiriniz.",
            "cevap": "Metin, hızın yüzeyselliği beslediğini ve derinleşmeyi imkansız kıldığını savunur. Sanat ve felsefe durup düşünmeyi gerektirir; her şeyi hızlıca tüketmeye alışan modern zihin, sabır ve emek isteyen hakiki bilgelik ve sanatsal deneyimden yoksun kalmaktadır."
        },
        {
            "no": 3,
            "baslik": "Mekan, Beton ve Yabancılaşma",
            "soru": "Metin:\n"
                    "“Geleneksel bir Osmanlı mahallesinde evler birbirinin güneşini kesmeyecek şekilde konumlanır, sokaklar komşuların birbirine selam vereceği insani ölçekte kıvrılırdı. Avlular gökyüzünü çerçeveler, toprakla doğrudan temas insanın tabiatla bağını diri tutardı. Bugün ise gökyüzünü yırtan gökdelenler ve güvenlikli siteler, bireyi adeta yalıtılmış birer cam kafese hapsetti. Asansörde yanındakiyle göz teması kurmaktan çekinen, yüzlerce komşusunun adını dahi bilmeyen modern insan, beton blokların yüksekliği arttıkça yalnızlığın derinliğinde boğulmaktadır. Mekan yalnızca oturulan bir alan değildir; insan ruhunu biçimlendiren mimari bir ahlaktır.”\n\n"
                    "Soru:\n"
                    "Parçada savunulan 'Mekan yalnızca oturulan bir alan değil, insan ruhunu biçimlendiren mimari bir ahlaktır' tezini geleneksel ve modern şehir dokusu kıyası üzerinden yorumlayınız.",
            "cevap": "Geleneksel mimari insan ölçeğine ve komşuluk dayanışmasına göre tasarlanırken, modern dikey betonlaşma bireyi yalnızlaştırmış ve yabancılaştırmıştır. Mekanın tasarımı doğrudan insanın sosyalleşme, paylaşma ve empati kurma ahlakını şekillendirmektedir."
        },
        {
            "no": 4,
            "baslik": "Dilde Kavram Yoksullaşması ve Düşünce",
            "soru": "Metin:\n"
                    "“George Orwell'ın '1984' romanındaki en dehşet verici buluş, totaliter rejimin dili basitleştirerek ürettiği 'Yenisöylem' dilidir. Rejim kelimeleri yok ettikçe, insanların rejim karşıtı düşünce üretme kapasitesi de fiziksel olarak imkansızlaşır; zira dilde kelimesi olmayan bir duygu zihinde inşa edilemez. Günümüzde de emojilerin, kısaltmaların ve sığ sokak jargonunun istilası altına giren Türkçede benzer bir 'kavram yoksullaşması' yaşanmaktadır. 'Üzüntü', 'hüzün', 'keder', 'yeis', 'kahır' kelimeleri arasındaki o muhteşem nüansları kaybedip hepsini tek bir ağlayan surat emojisine indirgeyen bir neslin, derin duygusal ve felsefi tahliller yapabilmesi beklenemez.”\n\n"
                    "Soru:\n"
                    "Yazarın Orwell'ın kurgusu ile günümüz dijital dil kullanımı arasında kurduğu paralelliği, dilin düşünce üretme gücü bağlamında açıklayınız.",
            "cevap": "Dilin zenginliği düşüncenin sınırlarını belirler. Kavramların ve nüanslı kelimelerin yok edilip basit simgelere indirgenmesi, zihnin incelikli düşünme, eleştirme ve hissetme yetisini köreltir; bireyi sığ bir düşünce kalıbına hapseder."
        },
        {
            "no": 5,
            "baslik": "Yapay Zeka ve Sanatta Özgünlük",
            "soru": "Metin:\n"
                    "“Bir algoritma milyonlarca yağlı boya tabloyu tarayarak Rembrandt üslubunda kusursuz bir portre çizebilir ya da Beethoven senfonilerini andıran notalar dizebilir. Fakat makinenin bu üretimi bir sanat eseri midir, yoksa devasa bir matematiksel olasılık kolajı mıdır? Sanatı değerli kılan şey nihai tablonun kusursuzluğu değil; sanatçının o tuvale aktardığı varoluşsal sancı, ölüm korkusu, hayal kırıklıkları ve yaşadığı çağın acılarıdır. Sanatçı tuvale fırçayı vururken aynı zamanda ruhundan bir parça kanatır; algoritma ise yalnızca pikselleri ve frekansları sıralar. İnsani acıdan beslenmeyen hiçbir üretim, insan ruhunda kalıcı bir yankı uyandıramaz.”\n\n"
                    "Soru:\n"
                    "Bu parçaya göre yapay zekanın ürettiği kusursuz taklitlerin 'gerçek bir sanat eseri' sayılamamasının temel gerekçesini açıklayınız.",
            "cevap": "Sanatın özü teknik mükemmellikte değil, sanatçının varoluşsal sancısında, acılarında ve insani yaşanmışlığında yatar. Yapay zekada bilinç, acı çekme ve ölüm kaygısı gibi öznel duygular olmadığı için üretimi sadece mekanik bir veri birleştirmesidir."
        },
        {
            "no": 6,
            "baslik": "Tüketim Kültürü ve Sahip Olma İllüzyonu",
            "soru": "Metin:\n"
                    "“Erich Fromm, insanın varoluşunu iki temel kipe ayırır: 'Sahip olmak' ve 'Olmak'. Modern kapitalist reklam endüstrisi, bireye sürekli olarak yeni bir nesneye sahip olduğunda eksik parçalanmış kimliğini tamamlayacağı illüzyonunu aşılar. Son model bir telefona, markalı bir cekete veya lüks bir arabaya sahip olmak, bireye sahte bir özdeğer ve statü duygusu kazandırır. Ancak satın alınan her nesne tüketildiği anda büyü bozulur ve yerini daha derin bir boşluğa bırakır. Çünkü insan, sahip olduklarıyla değil; zihinsel derinliğiyle, sevebilme kapasitesiyle ve ürettikleriyle yani 'olduğu' şeyle insanlaşır.”\n\n"
                    "Soru:\n"
                    "Parçada ele alınan 'Sahip Olmak' ile 'Olmak' kipleri arasındaki çatışmayı, günümüz insanının tüketim bağımlılığı üzerinden yorumlayınız.",
            "cevap": "Modern insan içsel boşluğunu ve kimlik eksikliğini sürekli nesneler satın alarak kapatmaya çalışır (sahip olmak). Ancak kalıcı tatmin eşyada değil, bireyin kendini bilgiyle, ahlakla ve sevgiyle dönüştürmesinde (olmak kipinde) gizlidir."
        },
        {
            "no": 7,
            "baslik": "Eğitimde Standartlaşma ve Deha Katli",
            "soru": "Metin:\n"
                    "“Bir ağaca tırmanma yarışması düzenleyip bu yarışmaya maymun, balık, fil ve kuşu aynı anda sokarsanız, balık tüm hayatını yeteneksiz ve aptal olduğuna inanarak geçirir. Ne yazık ki modern kitle eğitim sistemleri Sanayi Devrimi'nin fabrika modeline göre dizayn edilmiştir: Tek tip müfredat, tek tip sınavlar ve standartlaştırılmış başarı kriterleri. Bu sistem; hayal gücü yüksek ressamları, felsefi sorgulama yapan düşünürleri veya el becerisi üstün zanaatkârları aynı çoktan seçmeli kalıba dökmeye çalışmaktadır. Standartlaşma ortalama insan yetiştirmede başarılı olabilir fakat dehanın filizlenmesini boğan en büyük mengenelerden biridir.”\n\n"
                    "Soru:\n"
                    "Yazarın eğitim sisteminde 'balığın ağaca tırmanmaya zorlanması' metaforuyla getirdiği temel eleştiriyi, bireysel yetenekler açısından değerlendiriniz.",
            "cevap": "Her bireyin zeka türü ve yeteneği farklıdır. Tek tip sınavlara dayalı standartlaştırılmış eğitim, öğrencilerin özgün kabiliyetlerini göz ardı ederek onları tek bir başarı tanımına zorlamakta ve potansiyellerini köreltmektedir."
        },
        {
            "no": 8,
            "baslik": "Bilimsel Kuşku ve Dogmatizm",
            "soru": "Metin:\n"
                    "“Bilimi dogmatik inançlardan ayıran en hayati çizgi, kendi yanılabilirliğini baştan kabul etmesidir. Karl Popper'ın belirttiği gibi, bir teoriyi 'bilimsel' kılan şey onun doğrulanabilir olması değil, çürütülebilir (yanlışlanabilir) olmasıdır. Bilim insanı hipotezine aşık olmaz; aksine onun açıklarını, eksiklerini bulmak için acımasızca test eder. Newton fiziğinin asırlarca mutlak gerçek sanılmasından sonra Einstein'ın çıkıp uzay-zaman eğriliğiyle yeni bir paradigma kurabilmesi, bilimin şüpheyle nefes alıp vermesi sayesindedir. Kuşkunun bittiği, kesin doğruların tabulaştığı yerde bilim biter, bağnazlık başlar.”\n\n"
                    "Soru:\n"
                    "Parçaya göre bilimin gelişmesini sağlayan en temel itici gücün 'yanılabilme cesareti ve kuşku' olmasını Newton-Einstein dönüşümü üzerinden açıklayınız.",
            "cevap": "Bilim hiçbir bilgiyi değişmez bir dogma saymaz. Newton'un teorisi kendi çağında mükemmel olsa da şüpheci yaklaşımla sorgulanmış ve Einstein daha kapsayıcı bir model geliştirmiştir. İlerleme, var olan doğruları cesurca sorgulamakla mümkündür."
        },
        {
            "no": 9,
            "baslik": "Ekolojik Kriz ve İnsan Kibri",
            "soru": "Metin:\n"
                    "“Aydınlanma çağından bu yana insanlık, kendini doğanın bir parçası değil; doğanın efendisi, onu dilediği gibi yağmalayabileceği bir hammadde deposu olarak görmüştür. Kartezyen felsefenin insanı 'özne', doğayı ise cansız 'nesne' olarak kodlayan bu kibri, bugün küresel ısınma, kuruyan nehirler ve yok olan türlerle gezegeni uçurumun kenarına getirmiştir. Oysa doğanın insana ihtiyacı yoktur ama insanın temiz bir nefes ve bir yudum su için doğaya mutlak bağımlılığı vardır. İnsanoğlu tabiata hükmetme kibrini bırakıp onunla yeniden uyumlu bir simbiyotik bağ kurmadıkça, kendi elleriyle hazırladığı ekolojik kıyametten kaçamayacaktır.”\n\n"
                    "Soru:\n"
                    "Bu parçada eleştirilen 'insanmerkezci (antroposentrik) doğa kibri'nin sonuçlarını ve yazarın çözüm olarak önerdiği bakış açısını yorumlayınız.",
            "cevap": "İnsanın kendini doğanın hakimi sanıp onu şuursuzca tüketmesi küresel felaketlere yol açmıştır. Çözüm, insanın doğanın efendisi değil sadece bir parçası olduğunu kabul ederek onunla uyum içinde (simbiyotik) yaşamayı öğrenmesidir."
        },
        {
            "no": 10,
            "baslik": "Tarihsel Bilinç ve Geçmişin Dersleri",
            "soru": "Metin:\n"
                    "“Tarih bilimi, tozlu kütüphanelerde geçmişte ölmüş kralların savaş tarihlerini ezberleme alanı değildir. Churchill'in veciz ifadesiyle: 'Geçmişe ne kadar geriye bakarsanız, geleceği o kadar uzağı görebilirsiniz.' Tarih, insan doğasının kriz anlarında verdiği tepkilerin devasa bir laboratuvarıdır. Ekonomik krizlerin faşizmi nasıl doğurduğunu, adaletin çöktüğü imparatorlukların nasıl içten çürüdüğünü tarihten öğrenmeyen toplumlar, aynı felaketleri farklı kostümlerle yeniden ve daha acı şekilde yaşamak zorunda kalırlar. Geçmişini bilmeyen bir millet, hafızasını kaybetmiş bir insana benzer; nereye gideceğini bilemez.”\n\n"
                    "Soru:\n"
                    "Yazarın 'Geçmişini bilmeyen millet, hafızasını kaybetmiş insana benzer' benzetmesinden yola çıkarak, tarih bilincinin bir toplumun geleceği inşa etmesindeki işlevini değerlendiriniz.",
            "cevap": "Hafızası olmayan bir birey kimliğini ve yön duygusunu kaybeder. Tarih de toplumların kolektif hafızasıdır; geçmişin hatalarından ders çıkarmayan toplumlar aynı krizlere tekrar yakalanır. Geleceğin sağlıklı inşası tarihsel bilinçle mümkündür."
        }
    ],
    "Edebiyat": [
        {
            "no": 1, "baslik": "Divan ve Garip Şiiri Karşıtlığı",
            "soru": "Divan şiirindeki 'saray estetiği ve mazmunlar' ile Garip akımının 'nasır ve kundura' gibi sıradan unsurları şiire sokma hamlesini edebi zihniyet devrimi açısından kıyaslayınız.",
            "cevap": "Divan şiiri seçkin zümreye hitap eden soyut bir yapıdayken; Garip akımı şiiri sokağa indirmiş, vezin ve kafiyeyi reddederek sıradan insanın günlük dertlerini şiirin merkezine oturtmuştur."
        },
        {
            "no": 2, "baslik": "Modern Romanda Yabancılaşma",
            "soru": "Modern Türk romanında (özellikle Yusuf Atılgan ve Oğuz Atay'da) ana karakterlerin toplumdan izole olup iç monologlara çekilmelerinin sosyo-kültürel nedenlerini değerlendiriniz.",
            "cevap": "Hızlı modernleşme sürecinde geleneksel bağları kopmuş fakat Batılı bireyciliği de tam oturtamamış Türk aydınının yaşadığı kimlik bunalımı ve varoluşsal yabancılaşmadır."
        }
    ],
    "Matematik & Mantık": [
        {
            "no": 1, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
            "soru": "Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin ifadeleri şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\nDedektif bu 4 kişiden SADECE BİRİNİN DOĞRU söylediğini tespit etmiştir. Buna göre evrakları çalan kimdir? Gerekçelendiriniz.",
            "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer ifadelerin tamamı yalan çıkar ve tek doğru şartı sağlanır."
        }
    ]
}


def _ai_yeni_sorular_uret(brans, konu):
    prompt = (
        f"ÖSYM YKS (TYT-AYT) ve ALES standartlarında {brans} alanında tam 10 adet GERÇEK UZUN PARAGRAFLI (her biri 120-180 kelimelik zengin metin içeren) AÇIK UÇLU OKUDUĞUNU ANLAMA VE ANALİZ SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D ŞIKLARI KULLANMA!\n"
        "Formatı kesinlikle şöyle yap:\n"
        "[SORU] [Başlık] Metin: “...” Soru: ...\n"
        "[CEVAP] Model analitik çözüm ve ana fikir\n"
    )
    ham = gemini.gemini_sor(prompt, f"Sen {brans} alanında ÖSYM soru komisyonu başyazarısın.")
    sorular = []
    bloklar = re.split(r'\[SORU\]|\n(?=\d+[\).\s])', ham)
    no = 1
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 40:
            continue
        c_m = re.search(r'\[CEVAP\]|CEVAP[\s:]*', b, re.I)
        if c_m:
            s_metin = b[:c_m.start()].strip()
            c_metin = b[c_m.end():].strip()
        else:
            s_metin = b.strip()
            c_metin = "Analitik metin çözümlemesi ve ana fikir gerekçelendirmesi."
        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()
        if len(s_metin) > 30:
            sorular.append({"no": no, "baslik": f"Metin Çözümleme #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 4 else VARSAYILAN_SORU_HAVUZU.get(brans, VARSAYILAN_SORU_HAVUZU[
        "Türkçe & Uzun Paragraf"])


def _a4_yazdirilabilir_html(sorular, brans, ogrenci):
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
                <div class="cizgi-etiket">ÖĞRENCİ METİN ANALİZİ VE YORUM ALANI:</div>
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
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">BRANŞ: {brans.upper()} ({len(sorular)} UZUN PARAGRAF SORUSU)</div>
    </div>
    <div style="text-align:right; font-size: 11px; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div>
    {soru_kartlari}
</div>

<div class="cevap-sayfasi">
    <div style="font-size: 13px; font-weight: 900; margin-bottom: 10px; color: #0f172a;">📌 MODEL METİN ANALİZLERİ VE ANA FİKİRLER:</div>
    {cevaplar_html}
</div>
</body>
</html>"""


def sayfa(veri, kaydet, kart, G):
    col1, col2 = st.columns([1.5, 1], gap="medium")
    with col1:
        brans_listesi = list(VARSAYILAN_SORU_HAVUZU.keys())
        secilen_brans = st.selectbox("📚 Ders / Branş Seç:", brans_listesi)
    with col2:
        session_key = f"sb_brans_v4_{secilen_brans}"
        if session_key not in st.session_state:
            st.session_state[session_key] = VARSAYILAN_SORU_HAVUZU.get(secilen_brans, [])

        if st.button(f"⚡ {secilen_brans} İçin 10 Yeni Uzun Soru Üret", use_container_width=True, type="primary"):
            with st.spinner(f"Süper Hoca {secilen_brans} için 10 yeni uzun metinli soru hazırlıyor..."):
                yeni = _ai_yeni_sorular_uret(secilen_brans, "Uzun Paragraf & Metin Analizi")
                st.session_state[session_key] = yeni
                st.session_state[f"v_{session_key}"] = st.session_state.get(f"v_{session_key}", 0) + 1
                st.rerun()

    aktif_sorular = st.session_state.get(session_key, VARSAYILAN_SORU_HAVUZU.get(secilen_brans, []))
    ogrenci_adi = veri.get("isim", "Öğrenci")

    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {secilen_brans} alanında tam {len(aktif_sorular)} uzun metin hazır! Paragrafları dikkatle oku, çıkarımını yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")
        v_num = st.session_state.get(f"v_{session_key}", 0)

        for i, s in enumerate(aktif_sorular):
            f_soru = s['soru'].replace('\n', '<br>')
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:20px 24px; margin-top:18px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_brans)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.65; margin-top:12px;'>
                        {f_soru}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Metin Çıkarımınız ve Analiziniz:",
                key=f"cevap_input_p_{session_key}_{v_num}_{i}",
                height=140,
                placeholder="Paragraftaki ana fikri, yazarın temel tezini ve kendi çıkarımını buraya detaylıca yaz..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})", key=f"btn_p_p_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca metin analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"METİN VE SORU:\n{s['soru']}\n\n"
                                f"İDEAL ANALİZ:\n{s['cevap']}\n\n"
                                f"ÖĞRENCİNİN YORUMU:\n'{ogrenci_cevap}'\n\n"
                                "Öğrencinin okuduğunu anlama çıkarımını 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). "
                                "Metindeki hangi kilit noktayı iyi yakaladığını ve hangi derin anlamı atladığını motive edici bir dille açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman bir {secilen_brans} sınav koçusun.")
                            st.info(degerlendirme)

                            # --- BAŞARILARIM VE RAPORLARA KAYIT ---
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})
                            veri["gunluk_soru"][bugun_tarih][secilen_brans] = veri["gunluk_soru"][bugun_tarih].get(
                                secilen_brans, 0) + 1

                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{secilen_brans} soru bankasında Soru {s['no']} çözüldü ve değerlendirildi."
                            })

                            kaydet(veri, True)
                            st.success(
                                f"🏆 Harika! Bu uzun paragraf analizi 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
                    else:
                        st.warning("Lütfen önce kutuya metin hakkındaki kendi analizini yaz.")

            with st.expander("💡 İdeal Model Analizi ve Ana Fikri Gör"):
                st.write(s['cevap'])

            st.write("")

    # ==================== SEKME 2: YAZICIDAN ÇIKART (A4 KİTAPÇIĞI) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown(
                f"📄 **{secilen_brans} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında tam 10 uzun paragraf sorusunun her birinin altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_brans, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {secilen_brans} (10 Uzun Soru) A4 İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_brans}_10UzunSoru_Kitapcik.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1400, scrolling=True)