```python
# -*- coding: utf-8 -*-
import os, json, re, datetime, time, random
import streamlit as st
import gemini

# --- TÜM SINAVLAR VE MÜFREDATIN TÜM ALT KONULARI ---
SINAV_DERS_KONULAR = {
    "YKS-TYT": {
        "Türkçe & Paragraf": ["Paragrafta Anlam & Ana Fikir", "Cümlede Anlam & Çıkarım", "Anlatım Teknikleri",
                              "Metin Yorumlama"],
        "Matematik & Mantık": ["Sayı & Kesir Problemleri", "Yüzde & Kâr-Zarar", "Grafik & Tablo Yorumlama",
                               "Sayısal Mantık"],
        "Tarih": ["İlk Türk Devletleri", "Osmanlı Kuruluş & Teşkilat", "Kurtuluş Savaşı & İnkılaplar"],
        "Coğrafya": ["İklim Bilgisi & Değişim", "Türkiye'nin Doğal Yapısı", "Afetler & Nüfus"],
        "Felsefe": ["Bilgi Felsefesi", "Ahlak Felsefesi (Etik)", "Varlık ve Siyaset Felsefesi"],
        "Fizik": ["Kuvvet ve Newton Yasaları", "İş ve Enerji", "Isı ve Sıcaklık", "Optik ve Dalgalar"]
    },
    "YKS-AYT": {
        "Edebiyat": ["Divan Şiiri & Mazmunlar", "Tanzimat Romanı & Batılılaşma", "Cumhuriyet Dönemi Romanı"],
        "Matematik (AYT)": ["Fonksiyonlar ve Parabol", "Türev ve Uygulamaları", "İntegral ve Alan"],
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
        "Sayısal Mantık": ["Sayısal Akıl Yürütme ve Örüntüler", "Oyun Teorisi & Optimizasyon"]
    }
}

# --- HER DERS İÇİN SAYFAYI DOLU DOLU DOLDURAN 10 DERİN SORU HAVUZU ---
BRANS_HAVUZLARI = {
    "Türkçe & Paragraf": [
        {"no": 1,
         "soru": "Metin: Geleneksel çağda unutmak zihnin bir kusuru değil, insanı geçmişin yükünden kurtaran biyolojik bir arınma kalkanıydı. İnsan unutabildiği için affeder, yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucularıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız üzerimize kazınıyor. 'Unutulma hakkı' talebi insanın geçmişin dijital prangalarından kurtarma arzusudur.\n\nSoru: Yazarın unutmaya yüklediği psikolojik işlevi dijital belleğin dayatmasıyla karşılaştırarak yorumlayınız.",
         "cevap": "Unutmak insan ruhunun kendini yenilemesi için zorunludur. Dijital bellek insanı geçmiş hatalarıyla ebediyen yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır."},
        {"no": 2,
         "soru": "Metin: Birkaç dakikalık videoya tahammül edemeyen modern dikkat erozyonu derin tefekkürü yok etmektedir. Sanat ve felsefe durup beklemeyi şart koşarken hız kültürü bilgelik yerine yüzeysel enformasyon kırıntılarını koymaktadır. Hızın kutsandığı yerde tefekkür körelir, geriye yalnızca anlık tüketilen görseller kalır.\n\nSoru: Hız kültürünün bireyin düşünme derinliği ve sanat kavrayışı üzerindeki tahribatını açıklayınız.",
         "cevap": "Hız yüzeyselliği besler ve derinleşmeyi engeller. Sanat ve felsefe sabır ister; her şeyi hızlıca tüketmeye alışan zihin hakiki bilgelik ve estetik deneyimden yoksun kalır."},
        {"no": 3,
         "soru": "Metin: Geleneksel mahalle insani ölçekte dayanışma üretirken gökyüzünü yırtan beton kuleler bireyi cam kafeslere hapsetti. Asansörde yanındakiyle göz teması kurmaktan çekinen modern insan, bloklar yükseldikçe yalnızlaşmaktadır. 'Mekan mimari bir ahlaktır' sözü mekanın ruhu kurduğunu söyler.\n\nSoru: 'Mekan mimari bir ahlaktır' sözüyle vurgulanan temel ilişkiyi mekan ve insan psikolojisi üzerinden değerlendiriniz.",
         "cevap": "Fiziki mekanın tasarımı bireyin sosyalleşme, empati kurma ve yalnızlaşma biçimini doğrudan belirler."},
        {"no": 4,
         "soru": "Metin: George Orwell'ın 1984'teki Yenisöylem dili kelimeleri yok ederek muhalif düşünceyi imkansızlaştırıyordu. Günümüzde de emojilerle benzer bir yoksullaşma yaşanmaktadır. Hüzün, keder, yeis ve kahır arasındaki muhteşem nüansları tek bir sarı ağlayan emojiye indirgemek zihni daraltır.\n\nSoru: Dildeki kavram yoksullaşmasının düşünce üretme kapasitesini köreltmesini açıklayınız.",
         "cevap": "Dilde kelimesi olmayan soyut duygular zihinde işlenemez; kavram yoksullaşması düşünceyi sığlaştırır."},
        {"no": 5,
         "soru": "Metin: Bir algoritma Rembrandt üslubunda kusursuz bir portre çizebilir ama ona sanat eseri denemez. Sanatı değerli kılan tablonun kusursuzluğu değil, sanatçının tuvale akıttığı varoluşsal sancı, ölüm korkusu ve acılardır. Algoritma yalnızca pikselleri ve frekansları dizer.\n\nSoru: Sanatı teknik mükemmellikten ayıran asıl insani unsuru metinden hareketle açıklayınız.",
         "cevap": "Sanatçının varoluşsal sancısı, acıları ve bilincidir; makinede acı ve ölüm kaygısı yoktur."},
        {"no": 6,
         "soru": "Metin: Fromm'un 'Sahip Olmak' ile 'Olmak' ayrımında, sürekli eşya satın alarak içsel boşluğu kapatmaya çalışan insan bir yanılsama yaşar. Satın alınan nesne tüketildiği anda büyü bozulur; çünkü insan sahip olduklarıyla değil, sevebilme ve üretebilme kapasitesiyle insanlaşır.\n\nSoru: Modern insanın tüketim bağımlılığı ile içsel boşluğu arasındaki çelişkiyi açıklayınız.",
         "cevap": "Kimliğin satın alınan nesnelerle tamamlanacağını sanması; oysa gerçek doyum insanın kendi özünü üretmesindedir."},
        {"no": 7,
         "soru": "Metin: Bir ağaca tırmanma yarışına maymunla balığı aynı anda sokan eğitim sistemi balığa hayat boyu aptal olduğunu hissettirir. Sanayi Devrimi'nin fabrika modeline dayalı tek tip müfredat, özgün zekaları tek bir çoktan seçmeli kalıba dökmeye çalışmaktadır.\n\nSoru: Yazarın getirdiği eğitim eleştirisini bireysel yeteneklerin köreltilmesi açısından açıklayınız.",
         "cevap": "Balık hayatı boyunca aptal olduğuna inanır; tek tip standart sınav bireysel dehaları köreltir."},
        {"no": 8,
         "soru": "Metin: Popper'a göre bir teoriyi bilimsel kılan doğrulanabilir olması değil çürütülebilir (yanlışlanabilir) olmasıdır. Bilim insanı hipotezine aşık olmaz, açıklarını arar. Newton fiziğinden sonra Einstein'ın yeni paradigma kurması bilimin şüpheyle nefes alması sayesindedir.\n\nSoru: Yanılabilme cesareti ve şüphenin dogmatizmi yıkmadaki rolünü değerlendiriniz.",
         "cevap": "Hiçbir bilgiyi mutlak tabulaştırmaz, sürekli şüphe ve test ile yeni doğrulara kapı aralar."},
        {"no": 9,
         "soru": "Metin: İnsanın kendini doğanın efendisi sayıp onu sınırsız bir hammadde deposu görmesi gezegeni iklim krizine sürükledi. Doğanın insana ihtiyacı yoktur ama insanın bir yudum su için doğaya mutlak bağımlılığı vardır. Tabiatla uyum kurulmadıkça felaket kaçınılmazdır.\n\nSoru: İnsanmerkezci doğa kibrinin yarattığı ekolojik çıkmazı yazarın tezi üzerinden yorumlayınız.",
         "cevap": "İnsanın doğadan bağımsız olduğu zannı; oysa insan doğaya muhtaçtır, doğa insana değil."},
        {"no": 10,
         "soru": "Metin: Tarih ölmüş kralların savaşlarını ezberlemek değildir; kriz anlarında insan doğasının verdiği tepkilerin laboratuvarıdır. Churchill'in dediği gibi: 'Geçmişe ne kadar geriye bakarsanız, geleceği o kadar uzağı görürsünüz.' Geçmişini bilmeyen millet hafızasını kaybetmiş insandır.\n\nSoru: Tarih bilincinin bir toplumun geleceğini inşa etmesindeki işlevini değerlendiriniz.",
         "cevap": "Geçmişin krizlerinden ders çıkarılmadığında aynı felaketler kaçınılmaz olarak tekrar yaşanır."}
    ],
    "Tarih": [
        {"no": 1,
         "soru": "Metin: 22 Haziran 1919 Amasya Genelgesi'nin 'Vatanın bütünlüğü tehlikededir. İstanbul Hükümeti görevini yapamamaktadır. Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddeleri, Osmanlı monarşisine karşı verilmiş açık bir meşruiyet başkaldırısıdır.\n\nSoru: Amasya Genelgesi'nin egemenliği saraydan halka devreden bir ihtilal çağrısı olmasını tahlil ediniz.",
         "cevap": "Egemenliğin kaynağını saraydan alıp halkın iradesine bağlayarak cumhuriyetin meşruiyet temelini atmıştır."},
        {"no": 2,
         "soru": "Metin: 1838 Baltalimanı Antlaşması ile yabancı tüccarlara iç gümrük muafiyeti tanınmış, ihracat yasakları kaldırılmıştır. Buharlı makinelerle üretilen ucuz İngiliz malları pazarı istila ederken ağır vergiler ödeyen yerli lonca esnafı rekabet edemeyerek iflas etmiştir.\n\nSoru: Baltalimanı Antlaşması'nın Osmanlı'yı Batı'nın açık pazarı ve hammadde deposu yapmasını değerlendiriniz.",
         "cevap": "Fabrika üretimi ucuz İngiliz malları pazarı istila etmiş, yerli el tezgahları rekabet edemeyerek iflas etmiştir."},
        {"no": 3,
         "soru": "Metin: Ümit Burnu'nun keşfi ve Amerika'nın bulunmasıyla İpek ve Baharat yolları okyanuslara kaydı. Akdeniz limanları ıssızlaşırken Lizbon ve Londra zenginleşti. Osmanlı devleti gümrük gelirlerini canlandırmak için Avrupalılara tek taraflı kapitülasyonlar verdi.\n\nSoru: Ticaret yollarının değişmesinin Osmanlı jeopolitik üstünlüğü ve maliyesi üzerindeki etkisini açıklayınız.",
         "cevap": "Akdeniz transit gümrük gelirleri buharlaşmış, devleti kapitülasyon tavizlerine mahkum etmiştir."},
        {"no": 4,
         "soru": "Metin: Fransız İhtilali'nin milliyetçilik ilkesi çok uluslu Osmanlı'da Balkan Hristiyanları arasında hızla yayıldı. Büyük devletlerin kışkırtmasıyla 1804 Sırp ve 1821 Rum isyanları patlak verdi; eşit vatandaşlık vadeden Osmanlıcılık fikri bu dalgayı durduramadı.\n\nSoru: Milliyetçilik akımının imparatorluk yapısını parçalama sürecini Osmanlıcılık ideolojisinin çöküşüyle değerlendiriniz.",
         "cevap": "Büyük devletlerin kışkırtması ve her milletin kendi bağımsız devletini kurma ideali imparatorluğu parçalamıştır."},
        {"no": 5,
         "soru": "Metin: 1839 Tanzimat Fermanı ile padişah tebaasına can, mal ve namus emniyeti vadetti. En önemlisi padişah 'Ben dahi bu kanunlara uyacağım' diyerek kendi mutlak otoritesini ilk kez yazılı bir yasanın altına bağladı.\n\nSoru: Padişahın yetkilerini kanun gücüyle sınırlandırmasının anayasal düzene geçişteki önemini açıklayınız.",
         "cevap": "Padişah keyfi otoritesini ilk kez yazılı bir yasanın altına bağlamış, hukuk devleti anlayışı doğmuştur."},
        {"no": 6,
         "soru": "Metin: Kavimler Göçü ile merkezi Roma otoritesi çöktü. Güvenliği kalmayan halk yerel şato sahiplerinin ve senyörlerin korumasına sığındı. Toprağını ve hürriyetini beye teslim eden köylülerle Avrupa'da kapalı bir feodalite düzeni kuruldu.\n\nSoru: Merkezi otoritenin yok oluşunun toprağa dayalı feodalite rejimini doğurma mekanizmasını açıklayınız.",
         "cevap": "Can güvenliği karşılığı toprağını teslim eden köylülerle toprağa dayalı feodalite (derebeylik) düzeni kuruldu."},
        {"no": 7,
         "soru": "Metin: Kurtuluş Savaşı'nda Kuvayı Milliye işgali oyalamış ve direniş ruhunu ateşlemiştir. Ancak merkezi emre uymayan çete yapısı, disiplinli Yunan ordusunu yurttan taarruzla atacak güçte değildi. Gediz yenilgisi düzenli orduyu şart kıldı.\n\nSoru: Kuvayı Milliye'den düzenli orduya geçilmesinin askeri ve siyasi zorunluluklarını gerekçelendiriniz.",
         "cevap": "Gerilla işgali oyalayabilirdi ancak düzenli Yunan ordusunu yurttan taarruzla atacak disipline sahip değildi."},
        {"no": 8,
         "soru": "Metin: Lozan görüşmelerinde İsmet İnönü kapitülasyonların koşulsuz kaldırılmasında diretmiş, gerekirse savaşı göze almıştır. Yabancılara kendi mahkemelerinde yargılanma ve vergi muafiyeti tanıyan bu pranga kırılmadan tam bağımsızlık kurulamazdı.\n\nSoru: Kapitülasyonların kaldırılmasının yeni Türkiye Cumhuriyeti'nin tam bağımsızlığı açısından önemini açıklayınız.",
         "cevap": "Yabancılara yargı ve vergi muafiyeti tanıyan kapitülasyonlar bir devletin egemenliğini felç eden en ağır prangaydı."},
        {"no": 9,
         "soru": "Metin: Eski Türklerde hükümdarlık yetkisinin tanrısal olduğuna inanılan Kut anlayışı vardı. Ancak hakan mutlak bir tiran olamazdı; töre kuralları ve boy beylerinin katıldığı Kurultay meclisi kararları hakanın icraatlarını sınırlandırırdı.\n\nSoru: Kut anlayışının sağladığı ilahi meşruiyet ile Töre'nin getirdiği sınırlamalar arasındaki yönetim dengesini açıklayınız.",
         "cevap": "Hakanın keyfi bir tiran olmasını engellemiş, halka ve adalete hesap verme zorunluluğu getirmiştir."},
        {"no": 10,
         "soru": "Metin: Tevhid-i Tedrisat Kanunu öncesi Osmanlı'da medrese, mektep ve yabancı misyoner okulları birbiriyle konuşamayan üç farklı zihniyette nesil yetiştiriyordu. 1924'te tüm okullar MEB'e bağlanarak eğitim tek merkezde birleştirildi.\n\nSoru: Tevhid-i Tedrisat Kanunu'nun toplumdaki kültürel çatışmaları ve zihniyet yarılmasını önlemedeki rolünü açıklayınız.",
         "cevap": "Aynı millet içinde birbiriyle çatışan üç farklı dünya görüşünde nesil yetişmesini engelleyip kültür birliği kurmuştur."}
    ],
    "Matematik & Mantık": [
        {"no": 1,
         "soru": "Metin: 4 şüpheliden sadece biri doğru söylüyor: Ahmet: 'Burak çaldı', Burak: 'Cemal yalan söylüyor', Cemal: 'Ahmet çalmadı', Deniz: 'Burak doğru söylüyor'. Dedektif bu ifadelerden yalnızca birinin doğru olduğunu bilmektedir.\n\nSoru: İfadelerin doğruluk ve yanlışlık durumlarını test ederek hırsızın kim olduğunu adım adım ispatlayınız.",
         "cevap": "Hırsız AHMET'tir. Burak doğruysa Cemal yalan söyler; Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Diğer tüm ifadeler yalan kuralını sağlar."},
        {"no": 2,
         "soru": "Metin: 1000 şurup şişesinden 1'i zehirlidir ve fareyi 24 saatte öldürmektedir. Elinizde 10 denek faresi ve sadece 24 saatlik tek bir test süresi bulunmaktadır. Şişelerden damlaları karıştırıp farelere içirme hakkınız vardır.\n\nSoru: İkili sayı sistemi (binary) mantığını kurarak zehirli şişeyi tek seferde nasıl kesin bulursunuz?",
         "cevap": "Şişeler 10 bitlik binary kodla numaralandırılır (2^10=1024). Ölen fareler 1, yaşayanlar 0 yazılarak şişe doğrudan bulunur."},
        {"no": 3,
         "soru": "Metin: 3 kapıdan birinde araba ikisinde keçi vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu içinde keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' diye sorar.\n\nSoru: Kazanma olasılığınızı artırmak için kapınızı değiştirmeli misiniz yoksa kalmalı mısınız? Olasılık hesabıyla açıklayınız.",
         "cevap": "Kesinlikle değiştirilmelidir. İlk kapının ihtimali 1/3'tür; sunucunun elemesiyle kalan diğer kapı 2/3 kazanma şansına çıkar."},
        {"no": 4,
         "soru": "Metin: Dört kişi (A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dk) karanlıkta en fazla 2 kişi taşıyan bir asma köprüden tek meşaleyle geçecektir. Hız yavaş olanın hızına bağlıdır ve meşale geri getirilmelidir.\n\nSoru: Dördü en az kaç dakikada karşıya geçebilir? Dakika dakika geçiş planını kurarak zaman optimizasyonunu açıklayınız.",
         "cevap": "17 dakikada. A-B geçer (2), A döner (1), en yavaşlar C-D geçer (10), B döner (2), A-B geçer (2). Toplam 17 dk."},
        {"no": 5,
         "soru": "Metin: Bir üretici ürünün etiket fiyatını değiştirmeden paket gramajını %20 azaltmış, tüketiciler ise fiyata zam gelmediğini düşünmüştür.\n\nSoru: Gramajın %20 azalması durumunda ürünün birim fiyatındaki reel zam oranını matematiksel bağıntıyla ispatlayınız.",
         "cevap": "100 TL / 80 gr = 1.25 TL/gr olur; birim fiyattaki artış tam %25'tir."},
        {"no": 6,
         "soru": "Metin: Sonsuz sayıda odası bulunan ve her odası tamamen dolu olan bir Hilbert Oteli'ne yeni gelen 1 müşteriye hiçbir misafir dışarı atılmadan yer açılmak istenmektedir.\n\nSoru: Otel müdürünün uyguladığı öteleme algoritmasını sonsuz kümelerin alt kümelerine eşlenebilmesi ilkesiyle açıklayınız.",
         "cevap": "Her misafir n numaralı odadan n+1 numaralı odaya kaydırılır, 1 numaralı oda yeni müşteriye boşaltılır."},
        {"no": 7,
         "soru": "Metin: Birbirini gören ancak kendi şapkasını göremeyen 3 bilgeye 3 kırmızı ve 2 mavi şapka arasından şapka takılır. 1. ve 2. bilge sırayla rengini bilmediğini söyler.\n\nSoru: 3. bilge diğer iki bilgenin 'bilmiyorum' cevaplarından yola çıkarak kendi rengini nasıl kesinlikle kırmızı bulmuştur?",
         "cevap": "Diğer ikisi mavi olsaydı 1. bilge anlardı; 2. de bilemediğine göre 3. bilge mavi olamaz, kırmızıdır."},
        {"no": 8,
         "soru": "Metin: Masanın üzerinde [E], [K], [4], [7] kartları durmaktadır. Kural: 'Bir kartın bir yüzünde sesli harf varsa diğer yüzünde çift sayı olmalıdır.'\n\nSoru: Bu kuralı test etmek için en az hangi iki kartı çevirmek zorundasınız? Doğrulama yanlılığı açısından açıklayınız.",
         "cevap": "[E] ve [7] kartları. Seslinin arkasında çift aranır, tek sayı olan 7'nin arkasında sesli çıkarsa kural çöker."},
        {"no": 9,
         "soru": "Metin: Biri hep doğrucu biri hep yalancı iki kardeş bir yol ayrımında durmaktadır. Yollardan biri doğru hedefe, diğeri uçuruma gider.\n\nSoru: Kardeşlerden birine sorulacak TEK BİR SORU ile doğru yol nasıl kesin bulunur?",
         "cevap": "'Kardeşine sorsaydım doğru yol hangisi derdi?' sorusu. İkisi de yalan yolu gösterir, tersine gidilir."},
        {"no": 10,
         "soru": "Metin: Biri 7 dakikalık, diğeri 11 dakikalık iki kum saati bulunmaktadır. Bu iki saatle tam 15 dakikalık bir pişirme süresi ölçülmek istenmektedir.\n\nSoru: İki kum saatini kullanarak 15 dakikalık süreyi adım adım nasıl ölçersiniz?",
         "cevap": "İkisi başlar; 7 bittiğinde 11'likte 4 dk kalır (süre başlar). 11 bitince ters çevrilir: 4 + 11 = 15 dk."}
    ],
    "Edebiyat": [
        {"no": 1,
         "soru": "Metin: Divan edebiyatında şair saray çevresinin soyut mazmunlar dünyasında aşkı kutsarken; 1941'de Garip akımı 'nasır ve kundura' gibi unsurları şiire sokarak Süleyman Efendi'nin nasırını başköşeye oturttu.\n\nSoru: Divan şiirinin seçkinci estetiği ile Garip akımının sokak dili arasındaki zihniyet devrimini karşılaştırınız.",
         "cevap": "Divan şiiri biçimsel kurallarla seçkinlere hitap ederken; Garip akımı vezin ve kafiyeyi yıkarak sıradan insanın günlük dertlerini şiirin öznesi yapmıştır."},
        {"no": 2,
         "soru": "Metin: Oğuz Atay'ın Tutunamayanlar romanındaki Selim Işık, Batılı rasyonel ilkeler ile içine doğduğu Doğu toplumunun feodal gerçekliği arasında sıkışmış Türk aydınının aynasıdır.\n\nSoru: Selim Işık karakterinin 'tutunamama' durumunu Doğu-Batı medeniyet çatışması ve yabancılaşma bağlamında tahlil ediniz.",
         "cevap": "Geleneksel bağları kopmuş ancak Batı modernizmini de tam oturtamamış Türk aydınının yaşadığı kimlik bunalımı ve riyakar topluma uyum sağlayamama trajedisidir."},
        {"no": 3,
         "soru": "Metin: Araba Sevdası'ndaki Bihruz Bey, alafranga giyinmeyi ve süslü arabasıyla gezmeyi medeniyet zanneden Tanzimat sonrası yüzeysel Batılılaşmanın en keskin karikatürüdür.\n\nSoru: Bihruz Bey tipi üzerinden Tanzimat yazarlarının biçimsel öykünme ve kültür yozlaşması eleştirisini değerlendiriniz.",
         "cevap": "Batı'nın bilim ve ahlakını almak yerine sadece lüks tüketim ve modasını taklit eden 'alafranga züppe' tipinin gülünç ve yıkıcı durumunu sergiler."},
        {"no": 4,
         "soru": "Metin: Genç Kalemler dergisindeki Yeni Lisan hareketi ağdalı Osmanlıca yerine halkın konuştuğu İstanbul Türkçesini yazı dili yaparak aydın ile halk arasındaki uçurumu kapatmıştır.\n\nSoru: Yeni Lisan hareketinin dilde yaptığı sadeleşme hamlesinin milli kimlik inşasındaki rolünü açıklayınız.",
         "cevap": "Aydın ile halk arasındaki dil kopukluğunu gidererek milli edebiyatın ve ortak ulusal bilincin doğmasını sağlamıştır."},
        {"no": 5,
         "soru": "Metin: İkinci Yeni şairleri dili sentaksından koparmış, kelimeleri akıl dışı soyut imgelerle donatarak 1950'lerin baskıcı atmosferinde içsel çığlıklarını kapalı bir üslupla ifade etmiştir.\n\nSoru: İkinci Yeni'nin dili deforme ederek anlamsal kapalılığa sığınmasının arkasındaki dönemsel gerekçeleri tahlil ediniz.",
         "cevap": "Baskıcı siyasi şartlarda düz anlatımın yetersiz kalması şairleri soyut imgelere itmiş; dili kırarak kurulu düzenin mantığına estetik bir başkaldırı yapmışlardır."},
        {"no": 6,
         "soru": "Metin: Yaşar Kemal'in İnce Memed'inde dağlara çıkan Memed, yalnızca bir eşkıya değil; Toros köylüsünün feodal sömürüye karşı birikmiş kolektif öfkesinin destansı simgesidir.\n\nSoru: İnce Memed romanındaki eşkıyalık temasının sınıfsal bir başkaldırı ve adalet arayışı olmasını yorumlayınız.",
         "cevap": "Eşkıyalık feodal toprak ağalığının yarattığı hukuksuzluğa karşı köylünün yegane çaresidir; Memed ezilen bir halkın hürriyeti ve toprağı için isyan etmiştir."},
        {"no": 7,
         "soru": "Metin: Fuzuli'nin Leyla ile Mecnun mesnevisinde Mecnun'un somut Leyla'yı reddedip içindeki nura sarılması aşkın etten kemikten sıyrılıp mutlak Yaratıcı'ya dönüşümüdür.\n\nSoru: Mecnun'un somut Leyla'yı reddetmesinin tasavvuftaki 'Mecazi aşktan Hakiki aşka geçiş' boyutuyla bağını açıklayınız.",
         "cevap": "Mecnun Leyla'nın fani suretinde Tanrı'nın mutlak güzelliğini görmüş; benliğini yok ederek Yaratan'ın nurunda erimiştir. Sureti aşıp manaya ulaşmıştır."},
        {"no": 8,
         "soru": "Metin: Postmodern romanlarda yazarın araya girerek 'Bu bir romandır, kurgudur' demesi (üstkurmaca), metnin hayatın aynası olduğu klasik gerçekçi yanılsamayı parçalar.\n\nSoru: Üstkurmaca tekniğinin klasik gerçekçiliğin gerçeklik iddiasını nasıl tersyüz ettiğini değerlendiriniz.",
         "cevap": "Gerçekliğin mutlak olduğu inancını yıkar; metnin bir ayna değil, sadece dilden ibaret kurgusal bir oyun olduğunu okura hatırlatır."},
        {"no": 9,
         "soru": "Metin: Servet-i Fünun şairlerinin Yeni Zelanda'ya kaçış hayalleri (Yeşil Yurt tasarısı), baskı ve sansür altında içe kapanan kuşağın melankolisini simgeler.\n\nSoru: Servet-i Fünun şairlerindeki kaçış psikolojisinin edebi temalara yansımasını dönemsel sansürle açıklayınız.",
         "cevap": "Siyasi baskı ve sansür nedeniyle toplumsal meselelerden kopan şairler, içe kapanık ve ağır bir dille düş-gerçek çatışmasını ve karamsarlığı işlemişlerdir."},
        {"no": 10,
         "soru": "Metin: Dede Korkut Kitabı'nda kahramanlar eski göçebe 'Alp' tipinin savaşçılığı ile İslamiyet sonrası 'Gazi' tipinin dini motivasyonunu aynı bedende harmanlar.\n\nSoru: Dede Korkut anlatılarında Alp ile Gazi tipinin kaynaşmasını Türk kültür tarihindeki geçiş dönemi açısından yorumlayınız.",
         "cevap": "Eski Türk savaşçı töresi ile İslami cihat anlayışı kaynaşmış; kahramanların töreye bağlılığı ile dini motivasyonu iç içe geçmiştir."}
    ],
    "Coğrafya": [
        {"no": 1,
         "soru": "Metin: Depremlerde en büyük yıkımlar genellikle fay hattının tam üstünde değil, faydan uzaktaki alüvyal ovalarda gevşek kumlu zeminlerin sıvı gibi davranmasıyla (sıvılaşma) gerçekleşir.\n\nSoru: Zemin sıvılaşması mekanizmasını göz önüne alarak tarım ovalarının imara açılmasının kentsel afet riski açısından sonuçlarını yorumlayınız.",
         "cevap": "Alüvyal araziler sismik dalgaları büyüterek binaların dengesini bozar. Tarım arazilerinin yapılaşmaya açılması afetin şiddetini katlar; binalar sağlam kayalık zeminlere inşa edilmelidir."},
        {"no": 2,
         "soru": "Metin: Aral Gölü'nü besleyen nehirlerin pamuk tarlalarına akıtılmasıyla dünyanın en büyük 4. gölü tuz çölüne dönüştü, yerel iklim sertleşti ve kalkan tuz fırtınaları salgınlara yol açtı.\n\nSoru: Aral Gölü faciasından yola çıkarak hidrolojik döngüye yapılan insan müdahalelerinin bölgesel ekosistem üzerindeki etkisini açıklayınız.",
         "cevap": "Gölün %90'ı kuruyarak dev bir tuz çölüne döndü, bölge termal tamponunu kaybedip aşırı karasallaştı."},
        {"no": 3,
         "soru": "Metin: Asfalt ve beton yüzeylerin ısıyı tutması, yüksek binaların rüzgarı kesmesi metropol merkezlerinde sıcaklığı kırsala göre 6-8 derece artıran 'Isı Adası' etkisini doğurur.\n\nSoru: Büyükşehirlerdeki Isı Adası etkisini oluşturan faktörleri ve bunu kırmak için eko-kentsel tasarım çözümlerini tartışınız.",
         "cevap": "Asfalt/betonun ısıyı tutması, yüksek binaların rüzgarı kesmesi ve klima/araç yapay ısı emisyonlarıdır."},
        {"no": 4,
         "soru": "Metin: Dünya deniz petrol ticaretinin üçte biri Hürmüz Boğazı'ndan geçmektedir; Süveyş ve Malakka gibi darboğazların kapanması küresel tedarik zincirini kilitler.\n\nSoru: Deniz ticaretindeki kritik boğazların stratejik hassasiyetini tek bir güzergahın küresel ekonomiye etkisi üzerinden değerlendiriniz.",
         "cevap": "Tek bir boğazın çatışmayla kapanması küresel petrol tedarik zincirini ve fabrika üretimlerini kilitler."},
        {"no": 5,
         "soru": "Metin: Batı Avrupa'da doğurganlığın düşmesiyle nüfus piramidinin tabanı daralmış, yaşlı nüfus artmıştır. Bu durum üretimde işgücü açığı ve sosyal güvenlik krizini tetikler.\n\nSoru: Nüfusun yaşlanmasının gelişmiş ülkelerin ekonomik büyümesi ve göç politikaları üzerindeki dönüştürücü etkisini analiz ediniz.",
         "cevap": "Vergi ödeyen genç işgücünün erimesi ve artan emekli sağlık harcamalarıyla sosyal güvenliğin batmasıdır."},
        {"no": 6,
         "soru": "Metin: Konya Havzası'nda aşırı mısır sulaması için derin kuyulardan su çekilmesi karstik kireçtaşı boşluklarını boşaltmış, tavanın çökmesiyle dev obruklar açılmıştır.\n\nSoru: İç Anadolu'daki obruk oluşumlarının hidrojeolojik nedenlerini ve kurak havzada yanlış ürün ekiminin felaketini açıklayınız.",
         "cevap": "Karstik yeraltı su boşlukları boşalır; üzerindeki toprağın ağırlığını taşıyamayan tavan aniden çöker."},
        {"no": 7,
         "soru": "Metin: Güneydoğu Asya'da 2 milyar insanın beslenmesi yaz musonlarının getirdiği yağmurlara bağlıdır; musonun sapması doğrudan kıtlık veya sel felaketi doğurur.\n\nSoru: Muson Asyası'nda gıda güvenliğinin mevsimlik bir rüzgar sistemine mutlak bağımlı olmasının kırılganlığını açıklayınız.",
         "cevap": "Musonun gecikmesi açlık ve kuraklığa, aşırı yağması sellere yol açarak doğrudan gıda krizini tetikler."},
        {"no": 8,
         "soru": "Metin: Kıyı otellerinin yerel su ve doğayı tüketmesine dayalı kitle turizmi yerine doğayı bozmayan ve yerel halka kazandıran sürdürülebilir ekoturizm modelleri yükselmektedir.\n\nSoru: Kitle turizminin doğal kaynaklar üzerindeki tahribatını sürdürülebilir ekoturizm ilkeleriyle kıyaslayınız.",
         "cevap": "Ekoturizm doğal dokuyu bozmadan yerel halka doğrudan gelir bırakan sürdürülebilir bir kalkınma sunar."},
        {"no": 9,
         "soru": "Metin: Afrika Sahel kuşağında çöl her yıl güneye ilerlemekte, otlaklarını kaybeden kabileler arasında çatışmalar çıkmakta ve kitleler iklim mültecisi olarak göç etmektedir.\n\nSoru: Çölleşmenin salt bir çevre sorunu olmayıp bölgesel savaşları ve uluslararası göç dalgalarını tetikleyen boyutunu tartışınız.",
         "cevap": "Kaynak kıtlığı etnik kabile savaşlarını tetikler ve milyonlarca insanı iklim mültecisi olarak göçe zorlar."},
        {"no": 10,
         "soru": "Metin: Okyanuslara atılan plastikler mikro parçalara ayrılarak planktonlara, oradan balıklara ve besin zincirinin en tepesindeki insanın tabağına geri dönmektedir.\n\nSoru: Besin zincirinde biyolojik birikim mekanizmasını göz önüne alarak plastik atıkların insan sağlığına geri dönüş döngüsünü açıklayınız.",
         "cevap": "Doğada yok olmayan mikroskobik plastik partikülleri besin zinciriyle insanın sofrasına ve bünyesine geri döner."}
    ],
    "Felsefe": [
        {"no": 1,
         "soru": "Metin: Masada [E], [K], [4], [7] kartları durmaktadır. 'Bir yüzde sesli harf varsa diğer yüzde çift sayı olmalıdır' kuralını doğrulamak için [E] ve [7] kartları çevrilmelidir.\n\nSoru: İnsanların [7] yerine [4] kartına yönelmesini teorileri doğrulamaya odaklanıp çürütmeyi görmezden gelen 'Doğrulama Yanlılığı' açısından yorumlayınız.",
         "cevap": "[E] ve [7] kartları. Seslinin arkasında çift aranır, tek sayı olan 7'nin arkasında sesli çıkarsa kural çöker."},
        {"no": 2,
         "soru": "Metin: Platon'un mağara alegorisinde zincirli mahkumlar duvardaki gölgeleri tek gerçeklik zanneder; dışarı çıkıp güneşi gören kişi geri dönüp uyardığında ise onu delilikle suçlarlar.\n\nSoru: Mağaradaki 'gölgeler' ile günümüz sosyal medya algoritmalarının sunduğu filtrelenmiş yapay yankı odaları arasındaki benzerliği tahlil ediniz.",
         "cevap": "Sosyal medya algoritmalarının sunduğu filtrelenmiş yapay yankı odalarını mutlak gerçeklik zannetmeye tekabül eder."},
        {"no": 3,
         "soru": "Metin: Descartes sarsılmaz bir bilgiye ulaşmak için her şeyden şüphe eder ancak şüphe ettiğinden şüphe edemeyeceğini anlayarak 'Düşünüyorum öyleyse varım' temelini kurar.\n\nSoru: Şüphenin amaç değil kesin bilgiye ulaşmada bir araç olarak kullanılmasının epistemolojik sonucunu açıklayınız.",
         "cevap": "Şüphe etmek bir düşünme eylemidir; düşünce ise düşünen bir bilincin varlığını zorunlu kılar."},
        {"no": 4,
         "soru": "Metin: Kant'a göre esnafın müşteri kaybetmemek için dürüst tartması ticari akıldır ama ahlaki değildir; gerçek ahlak çıkar gözetmeksizin sırf ödev olduğu için doğru davranmaktır.\n\nSoru: Kant'ın niyet-fayda ayrımından yola çıkarak 'Ödev Ahlakı'nda bir davranışın ancak hiçbir şarta bağlanmadığında ahlaki sayılabilmesini tartışınız.",
         "cevap": "Menfaate dayalı eylem koşulludur; gerçek ahlak hiçbir dünyevi karşılık gözetmeyen saf iyi niyetli ödev bilincidir."},
        {"no": 5,
         "soru": "Metin: Sartre'a göre insanda varoluş özden önce gelir; insan önce dünyaya gelir ve seçimleriyle kendi özünü kendi kurar. Mazeret yoktur, insan özgürlüğe mahkumdur.\n\nSoru: 'İnsan özgürlüğe mahkumdur' sözünü bireyin seçimlerinin getirdiği mutlak sorumluluk açısından yorumlayınız.",
         "cevap": "İnsan seçim yapmaktan kaçamaz; tüm eylemlerinin ve kimliğinin mutlak sorumluluğu tek başına kendi omuzlarındadır."},
        {"no": 6,
         "soru": "Metin: Freni patlayan tramvay 5 kişiye doğru gitmektedir; kolu çekip 1 masum insanı öldürmek faydacılık (5>1) ile hak temelli ahlak (masumu öldüremezsin) arasında çatışır.\n\nSoru: Tramvay paradoksu ikilemini kaza anında karar verecek otonom araç algoritmalarına etik kural ekleme sorunu üzerinden değerlendiriniz.",
         "cevap": "Faydacılık toplam can kaybını azaltmayı savunur; hak temelli etik masum bir insanı araç olarak feda etmeyi cinayet sayar."},
        {"no": 7,
         "soru": "Metin: Hobbes'a göre devletin olmadığı doğa durumunda insan insanın kurdudur ve sürekli bir kaos vardır; insanlar can güvenliği için güçlerini Leviathan'a (devlete) devreder.\n\nSoru: Hobbes'un devleti adaletten ziyade bireyi diğer bireylerin şiddetinden koruyan bir güvenlik tekeli olarak görmesini açıklayınız.",
         "cevap": "Herkesin herkesle savaşını bitiren, bireylere can ve mal güvenliği sağlayan tek meşru zor kullanma gücü olmasıdır."},
        {"no": 8,
         "soru": "Metin: Locke zihnin doğuştan bembeyaz boş bir levha (Tabula Rasa) olduğunu ve tüm bilgilerin duyusal deneyimlerle yazıldığını savunarak kanda gelen asalet fikrini yıkar.\n\nSoru: 'Tabula Rasa' teorisinin doğuştan gelen bilgi anlayışını reddederek eğitimin insanı dönüştürme gücüne getirdiği katkıyı açıklayınız.",
         "cevap": "Kanda doğuştan gelen asalet iddiasını yıkmış; bilginin ve karakterin çevre ve eğitimle inşa edildiğini kanıtlamıştır."},
        {"no": 9,
         "soru": "Metin: Nietzsche zayıfların hınç duygusundan doğan boyun eğme ahlakını (köle ahlakı) eleştirir ve insanın dayatılan değerleri aşıp kendi erdemini yaratan Üstinsan olmasını savunur.\n\nSoru: Nietzsche'nin köle ahlakını bir 'hınç ve vasatlık ürünü' olarak görmesini geleneksel tevazu anlayışları ekseninde tartışınız.",
         "cevap": "Köle ahlakı vasatlığı yüceltip yaşam enerjisini köreltir; Üstinsan dayatılan sürü ahlakını aşıp kendi değerini yaratandır."},
        {"no": 10,
         "soru": "Metin: Bostrom simülasyon argümanında gelişmiş uygarlıkların sanal evrenler üretebileceğini ve matematiksel olarak bizim de bir simülasyonda yaşama ihtimalimizin çok yüksek olduğunu savunur.\n\nSoru: Duyuların sadece elektriksel sinyallerden ibaret olmasını göz önüne alarak dış dünyanın gerçekliğini kanıtlama yetersizliğini açıklayınız.",
         "cevap": "Sanal evrenler üretilebiliyorsa simülasyon sayısı fiziksel evren sayısını trilyonlarca katlar; duyular sinyalden ibarettir."}
    ],
    "Fizik": [
        {"no": 1,
         "soru": "Metin: Işık hızına yakın hızda uzay yolculuğu yapan bir ikiz Dünya'ya döndüğünde Dünya'daki kardeşinden biyolojik olarak çok daha genç kalmıştır.\n\nSoru: Einstein'ın özel görelilik teorisinde hızlanan referans sisteminde zamanın yavaşlamasını uzay-zaman dokusu üzerinden açıklayınız.",
         "cevap": "Uzay ve zaman birbirine bağlıdır; uzayda hızlanan bir nesnenin zamandaki ilerleyişi durgun gözlemciye göre yavaşlar."},
        {"no": 2,
         "soru": "Metin: Kapalı kutudaki Schrödinger'in kedisi kutu açılıp ölçüm yapılana kadar hem canlı hem ölü bir süperpozisyon durumundadır.\n\nSoru: Kuantum dünyasındaki süperpozisyon ilkesinin gözlemci etkisiyle tek bir gerçekliğe çökmesini makro dünya ile mikro dünya kıyasıyla değerlendiriniz.",
         "cevap": "Kuantum parçacıklarının gözlem yapılana kadar olasılık dalgası olarak var olduğunu, gözlemle tek gerçekliğe çöktüğünü simgeler."},
        {"no": 3,
         "soru": "Metin: Düşen porselen fincan kırılır ama kırıklar kendiliğinden masaya birleşip dönmez; termodinamiğin ikinci yasasına göre evrende düzensizlik (entropi) sürekli artar.\n\nSoru: Entropi artışı ile evrende zamanın geçmişten geleceğe tek yönlü akışı arasındaki nedensellik bağını açıklayınız.",
         "cevap": "Kapalı sistemlerde düzensizlik (entropi) sürekli artar; bu geri döndürülemez süreç zamanın ileriye tek yönlü akışını belirler."},
        {"no": 4,
         "soru": "Metin: Çift yarık deneyinde elektronlar dalga gibi girişim deseni oluştururken yarıklara dedektör konulduğunda parçacık gibi iki düz çizgi oluşturur.\n\nSoru: Ölçüm eyleminin parçacığın dalga-parçacık ikiliğini değiştirmesini kuantum mekaniğindeki gözlemci etkisi açısından yorumlayınız.",
         "cevap": "Ölçüm eylemi parçacıkla fiziksel etkileşime girer ve dalga fonksiyonunu çökerterek onu tek bir konuma zorlar."},
        {"no": 5,
         "soru": "Metin: Aniden frene basılan otomobilde yolcuların öne fırlamasının sebebi otomobilin durması fakat bedenin mevcut hızını korumak istemesidir (eylemsizlik).\n\nSoru: Eylemsizlik ilkesini açıklayarak emniyet kemerinin bu fizik yasasındaki yıkıcı enerjiyi nasıl sönümlediğini analiz ediniz.",
         "cevap": "Madde mevcut hareket durumunu korumak ister. Araç dursa da beden ilerler; kemer zıt yönde kuvvet uygulayarak darbeyi önler."},
        {"no": 6,
         "soru": "Metin: Bir yıldız kara deliğe çöktüğünde uzay-zamanı öyle büker ki olay ufkundan ışık dahi kaçamaz; içeri düşen nesneler yerçekimi farkıyla spagettileşir.\n\nSoru: Genel görelilikte kütleçekiminin bir kuvvet değil uzay-zaman eğriliği olmasını kara delik olay ufku üzerinden açıklayınız.",
         "cevap": "Kütle uzayı sonsuz eğrilikte büker; uzayın kendisi olay ufkundan içeriye doğru ışık hızından hızlı akar."},
        {"no": 7,
         "soru": "Metin: Uçak kanatlarının üstünün kavisli tasarlanması üstten geçen havayı hızlandırır; Bernoulli ilkesine göre hızı artan havanın basıncı düşer ve kaldırma kuvveti doğar.\n\nSoru: Bernoulli prensibinde hız ve basınç arasındaki ters orantıyı uçakların gökyüzünde havalanabilmesi ekseninde açıklayınız.",
         "cevap": "Kanadın üstünden geçen hava hızlanır ve basıncı düşer; alttaki yüksek basınç uçağı yukarı doğru iter."},
        {"no": 8,
         "soru": "Metin: Havasız bir vakum tüpünde aynı yükseklikten bırakılan çekiç ile kuş tüyü aynı anda yere çarpar; günlük hayattaki gecikme kütleden değil hava direncindendir.\n\nSoru: Serbest düşme hareketinde yerçekimi ivmesinin kütleden bağımsız olmasını hava direncinin sıfırlandığı ortam üzerinden açıklayınız.",
         "cevap": "Yerçekimi ivmesi kütleden bağımsızdır; havanın sürtünme direnci sıfırlandığında tüm cisimler aynı ivmeyle düşer."},
        {"no": 9,
         "soru": "Metin: Dünya'nın sıvı demir çekirdeğinin ürettiği manyetik kalkan (Van Allen kuşakları), ölümcül güneş radyasyonunu saptırarak atmosferin süpürülmesini engeller.\n\nSoru: Dünya'nın iç jeolojik dinamoları ile yüzeydeki biyolojik yaşamın varlığı arasındaki nedensellik bağını manyetik kalkan üzerinden değerlendiriniz.",
         "cevap": "Ölümcül güneş rüzgarlarını ve kozmik radyasyonu saptırarak atmosferin uzaya süpürülmesini engeller."},
        {"no": 10,
         "soru": "Metin: Einstein'ın E=mc² formülüne göre kütle donmuş enerjidir; nükleer füzyonda kaybolan ufacık gramlık kütle farkı ışık hızının karesiyle devasa enerjiye dönüşür.\n\nSoru: Kütlenin doğrudan saf enerjiye dönüşmesini Einstein'ın bağıntısı ve Güneş'in milyarlarca yıldır parlaması üzerinden açıklayınız.",
         "cevap": "Madde yoğunlaşmış enerjidir; ışık hızının karesi (c²) devasa bir çarpan olduğundan gramlık kütle açığı muazzam enerji açığa çıkarır."}
    ]
}


def _ai_konuya_ozel_10_soru_uret(sinav, ders, konu):
    prompt = (
        f"ÖSYM {sinav} standartlarında, {ders} dersinin '{konu}' konusuna ÖZEL tam 10 adet AÇIK UÇLU UZUN PARAGRAFLI / YORUM SORUSU yaz.\n"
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
            sorular.append({"no": no, "soru": s_metin, "cevap": c_metin})
            no += 1
            if len(sorular) >= 10:
                break

    defaultlar = BRANS_HAVUZLARI.get(ders, BRANS_HAVUZLARI["Türkçe & Paragraf"])
    while len(sorular) < 10:
        idx = len(sorular) % len(defaultlar)
        kopya = dict(defaultlar[idx])
        kopya["no"] = len(sorular) + 1
        sorular.append(kopya)

    return sorular[:10]


def _a4_yazici_kusursuz_html(sorular, sinav, ders, konu, ogrenci):
    """
    10 SORUYU A4 KAĞIDININ EN TEPESİNDEN EN DİBİNE KADAR
    SIFIR BOŞLUKLA TAM DOLDURAN VE KESİNLİKLE 1 SAYFADA (SAYFA 1/1) BİTEN ŞABLON:
    Sol tarafa 5 soru, sağ tarafa 5 soru. Çizgiler kaldırıldı, soruların kendi zengin metinleri
    sayfayı baştan aşağı tam doldurur. Sayfa 1/1 çıkar, mavi renk yoktur.
    """
    sol_sorular = sorular[:5]
    sag_sorular = sorular[5:10]

    def _blok_olustur(liste):
        b = ""
        for s in liste:
            f_s = s['soru'].replace('\n', ' ')
            b += f"""
            <div class="p-kutu">
                <div class="p-no">SORU {s['no']}</div>
                <div class="p-metin">{f_s}</div>
                <div class="p-cizgi">Çözüm / Not: ____________________________________________________________________</div>
            </div>
            """
        return b

    sol_html = _blok_olustur(sol_sorular)
    sag_html = _blok_olustur(sag_sorular)
    cevap_satiri = "".join([f"<span><b>{s['no']}:</b> {s['cevap']} | </span>" for s in sorular[:10]])

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>{sinav} {ders} - Deneme Kitapçığı</title>
<style>
@page {{
    size: A4 portrait;
    margin: 6mm 8mm 5mm 8mm;
}}
* {{
    box-sizing: border-box;
    color: #000000 !important;
}}
body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
    background: #ffffff !important;
    margin: 0;
    padding: 0;
    font-size: 8.8pt;
    line-height: 1.30;
}}
.no-print {{
    text-align: right;
    padding: 6px;
    background: #f1f5f9;
    margin-bottom: 6px;
}}
.p-btn {{
    background: #000000;
    color: #ffffff !important;
    border: none;
    padding: 7px 16px;
    font-weight: 800;
    border-radius: 4px;
    cursor: pointer;
    font-size: 11px;
}}
.p-header {{
    border-bottom: 2px solid #000000;
    padding-bottom: 4px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}}
.test-izgara {{
    display: flex;
    gap: 14px;
    width: 100%;
}}
.test-sutun {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}
.p-kutu {{
    border: 1px solid #000000;
    border-radius: 3px;
    padding: 7px 9px;
    margin-bottom: 6px;
    background: #ffffff;
}}
.p-no {{
    font-size: 9pt;
    font-weight: 900;
    margin-bottom: 2px;
}}
.p-metin {{
    font-size: 8.6pt;
    font-weight: 600;
    line-height: 1.28;
}}
.p-cizgi {{
    color: #555555 !important;
    font-size: 7.2pt;
    margin-top: 5px;
}}
.p-cevap-kutusu {{
    border: 1px solid #000000;
    margin-top: 6px;
    padding: 4px 8px;
    font-size: 7.5pt;
    line-height: 1.22;
}}
@media print {{
    .no-print {{ display: none !important; }}
}}
</style>
</head>
<body>
<div class="no-print">
    <button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Kaydet (TAM DOLU 1 SAYFA)</button>
</div>

<div class="p-header">
    <div>
        <div style="font-size: 11pt; font-weight: 900;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</div>
        <div style="font-size: 8.6pt; font-weight: 800; margin-top: 2px;">{sinav} • {ders.upper()} — {konu.upper()} (10 SORU)</div>
    </div>
    <div style="font-size: 8pt; font-weight: 800; text-align: right;">
        Öğrenci: {ogrenci} | Kitapçık: A | 1 Sayfa Baskı
    </div>
</div>

<div class="test-izgara">
    <div class="test-sutun">
        {sol_html}
    </div>
    <div class="test-sutun">
        {sag_html}
    </div>
</div>

<div class="p-cevap-kutusu">
    <b>CEVAP ANAHTARI:</b> {cevap_satiri}
</div>
</body>
</html>"""
    return html


def sayfa(veri, kaydet, kart, G):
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

.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    border: 2px solid #000000 !important;
    font-size: 14.5px !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

    # 1. KONTROL ALANI: SINAV, DERS VE ALT KONU SEÇİMİ
    c1, c2, c3 = st.columns([1.2, 1.5, 1.8], gap="small")
    with c1:
        sinavlar = list(SINAV_DERS_KONULAR.keys())
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)
    with c2:
        dersler = list(SINAV_DERS_KONULAR[secilen_sinav].keys())
        secilen_ders = st.selectbox("📚 2. Ders:", dersler)
    with c3:
        konular = SINAV_DERS_KONULAR[secilen_sinav][secilen_ders]
        secilen_konu = st.selectbox("🎯 3. Konu:", konular)

    session_key = f"a4_final_db_{secilen_sinav}_{secilen_ders}_{secilen_konu}"

    # YAPAY ZEKA İLE YENİDEN ÜRET BUTONU
    col_u1, col_u2 = st.columns([2, 1.3])
    with col_u1:
        st.markdown(f"**Aktif Seçim:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}` (10 Soru)")
    with col_u2:
        if st.button("⚡ Soruları Yenile (Yeni Soru Üret)", use_container_width=True, type="primary"):
            with st.spinner(f"Yapay zeka {secilen_ders} - {secilen_konu} için yeni sorular hazırlıyor..."):
                yeni = _ai_konuya_ozel_10_soru_uret(secilen_sinav, secilen_ders, secilen_konu)
                st.session_state[session_key] = yeni
                st.rerun()

    if session_key not in st.session_state:
        st.session_state[session_key] = BRANS_HAVUZLARI.get(secilen_ders, BRANS_HAVUZLARI["Türkçe & Paragraf"])[:10]

    aktif_sorular = st.session_state.get(session_key, [])[:10]
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # YAZICI BUTONU (EN ÜSTTE)
    col_dl1, col_dl2 = st.columns([2.5, 1.5])
    with col_dl1:
        st.caption(
            f"📌 {secilen_ders} - {secilen_konu} (Tam 10 Soru). Cevaplarını sorunun altındaki kutuya yaz ve puanlat; başarılarına anında işlensin!")
    with col_dl2:
        pdf_html = _a4_yazici_kusursuz_html(aktif_sorular, secilen_sinav, secilen_ders, secilen_konu, ogrenci_adi)
        st.download_button(
            label="🖨️ A4 Kitapçığı Yazdır (Tam 1 Sayfa)",
            data=pdf_html,
            file_name=f"A4_{secilen_sinav}_{secilen_ders}_10Soru_TamDolu.html",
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
                <div style='font-size:13px; color:#000000; font-weight:900; margin-top:2px;'>{secilen_sinav} • {secilen_ders.upper()} — {secilen_konu.upper()} (10 SORULUK TEST)</div>
            </div>
            <div style='text-align:right; font-size:12px; color:#000000; font-weight:800;'>
                Öğrenci: {ogrenci_adi} | Kitapçık: A
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 10 SORU TAMAMEN ALT ALTA SIRALI:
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
            key=f"cevap_tam_{session_key}_{i}",
            height=120,
            placeholder=f"Soru {s['no']} hakkındaki detaylı çıkarımınızı buraya yazın..."
        )

        col_btn, col_exp = st.columns([1.8, 3])
        with col_btn:
            if st.button(f"🧠 Puanla & Başarılarıma Kaydet (#{s['no']})", key=f"btn_p_tam_{session_key}_{i}"):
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
        <div style='border-top:2px solid #000000; padding-top:10px; margin-top:20px; display:flex; justify-content:space-between; font-size:12px; color:#000000; font-weight:900;'>
            <span>Süper Hoca AI Sınav ve Muhakeme Enstitüsü</span>
            <span>Test Bitti. Cevaplarınızı kontrol ediniz.</span>
        </div>
    </div>
    """, unsafe_allow_html=True)