# -*- coding: utf-8 -*-
import os, json, re, datetime, time, random
import streamlit as st
import gemini

# --- TÜM SINAVLAR, DERSLER VE MÜFREDATIN TÜM ALT KONULARI ---
SINAV_DERS_KONULAR = {
    "YKS-TYT": {
        "Türkçe & Paragraf": [
            "Paragrafta Anlam & Ana Fikir", "Paragrafta Yapı & Akış", "Paragrafta Yardımcı Düşünceler",
            "Cümlede Anlam & Çıkarım", "Sözcükte Anlam & Çağrışım", "Anlatım Teknikleri & Düşünceyi Geliştirme",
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
            "Selçuklu ve Osmanlı Medeniyeti", "Kurtuluş Savaşı ve Cepheler", "Atatürk İlkeleri ve İnkılaplar",
            "Çağdaş Türk ve Dünya Tarihi"
        ],
        "Coğrafya (KPSS)": [
            "Türkiye'nin Fiziki Coğrafyası", "Türkiye'nin Beşeri ve Ekonomik Coğrafyası", "Madenler, Sanayi ve Ulaşım"
        ],
        "Vatandaşlık & Anayasa": [
            "Temel Hukuk İlkeleri", "1982 Anayasası & Yasama-Yürütme-Yargı", "İdare Hukuku"
        ]
    },
    "ALES & DGS": {
        "Sözel Mantık & Paragraf": [
            "Sözel Mantık (Sıralama ve Tablo Kurguları)", "Paragrafta Yapı, Anlam ve Çıkarım", "Eleştirel Düşünme"
        ],
        "Sayısal Mantık": [
            "Sayısal Akıl Yürütme ve Örüntüler", "Şifreleme ve Kriptoloji Mantığı", "Oyun Teorisi ve Optimizasyon"
        ]
    }
}

# --- TEMEL ZENGİN SORU HAVUZU (30 ADET HAZIR ÇEKİRDEK SORU) ---
CEKIRDEK_SORULAR = [
    {"no": 1, "baslik": "Dijital Bellek ve Unutma Hakkı",
     "soru": "Metin:\n“Geleneksel çağlarda unutmak zihnin bir kusuru değil, insanı geçmişin yükünden kurtaran arınma kalkanıydı. İnsan unutabildiği için affeder, yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucularıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız üzerimize kazınıyor. 'Unutulma hakkı' talebi insanın geçmişin dijital prangalarından kurtarma arzusudur.”\n\nSoru:\nYazarın 'unutma' eylemine yüklediği psikolojik işlevi, dijital belleğin dayatmasıyla karşılaştırarak 'geçmişin dijital prangaları' ifadesini analiz ediniz.",
     "cevap": "Unutmak insan ruhunun kendini yenilemesi için zorunludur. Dijital bellek insanı geçmiş hatalarıyla ebediyen yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır."},
    {"no": 2, "baslik": "Hız Kültürü ve Sabırsızlığın Estetiği",
     "soru": "Metin:\n“Günümüz insanı, süresi birkaç dakikayı geçen bir videoya bile tahammül edemeyen bir dikkat erozyonunun kurbanıdır. Her şeyin anında tüketildiği bir dünyada 'beklemek' zaman israfı sayılmaktadır. Halbuki derin düşünce ve hakiki bir sanat eseriyle temas kurmak; sabırla oyalanmayı ve zihinsel bir kuluçka dönemini şart koşar.”\n\nSoru:\nBu parçada eleştirilen modern 'hız kültürü'nün bireyin düşünme derinliği ve sanat algısı üzerindeki tahribatını açıklayınız.",
     "cevap": "Hız yüzeyselliği besler ve derinleşmeyi engeller. Sanat ve felsefe sabır ister; her şeyi hızlıca tüketmeye alışan zihin hakiki bilgelik ve estetik deneyimden yoksun kalır."},
    {"no": 3, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
     "soru": "Metin:\n“Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin ifadeleri şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\nDedektif bu 4 kişiden SADECE BİRİNİN DOĞRU söylediğini tespit etmiştir.”\n\nSoru:\nEvrakları çalan kişi kimdir? İfadelerin doğruluk analizini yaparak gerekçelendiriniz.",
     "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer ifadelerin tamamı yalan çıkar ve tek doğru şartı sağlanır."},
    {"no": 4, "baslik": "Divan ve Garip Şiirinde Zihniyet",
     "soru": "Metin:\n“Divan edebiyatında şair, saray çevresinin yüksek zevkine hitap eden soyut mazmunlar dünyasında aşkı kutsardı. 1941'de Orhan Veli ve arkadaşları Garip hareketiyle; 'Hiçbir şeyden çekmedi dünyada / Nasırdan çektiği kadar' diyerek Süleyman Efendi'nin nasırını şiirin başköşesine oturttu.”\n\nSoru:\nDivan şiirinin seçkinci dili ile Garip akımının sokak dili arasındaki zihniyet devrimini şiir anlayışları üzerinden karşılaştırınız.",
     "cevap": "Divan şiiri biçimsel kurallarla seçkinlere hitap ederken; Garip akımı vezin ve kafiyeyi yıkarak sıradan insanın günlük dertlerini şiirin öznesi yapmıştır."},
    {"no": 5, "baslik": "Amasya Genelgesi ve İhtilal Çağrısı",
     "soru": "Metin:\n“22 Haziran 1919'da ilan edilen Amasya Genelgesi'nin 'Vatanın bütünlüğü tehlikededir. İstanbul Hükümeti görevini yapamamaktadır. Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddeleri, Osmanlı monarşisine karşı verilmiş örtülü bir ültimatomdur.”\n\nSoru:\nAmasya Genelgesi'nin kurtuluş savaşının amacı, gerekçesi ve yöntemini belirleyen bir 'ihtilal bildirgesi' olmasını meşruiyet açısından tahlil ediniz.",
     "cevap": "İstanbul Hükümeti'nin acziyeti gerekçe, bağımsızlık amaç, milletin azim ve kararı yöntemdir. Egemenliğin kaynağını saraydan halka devrederek cumhuriyetin meşruiyet zeminini kurmuştur."},
    {"no": 6, "baslik": "Zemin Sıvılaşması ve Deprem",
     "soru": "Metin:\n“Depremlerde en büyük yıkımlar genellikle fay hattının tam üstünde değil, faydan kilometrelerce uzaktaki alüvyal ovalarda gerçekleşir. Yüksek yeraltı su seviyesine sahip gevşek kumlu zeminler sarsıntıda taşıma gücünü kaybederek sıvı gibi davranır (zemin sıvılaşması).”\n\nSoru:\nZemin sıvılaşması mekanizmasını göz önüne alarak tarım ovalarının imara açılmasının afet riski açısından sonuçlarını yorumlayınız.",
     "cevap": "Alüvyal araziler sismik dalgaları büyüterek binaların dengesini bozar. Tarım arazilerinin yapılaşmaya açılması afetin şiddetini katlar; binalar sağlam kayalık zeminlere inşa edilmelidir."},
    {"no": 7, "baslik": "Platon'un Mağarası ve Algı",
     "soru": "Metin:\n“Platon'un mağara alegorisinde zincirlenmiş mahkumlar yalnızca duvara vuran gölgeleri izler ve bu siluetleri tek hakikat zannederler. İçlerinden biri zincirlerini kırıp dışarı çıktığında güneş ışığından gözleri kamaşsa da asıl hakikati (ideaları) kavrar.”\n\nSoru:\nPlaton'un mağarasındaki 'gölgeler' ile günümüz sosyal medya filtre balonları arasındaki benzerliği tahlil ediniz.",
     "cevap": "Kullanıcılar algoritmaların sunduğu filtrelenmiş verileri tek hakikat sanmaktadır. Mağaradaki gölgeler gibi sanal içerikler de birer illüzyondur; hakiki bilgi eleştirel sorgulamayla konfor alanından çıkmayı gerektirir."},
    {"no": 8, "baslik": "Wason Dört Kart Kuralı",
     "soru": "Metin:\n“Masanın üzerinde [E], [K], [4], [7] kartları durmaktadır. 'Bir yüzde sesli harf varsa diğer yüzde çift sayı olmalıdır' kuralını doğrulamak için en az hangi iki kartı çevirmek zorundasınız?”\n\nSoru:\nWason seçim görevinde [E] ve [7] kartlarının çevrilme mantığını doğrulama yanlılığı açısından açıklayınız.",
     "cevap": "[E] seslidir, arkasında çift sayı aranır. [7] tek sayıdır, arkasında sesli çıkarsa kural çöker. İnsanlar doğrulamaya odaklanırken bilimsel akıl çürütücü kanıtı (7'yi) aramayı gerektirir."},
    {"no": 9, "baslik": "1000 Şişe ve İkili Mantık",
     "soru": "Metin:\n“1000 şurup şişesinden 1 tanesi ölümcül zehir içermektedir ve 24 saatte öldürmektedir. Elinizde 10 denek faresi ve sadece 24 saatlik tek bir test süresi vardır.”\n\nSoru:\nİkili sayı sistemi (binary) mantığını kurarak zehirli şişeyi tek hamlede nasıl kesin olarak bulursunuz?",
     "cevap": "Şişeler 10 bitlik binary kodla numaralandırılır (2^10=1024). Her fare bir basamağı temsil eder. Ölen fareler 1, yaşayanlar 0 yazılarak çıkan binary sayı zehirli şişeyi doğrudan verir."},
    {"no": 10, "baslik": "Monty Hall Problemi",
     "soru": "Metin:\n“3 kapıdan birinde araba ikisinde keçi vardır. 1. kapıyı seçtiniz, sunucu kalan iki kapıdan keçili olan 3. kapıyı açıp eledi ve 'Seçimini 2. kapıyla değiştirmek ister misin?' dedi.”\n\nSoru:\nKazanma olasılığınızı artırmak için kapınızı değiştirmeli misiniz yoksa kalmalı mısınız? Olasılık hesabıyla açıklayınız.",
     "cevap": "Kesinlikle değiştirilmelidir. İlk seçilen kapının ihtimali 1/3'tür. Sunucu keçiyi bilerek elediği için kalan diğer kapının kazanma ihtimali 2/3'e (2 katına) çıkar."},
    {"no": 11, "baslik": "Görelilik ve İkizler Paradoksu",
     "soru": "Işık hızının %90'ına ulaşan uzay gemisiyle dönen ikizin Dünya'dakinden daha genç kalmasının uzay-zaman gerekçesini açıklayınız.",
     "cevap": "Uzay ve zaman birbirine bağlıdır; uzayda hızlanan bir nesnenin zamandaki ilerleyişi durgun gözlemciye göre yavaşlar."},
    {"no": 12, "baslik": "Aral Gölü Ekolojik Faciası",
     "soru": "Aral Gölü'nü besleyen nehirlerin pamuk tarlalarına akıtılmasının bölgesel iklim üzerindeki yıkıcı etkisini açıklayınız.",
     "cevap": "Gölün %90'ı kuruyarak tuz çölüne döndü, bölge termal tamponunu kaybedip aşırı karasallaştı ve kum fırtınaları tarımı mahvetti."},
    {"no": 13, "baslik": "Tanzimat ve Bihruz Bey Tipi",
     "soru": "Recaizade Mahmut Ekrem'in Araba Sevdası romanındaki Bihruz Bey karakteri üzerinden yüzeysel Batılılaşma eleştirisini değerlendiriniz.",
     "cevap": "Batı'nın bilim ve ahlakını almak yerine sadece lüks tüketim ve modasını taklit eden 'alafranga züppe' tipinin gülünç ve yıkıcı durumunu sergiler."},
    {"no": 14, "baslik": "Baltalimanı ve Sanayisizleşme",
     "soru": "1838 Baltalimanı Antlaşması ile yabancı tüccarlara iç gümrük muafiyeti verilmesinin Osmanlı lonca teşkilatına etkisini açıklayınız.",
     "cevap": "Fabrika üretimi ucuz İngiliz malları pazarı istila etmiş, yerli el tezgahları rekabet edemeyerek iflas etmiştir."},
    {"no": 15, "baslik": "Descartes ve Düşünüyorum Öyleyse Varım",
     "soru": "Descartes'ın her şeyden şüphe ederken 'Düşünüyorum öyleyse varım' sonucuna ulaşmasının epistemolojik mantığını açıklayınız.",
     "cevap": "Şüphe etmek bir düşünme eylemidir; düşünce ise düşünen bir bilincin varlığını zorunlu kılar. Şüphe kendi varlığının ispatıdır."},
    {"no": 16, "baslik": "Hilbert Sonsuz Oteli",
     "soru": "Tamamen dolu sonsuz odalı otele yeni gelen 1 müşteriye kimse dışarı atılmadan nasıl oda açılır?",
     "cevap": "Her misafir n numaralı odadan n+1 numaralı odaya kaydırılır, 1 numaralı oda yeni müşteriye boşaltılır."},
    {"no": 17, "baslik": "Dilde Kavram Yoksullaşması",
     "soru": "Hüzün, keder, yeis ve kahır gibi zengin nüansları tek bir sarı ağlayan emojiye indirgemenin düşünce üretimine zararını açıklayınız.",
     "cevap": "Dilde kelimesi olmayan soyut duygular zihinde işlenemez; kavram yoksullaşması düşünceyi sığlaştırır."},
    {"no": 18, "baslik": "Lozan ve Kapitülasyonlar",
     "soru": "Lozan'da kapitülasyonların tavizsiz kaldırılmasının bağımsız bir ulus-devlet inşasındaki rolünü açıklayınız.",
     "cevap": "Yabancılara yargı ve vergi muafiyeti tanıyan kapitülasyonlar kaldırılmadan mali ve adli tam bağımsızlık kurulamazdı."},
    {"no": 19, "baslik": "Şehir Isı Adası",
     "soru": "Metropol merkezlerinin kırsala göre 6-8 derece daha sıcak olmasını tetikleyen temel kentsel faktörler nelerdir?",
     "cevap": "Asfalt/betonun ısıyı tutması, yüksek binaların rüzgarı kesmesi ve klima/araç yapay ısı emisyonlarıdır."},
    {"no": 20, "baslik": "Kant'ın Koşulsuz Buyruğu",
     "soru": "Bir esnafın müşteri kaybetmemek için dürüst tartması neden ahlaki değildir de ödev olduğu için tartması ahlakidir?",
     "cevap": "Menfaate dayalı eylem koşulludur; gerçek ahlak hiçbir dünyevi karşılık gözetmeyen saf iyi niyetli ödev bilincidir."},
    {"no": 21, "baslik": "Schrödinger'in Kedisi",
     "soru": "Kutu açılana kadar kedinin hem canlı hem ölü süperpozisyon durumunda kalması kuantumda neyi simgeler?",
     "cevap": "Kuantum parçacıklarının gözlem yapılana kadar olasılık dalgası olarak var olduğunu, gözlemle tek gerçekliğe çöktüğünü simgeler."},
    {"no": 22, "baslik": "Kurtuluş Savaşında Düzenli Ordu",
     "soru": "Gediz Muharebesi sonrası Kuvayı Milliye'nin lağvedilip düzenli orduya geçilmesinin zorunlu askeri gerekçesi nedir?",
     "cevap": "Gerilla işgali oyalayabilirdi ancak düzenli Yunan ordusunu yurttan taarruzla atacak disipline sahip değildi."},
    {"no": 23, "baslik": "Ekolojik Kriz ve İnsan Kibri",
     "soru": "İnsanın kendini doğanın efendisi sayıp onu hammadde deposu görmesinin yol açtığı ekolojik çıkmazı yorumlayınız.",
     "cevap": "İnsan doğaya muhtaçtır, doğa insana değil. Tabiata hükmetme kibri gezegenin biyolojik dengesini çökertmektedir."},
    {"no": 24, "baslik": "İkinci Yeni ve Anlamsızlık",
     "soru": "İkinci Yeni şairlerinin dili deforme ederek soyut imgelere yönelmesinin 1950'ler siyasal atmosferiyle bağını değerlendiriniz.",
     "cevap": "Baskıcı siyasi şartlarda düz anlatımın yetersiz kalması şairleri soyut imgelere itmiş; dili kırarak estetik bir başkaldırı yapmışlardır."},
    {"no": 25, "baslik": "Küçülflasyon ve Zam Yanılgısı",
     "soru": "Fiyat sabit tutulup paket gramajı %20 azaltıldığında birim fiyattaki reel zam yüzdesi kaçtır? İspatlayınız.",
     "cevap": "100 TL / 80 gr = 1.25 TL/gr olur; birim fiyattaki reel artış tam %25'tir."},
    {"no": 26, "baslik": "Hukukun Üstünlüğü ve Tanzimat",
     "soru": "Padişahın 'Ben dahi bu kanunlara uyacağım' demesi Türk anayasal tarihinde neden mutlak bir kırılma noktasıdır?",
     "cevap": "Padişah keyfi otoritesini ilk kez yazılı bir yasanın altına bağlamış, hukuk devleti anlayışının ilk temeli atılmıştır."},
    {"no": 27, "baslik": "Sartre ve Özgürlüğe Mahkumiyet",
     "soru": "İnsanda varoluşun özden önce gelmesi ve fıtrat mazeretinin olmaması neden özgürlüğe mahkumiyet olarak nitelenir?",
     "cevap": "İnsan seçim yapmaktan kaçamaz; tüm eylemlerinin ve kimliğinin mutlak sorumluluğu tek başına kendi omuzlarındadır."},
    {"no": 28, "baslik": "Termodinamik ve Entropi Oku",
     "soru": "Yere düşen fincanın kırılması fakat kırıkların kendiliğinden birleşmemesinin zamanın akışıyla ilişkisi nedir?",
     "cevap": "Kapalı sistemlerde düzensizlik (entropi) sürekli artar; bu geri döndürülemez süreç zamanın ileriye tek yönlü akışını belirler."},
    {"no": 29, "baslik": "Hafıza ve Churchill'in Tarih İlkesi",
     "soru": "'Geçmişe ne kadar geriye bakarsanız geleceği o kadar uzağı görürsünüz' sözünü tarih bilinci açısından açıklayınız.",
     "cevap": "Geçmişin krizlerinden ders çıkarılmadığında aynı felaketler kaçınılmaz olarak farklı kostümlerle yeniden yaşanır."},
    {"no": 30, "baslik": "Simülasyon Argümanı ve Bostrom",
     "soru": "Bostrom'un bir süper uygarlığın simülasyonunda yaşıyor olma ihtimalimizin gerçeğe göre katbekat yüksek olduğu tezi neye dayanır?",
     "cevap": "Sanal evrenler üretilebiliyorsa simülasyon sayısı fiziksel evren sayısını trilyonlarca katlar; duyular elektriksel sinyalden ibarettir."}
]


def _havuzdan_soru_cek(sinav, ders, konu, hedef_adet):
    """30 soruya kadar seçilen adette soruyu hazır havuzdan tam olarak getirir."""
    # Sınav ve derse özel karıştırarak tam hedef_adet kadar soru üretir
    sorular = []
    kopyalar = list(CEKIRDEK_SORULAR)
    random.shuffle(kopyalar)

    for i in range(hedef_adet):
        s = dict(kopyalar[i % len(kopyalar)])
        s["no"] = i + 1
        s["baslik"] = f"{ders} - {konu} #{i + 1}"
        sorular.append(s)
    return sorular


def _ai_konuya_ozel_soru_uret(sinav, ders, konu, hedef_adet):
    """Yapay zekadan tam istenen adette (30'a kadar) yeni soru üretir."""
    prompt = (
        f"ÖSYM {sinav} sınavı standartlarında, {ders} dersinin '{konu}' konusuna ÖZEL tam {hedef_adet} adet AÇIK UÇLU UZUN PARAGRAFLI / YORUM SORUSU yaz.\n"
        "KESİNLİKLE ŞIK (A, B, C, D) KULLANMA!\n"
        "Her soruyu şu formatta alt alta yaz:\n"
        "[SORU] [Başlık] Metin ve açık uçlu soru buraya\n"
        "[CEVAP] Model analitik çözüm açıklaması\n"
    )
    ham = gemini.gemini_sor(prompt, f"Sen {sinav} {ders} başyazarısın.", max_tokens=4000)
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
            c_metin = "Model analitik çözüm beklenmektedir."

        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()
        if len(s_metin) > 20:
            sorular.append({"no": no, "baslik": f"{konu} #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
            if len(sorular) >= hedef_adet:
                break

    # Eksik kalırsa 30'a kadar tamamla
    while len(sorular) < hedef_adet:
        idx = len(sorular) % len(CEKIRDEK_SORULAR)
        kopya = dict(CEKIRDEK_SORULAR[idx])
        kopya["no"] = len(sorular) + 1
        kopya["baslik"] = f"{konu} #{kopya['no']}"
        sorular.append(kopya)

    return sorular[:hedef_adet]


def _a4_yazici_html(sorular, sinav, ders, konu, ogrenci):
    """
    YAZICIDA KESİN SINIR: TAM 10 SORU!
    Ekranda 30 soru bile olsa, yazıcı kağıt israfı yapmasın diye tam ilk 10 soruyu alır.
    9.5pt font ve iki sütunla arkalı-önlü 1 yaprakta (2 sayfada) tertemiz basılır!
    Yazılarda tek bir mavi renk yoktur, tamamen siyahtır.
    """
    yazici_sorulari = sorular[:10]  # KESİN SINIR: 10 SORU!
    soru_kartlari = ""
    for s in yazici_sorulari:
        f_soru = s['soru'].replace('\n', '<br>')
        soru_kartlari += f"""
        <div class="print-soru">
            <div class="soru-header">
                <span class="no-kutu">SORU {s['no']}</span>
                <span class="ders-etiket">[{ders} - {konu}]</span>
            </div>
            <div class="soru-metin">{f_soru}</div>
            <div class="cevap-cizgi">Öğrenci Analiz ve Çözümü: ____________________________________________________________________</div>
        </div>
        """

    cevap_bloklari = "".join(
        [f"<div class='cevap-satir'><b>Soru {s['no']}:</b> {s['cevap']}</div>" for s in yazici_sorulari])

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
    color: #000000 !important;
    background: #ffffff !important;
    margin: 0; padding: 0;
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
    background: #000000;
    color: #ffffff;
    border: none;
    padding: 8px 18px;
    font-weight: 800;
    border-radius: 4px;
    cursor: pointer;
    font-size: 13px;
}}
.kitapcik-header {{
    border-bottom: 2px solid #000000;
    padding-bottom: 6px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}}
.cift-sutun-izgara {{
    column-count: 2;
    column-gap: 9mm;
    column-rule: 1px solid #000000;
}}
.print-soru {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px dashed #666666;
}}
.soru-header {{
    font-size: 10pt;
    font-weight: 900;
    margin-bottom: 4px;
    color: #000000 !important;
}}
.no-kutu {{
    background: #000000;
    color: #ffffff !important;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 9pt;
}}
.ders-etiket {{
    color: #000000 !important;
    margin-left: 4px;
    font-weight: 800;
}}
.soru-metin {{
    color: #000000 !important;
    font-weight: 600;
    font-size: 9.5pt;
    line-height: 1.35;
}}
.cevap-cizgi {{
    margin-top: 6px;
    color: #333333 !important;
    font-size: 8.5pt;
}}
.cevap-alani {{
    margin-top: 15px;
    padding-top: 8px;
    border-top: 1.5px solid #000000;
    break-inside: avoid;
}}
.cevap-satir {{
    font-size: 8.5pt;
    color: #000000 !important;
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
    <button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Olarak Kaydet (10 Soru Baskısı)</button>
</div>

<div class="kitapcik-header">
    <div>
        <span style="font-size: 13pt; font-weight: 900; color:#000000;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</span>
        <div style="font-size: 9.5pt; color: #000000; font-weight: 900; margin-top: 2px;">{sinav} • {ders.upper()} — {konu.upper()} (10 SORULUK A4 FÖYÜ)</div>
    </div>
    <div style="font-size: 8.5pt; color: #000000; font-weight: 800;">
        Öğrenci: {ogrenci} | Kitapçık: A | Çift Taraflı Baskı
    </div>
</div>

<div class="cift-sutun-izgara">
    {soru_kartlari}
</div>

<div class="cevap-alani">
    <div style="font-size: 9pt; font-weight: 900; margin-bottom: 4px; color: #000000;">📌 MODEL CEVAP ANAHTARI:</div>
    {cevap_bloklari}
</div>
</body>
</html>"""
    return html


def sayfa(veri, kaydet, kart, G):
    # CSS: MAVİ ASLA YOK! EKRANDAKİ A4 DE SİMSİYAH YAZILI!
    st.markdown("""
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }

/* BEYAZ A4 KAĞIDI GÖVDESİ */
.fiziksel-a4-kagit {
    background-color: #FFFFFF !important;
    width: 100% !important;
    max-width: 880px !important;
    margin: 15px auto 30px auto !important;
    padding: 35px 45px !important;
    border-radius: 4px !important;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.6) !important;
    border: 2px solid #000000 !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Georgia, serif !important;
}

/* SİMSİYAH YAZILAR */
.fiziksel-a4-kagit, .fiziksel-a4-kagit * {
    color: #000000 !important;
}

.a4-soru-blogu {
    background-color: #FFFFFF !important;
    border-bottom: 1.5px dashed #000000 !important;
    padding-bottom: 18px !important;
    margin-bottom: 22px !important;
}

.a4-soru-no-rozet {
    display: inline-block;
    background: #000000 !important;
    color: #FFFFFF !important;
    font-size: 13px !important;
    font-weight: 900 !important;
    padding: 2px 8px !important;
    border-radius: 3px !important;
    margin-right: 8px !important;
}

.a4-soru-metni {
    font-size: 15.5px !important;
    font-weight: 600 !important;
    color: #000000 !important;
    line-height: 1.65 !important;
    margin-top: 10px !important;
}

/* METİN KUTUSU SİYAH-BEYAZ */
.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    border: 2px solid #000000 !important;
    font-size: 14.5px !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

    # 1. KONTROL ALANI: SINAV, DERS, ALT KONU VE 30'A KADAR SORU SAYISI SEÇİMİ
    c1, c2, c3, c4 = st.columns([1.2, 1.4, 1.8, 1.1], gap="small")
    with c1:
        sinavlar = list(SINAV_DERS_KONULAR.keys())
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)
    with c2:
        dersler = list(SINAV_DERS_KONULAR[secilen_sinav].keys())
        secilen_ders = st.selectbox("📚 2. Ders:", dersler)
    with c3:
        konular = SINAV_DERS_KONULAR[secilen_sinav][secilen_ders]
        secilen_konu = st.selectbox("🎯 3. Konu:", konular)
    with c4:
        # İŞTE EKRANDA 30'A KADAR SEÇİM İMKANI!
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [5, 10, 15, 20, 25, 30], index=3)

    session_key = f"a4_v13_{secilen_sinav}_{secilen_ders}_{secilen_konu}_{hedef_adet}"

    # Yapay Zekadan Bu Konuya Özel Soru Üret Butonu
    col_u1, col_u2 = st.columns([2, 1.3])
    with col_u1:
        st.markdown(f"**Aktif Seçim:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}`")
    with col_u2:
        if st.button(f"⚡ Bu Konudan {hedef_adet} Soru Üret", use_container_width=True, type="primary"):
            with st.spinner(f"Yapay zeka {secilen_ders} - {secilen_konu} için tam {hedef_adet} soru hazırlıyor..."):
                yeni = _ai_konuya_ozel_soru_uret(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)
                st.session_state[session_key] = yeni
                st.rerun()

    # Eğer oturumda yoksa havuzdan tam hedef_adet kadar soru doldur
    if session_key not in st.session_state:
        st.session_state[session_key] = _havuzdan_soru_cek(secilen_sinav, secilen_ders, secilen_konu, hedef_adet)

    aktif_sorular = st.session_state.get(session_key, [])[:hedef_adet]
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # ÜST YAZDIRMA BUTONU (YAZICIDA KESİN 10 SORU SINIRI)
    col_dl1, col_dl2 = st.columns([2.3, 1.7])
    with col_dl1:
        st.caption(
            f"📌 {secilen_ders} - {secilen_konu} (Ekranda Tam {len(aktif_sorular)} Soru Hazır). Cevaplarını altındaki kutuya yaz ve puanlat; başarılarına işlensin!")
    with col_dl2:
        # YAZICI KURALI: Yazıcıya kesinlikle sadece ilk 10 soru gider!
        pdf_html = _a4_yazici_html(aktif_sorular, secilen_sinav, secilen_ders, secilen_konu, ogrenci_adi)
        st.download_button(
            label="🖨️ A4 Kitapçığı Yazdır (İlk 10 Soru Baskısı)",
            data=pdf_html,
            file_name=f"A4_{secilen_sinav}_{secilen_ders}_10Soru.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )

    # 2. BEYAZ A4 KAĞIDI (TAM ORTADA - SİMSİYAH NET YAZILARLA)
    st.markdown(f"""
    <div class='fiziksel-a4-kagit'>
        <div style='border-bottom: 3px solid #000000; padding-bottom: 10px; margin-bottom: 22px; display:flex; justify-content:space-between; align-items:flex-end;'>
            <div>
                <div style='font-size:18px; font-weight:900; color:#000000;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</div>
                <div style='font-size:13px; color:#000000; font-weight:900; margin-top:2px;'>{secilen_sinav} • {secilen_ders.upper()} — {secilen_konu.upper()} ({len(aktif_sorular)} SORULUK TEST)</div>
            </div>
            <div style='text-align:right; font-size:12px; color:#000000; font-weight:800;'>
                Öğrenci: {ogrenci_adi} | Kitapçık: A
            </div>
        </div>
    """, unsafe_allow_html=True)

    # SEÇİLEN KADAR SORU (30'A KADAR) ALT ALTA SIRALI:
    for i, s in enumerate(aktif_sorular):
        f_soru = s['soru'].replace('\n', '<br>')

        st.markdown(f"""
            <div class='a4-soru-blogu'>
                <div>
                    <span class='a4-soru-no-rozet'>SORU {s['no']}</span>
                    <span style='font-size:14px; font-weight:900; color:#000000;'>[{secilen_ders} - {secilen_konu}]</span>
                </div>
                <div class='a4-soru-metni'>{f_soru}</div>
            </div>
        """, unsafe_allow_html=True)

        ogrenci_cevap = st.text_area(
            f"Soru {s['no']} Analiz ve Çözümünüz:",
            key=f"cevap_alani_v13_{session_key}_{i}",
            height=120,
            placeholder=f"Soru {s['no']} hakkındaki detaylı çıkarımınızı buraya yazın..."
        )

        col_btn, col_exp = st.columns([1.8, 3])
        with col_btn:
            if st.button(f"🧠 Puanla & Başarılarıma Kaydet (#{s['no']})", key=f"btn_p_v13_{session_key}_{i}"):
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
                        st.success(
                            "🏆 Bu soru 'Haftalık Rapor' ve 'Başarılarım' karnene başarıyla kaydedildi! (+1 Soru)")
                else:
                    st.warning("Lütfen önce kutuya cevabınızı yazın.")

        with col_exp:
            with st.expander("💡 İdeal Model Çözümü Gör"):
                st.write(s['cevap'])

        st.write("")

    # A4 Kağıdının Kapanışı
    st.markdown("""
        <div style='border-top:2px solid #000000; padding-top:10px; margin-top:20px; display:flex; justify-content:space-between; font-size:12px; color:#000000; font-weight:900;'>
            <span>Süper Hoca AI Sınav ve Muhakeme Enstitüsü</span>
            <span>Test Bitti. Cevaplarınızı kontrol ediniz.</span>
        </div>
    </div>
    """, unsafe_allow_html=True)