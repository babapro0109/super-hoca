# -*- coding: utf-8 -*-
import os, json, re, datetime, random
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- HER BİR BRANŞ İÇİN TAM 15 ADET DERİN VE KOMPAKT MANTIK/PARAGRAF SORUSU ---
BRANS_HAVUZLARI = {
    "Türkçe & Paragraf": [
        {"no": 1, "baslik": "Dijital Bellek ve Unutma",
         "soru": "Geleneksel çağda unutmak zihnin bir kusuru değil, insanı geçmişin yükünden kurtaran arınma kalkanıydı. Dijital çağ ise her anı kaydederek insanı geçmişin prangalarına mahkum etti. Yazarın 'unutma hakkı' savunusu insan psikolojisi açısından neyi amaçlamaktadır?",
         "cevap": "Geçmiş yanılgıların ebediyen yaftalanmasını önleyip bireye kendini yeniden inşa etme ve dönüşme özgürlüğü kazandırmayı amaçlar."},
        {"no": 2, "baslik": "Hız Kültürü ve Yüzeysellik",
         "soru": "Bir videoya birkaç dakika bile tahammül edemeyen modern dikkat erozyonu derin tefekkürü yok etmektedir. Sanat ve felsefe durup beklemeyi şart koşarken hız kültürü bilgelik yerine neyi ikame etmektedir?",
         "cevap": "Derin anlama yerine anlık tüketilen yüzeysel enformasyon kırıntılarını ikame etmektedir."},
        {"no": 3, "baslik": "Mekan ve Ruhsal Yabancılaşma",
         "soru": "Geleneksel mahalle insani ölçekte dayanışma üretirken gökyüzünü yırtan beton kuleler bireyi cam kafeslere hapsetti. 'Mekan mimari bir ahlaktır' sözüyle vurgulanan temel ilişki nedir?",
         "cevap": "Fiziki mekanın tasarımı bireyin sosyalleşme, empati kurma ve yalnızlaşma biçimini doğrudan belirler."},
        {"no": 4, "baslik": "Dilde Kavram Yoksullaşması",
         "soru": "Hüzün, keder, yeis ve kahır gibi zengin nüansları tek bir sarı ağlayan emojiye indirgeyen bir neslin düşünce üretme kapasitesindeki temel kısıt ne olacaktır?",
         "cevap": "Dilde kelimesi olmayan soyut duygular zihinde işlenemez; kavram yoksullaşması düşünceyi sığlaştırır."},
        {"no": 5, "baslik": "Yapay Zeka ve Sanatsal Öz",
         "soru": "Bir algoritma Rembrandt üslubunda kusursuz bir portre çizebilir ama ona sanat eseri denemez. Sanatı teknik mükemmellikten ayıran asıl insani unsur nedir?",
         "cevap": "Sanatçının varoluşsal sancısı, acıları ve bilincidir; makinede acı ve ölüm kaygısı yoktur."},
        {"no": 6, "baslik": "Tüketim Bağımlılığı",
         "soru": "Fromm'un 'Sahip Olmak' ile 'Olmak' ayrımında, sürekli eşya satın alarak içsel boşluğu kapatmaya çalışan modern insanın düştüğü temel yanılsama nedir?",
         "cevap": "Kimliğin satın alınan nesnelerle tamamlanacağını sanması; oysa gerçek doyum insanın kendi özünü üretmesindedir."},
        {"no": 7, "baslik": "Standart Eğitim Çıkmazı",
         "soru": "Bir ağaca tırmanma yarışına maymunla balığı aynı anda sokan eğitim sistemi balığa ne hissettirir? Eleştirilen mantık nedir?",
         "cevap": "Balık hayatı boyunca aptal olduğuna inanır; tek tip standart sınav bireysel dehaları köreltir."},
        {"no": 8, "baslik": "Bilimsel Kuşkunun Gücü",
         "soru": "Popper'a göre bir teoriyi bilimsel kılan doğrulanabilir olması değil çürütülebilir (yanlışlanabilir) olmasıdır. Bu yaklaşım dogmatizmi nasıl önler?",
         "cevap": "Hiçbir bilgiyi mutlak tabulaştırmaz, sürekli şüphe ve test ile yeni doğrulara kapı aralar."},
        {"no": 9, "baslik": "İnsanmerkezci Doğa Kibri",
         "soru": "İnsanın kendini doğanın efendisi sayıp onu hammadde deposu görmesinin doğurduğu küresel kriz hangi felsefi yanılgıdan kaynaklanır?",
         "cevap": "İnsanın doğadan bağımsız olduğu zannı; oysa insan doğaya muhtaçtır, doğa insana değil."},
        {"no": 10, "baslik": "Tarih Bilinci ve Hafıza",
         "soru": "'Geçmişini bilmeyen millet hafızasını kaybetmiş insana benzer' benzetmesinde kolektif hafızanın toplumsal gelecekteki rolü nedir?",
         "cevap": "Geçmişin krizlerinden ders çıkarılmadığında aynı felaketler kaçınılmaz olarak tekrar yaşanır."},
        {"no": 11, "baslik": "Okuma Kültürü ve Odaklanma",
         "soru": "Dijital bildirim bombardımanı altında kitap sayfalarında derinleşemeyen zihnin kaybettiği en büyük zihinsel yetenek nedir?",
         "cevap": "Düşünceleri sentezleme, uzun vadeli sabır ve alt metinleri kavrama derinliğidir."},
        {"no": 12, "baslik": "Kitle İletişimi ve Yankı Odası",
         "soru": "Bireylerin sosyal medyada sadece kendi fikirlerini doğrulayan çevreleri takip etmesi eleştirel aklı nasıl zehirler?",
         "cevap": "Farklı argümanlarla temas kesilir, önyargılar kemikleşir ve dogmatik bir kutuplaşma doğar."},
        {"no": 13, "baslik": "Görünürlük Tutkusu",
         "soru": "Yaşadığı her anı fotoğraflayıp onay (beğeni) arayan günümüz insanının 'yaşama eylemi' ile 'gösterme eylemi' arasındaki çelişki nedir?",
         "cevap": "Anın tadını çıkarmak yerine başkalarının gözündeki imajı kutsanmakta, gerçek deneyim yitirilmektedir."},
        {"no": 14, "baslik": "Edebi Metinde Samimiyet",
         "soru": "Aşırı süslü ve sanatlı bir üslubun anlatımda duruluk ilkesini zedeleyerek okurla bağ kuramamasının sebebi nedir?",
         "cevap": "Biçim içeriğin önüne geçer, duygu süsün altında ezilerek yapaylaşır."},
        {"no": 15, "baslik": "Kelimelerin Gücü ve Şiddet",
         "soru": "Düşüncenin kabalaşması ile dildeki nezaket kelimelerinin kaybolması arasındaki doğrusal bağı açıklayınız.",
         "cevap": "Kelimeler zihinsel tavrı şekillendirir; dildeki kabalık toplumsal hoşgörüsüzlüğü ve öfkeyi tetikler."}
    ],
    "Tarih": [
        {"no": 1, "baslik": "Amasya Genelgesi İhtilali",
         "soru": "'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır' maddesi Osmanlı monarşisine karşı neden örtülü bir ihtilal çağrısıdır?",
         "cevap": "Egemenliğin kaynağını saraydan alıp halkın iradesine bağlayarak cumhuriyetin meşruiyet temelini atmıştır."},
        {"no": 2, "baslik": "1838 Baltalimanı Tavizi",
         "soru": "Baltalimanı Antlaşması ile yabancı tüccarlara iç gümrük muafiyeti verilmesi Osmanlı yerli lonca esnafını nasıl çökertmiştir?",
         "cevap": "Fabrika üretimi ucuz İngiliz malları pazarı istila etmiş, yerli el tezgahları rekabet edemeyerek iflas etmiştir."},
        {"no": 3, "baslik": "Coğrafi Keşifler ve Akdeniz",
         "soru": "Ümit Burnu'nun keşfiyle ticaret yollarının okyanuslara kayması Osmanlı'nın jeopolitik ve mali gücünü nasıl sarsmıştır?",
         "cevap": "Akdeniz transit gümrük gelirleri buharlaşmış, devleti kapitülasyon tavizlerine mahkum etmiştir."},
        {"no": 4, "baslik": "Fransız İhtilali ve Balkanlar",
         "soru": "Milliyetçilik akımının çok uluslu Osmanlı'da özellikle Hristiyan Balkan tebaasında hızla isyana dönüşme gerekçesi nedir?",
         "cevap": "Büyük devletlerin kışkırtması ve her milletin kendi bağımsız devletini kurma ideali imparatorluğu parçalamıştır."},
        {"no": 5, "baslik": "Tanzimat ve Kanun Üstünlüğü",
         "soru": "Padişahın 'Ben dahi bu kanunlara uyacağım' demesi Türk anayasal tarihinde neden mutlak bir kırılma noktasıdır?",
         "cevap": "Padişah keyfi otoritesini ilk kez yazılı bir yasanın altına bağlamış, hukuk devleti anlayışı doğmuştur."},
        {"no": 6, "baslik": "Kavimler Göçü ve Derebeylik",
         "soru": "Merkezi Roma otoritesinin çökmesiyle halkın yerel şato sahiplerine sığınması Avrupa'da hangi sosyo-ekonomik düzeni doğurdu?",
         "cevap": "Can güvenliği karşılığı toprağını teslim eden köylülerle toprağa dayalı feodalite (derebeylik) düzeni kuruldu."},
        {"no": 7, "baslik": "Kuvayı Milliye'nin Sınırı",
         "soru": "Gediz Muharebesi sonrası gerilla Kuvayı Milliye birliklerinin kaldırılarak düzenli orduya geçilmesinin zorunlu askeri sebebi nedir?",
         "cevap": "Gerilla işgali oyalayabilirdi ancak düzenli Yunan ordusunu yurttan taarruzla atacak disipline sahip değildi."},
        {"no": 8, "baslik": "Lozan ve Kapitülasyonlar",
         "soru": "Lozan'da Türkiye'nin kapitülasyonların koşulsuz kaldırılmasında diretmesinin tam bağımsızlık ilkesiyle bağı nedir?",
         "cevap": "Yabancılara yargı ve vergi muafiyeti tanıyan kapitülasyonlar bir devletin egemenliğini felç eden en ağır prangaydı."},
        {"no": 9, "baslik": "Eski Türklerde Töre Gücü",
         "soru": "Kut inancına sahip hakanın yetkilerinin Töre kuralları ve Kurultay ile sınırlandırılması yönetimde neyi engellemiştir?",
         "cevap": "Hakanın keyfi bir tiran olmasını engellemiş, halka ve adalete hesap verme zorunluluğu getirmiştir."},
        {"no": 10, "baslik": "Tevhid-i Tedrisat Devrimi",
         "soru": "Medrese, mektep ve yabancı okulların tek çatı altında MEB'e bağlanması toplumdaki hangi tehlikeli yarılmayı önlemiştir?",
         "cevap": "Aynı millet içinde birbiriyle çatışan üç farklı dünya görüşünde nesil yetişmesini engelleyip kültür birliği kurmuştur."},
        {"no": 11, "baslik": "Sened-i İttifak ve Ayanlar",
         "soru": "II. Mahmut'un taşradaki güçlü ayanlarla anlaşma imzalamasının merkezi otorite açısından çelişkisi nedir?",
         "cevap": "Padişah kendi otoritesine rakip yerel güçleri hukuken tanımak zorunda kalmış, zayıflığını belgelemiştir."},
        {"no": 12, "baslik": "Mondros 7. Madde Tuzağı",
         "soru": "İtilaf devletlerinin 'Güvenliğini tehdit eden stratejik noktaları işgal hakkı' maddesini antlaşmaya koydurma gayesi neydi?",
         "cevap": "Tüm Anadolu'yu uluslararası hukuka uygunmuş gibi göstererek istedikleri an işgal etme kılıfı hazırlamaktı."},
        {"no": 13, "baslik": "Hıyanet-i Vataniye Kanunu",
         "soru": "TBMM açıldıktan hemen sonra çıkarılan bu sert kanun ve İstiklal Mahkemeleri'nin kurulması neyi amaçlamıştır?",
         "cevap": "Meclisin otoritesini tanımayan iç isyanları bastırmak ve asker kaçaklarını engelleyerek orduyu ayakta tutmaktır."},
        {"no": 14, "baslik": "Mudanya ile Savaşsız Kazanım",
         "soru": "Kurtuluş Savaşı'nda tek bir mermi dahi atılmadan Doğu Trakya ve Boğazların kurtarılmasını sağlayan diplomatik zafer hangisidir?",
         "cevap": "Mudanya Ateşkes Antlaşması'dır; askeri başarı diplomasi masasında büyük bir kazanım getirmiştir."},
        {"no": 15, "baslik": "Cumhuriyetçilik ve Halkçılık",
         "soru": "Aşar vergisinin kaldırılması ve kadınlara seçme-seçilme hakkı verilmesi hangi temel cumhuriyet ilkelerinin birleşimidir?",
         "cevap": "Millet iradesini genele yayan Cumhuriyetçilik ile sınıfsız imtiyazsız adalet öngören Halkçılık ilkesidir."}
    ],
    "Matematik & Mantık": [
        {"no": 1, "baslik": "Kasa Soygunu Paradoksu",
         "soru": "4 şüpheliden sadece biri doğru söylüyor: Ahmet: 'Burak çaldı', Burak: 'Cemal yalan söylüyor', Cemal: 'Ahmet çalmadı', Deniz: 'Burak doğru söylüyor'. Hırsız kimdir?",
         "cevap": "Hırsız AHMET'tir. Burak doğruysa Cemal yalan söyler; Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir."},
        {"no": 2, "baslik": "1000 Şişe ve 10 Fare",
         "soru": "1000 şişeden 1'i zehirlidir ve 24 saatte öldürür. 10 fare ve 24 saatte zehirli şişe binary kodla nasıl kesin bulunur?",
         "cevap": "Şişeler 10 bitlik binary kodla numaralandırılır (2^10=1024). Ölen fareler 1, yaşayanlar 0 yazılarak şişe bulunur."},
        {"no": 3, "baslik": "Monty Hall Problemi",
         "soru": "3 kapıdan birinde araba ikisinde keçi var. Birini seçtiniz, sunucu kalanlardan keçili olanı eledi. Kapı değiştirilmeli midir?",
         "cevap": "Kesinlikle değiştirilmelidir. İlk kapının ihtimali 1/3'tür; sunucunun elemesiyle kalan kapı 2/3 kazanma şansına çıkar."},
        {"no": 4, "baslik": "Köprü ve Meşale Problemi",
         "soru": "A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dk köprüden en çok iki kişi tek meşaleyle en az kaç dakikada geçer?",
         "cevap": "17 dakikada. A-B geçer (2), A döner (1), en yavaşlar C-D geçer (10), B döner (2), A-B geçer (2). Toplam 17 dk."},
        {"no": 5, "baslik": "Gizli Zam ve Küçülflasyon",
         "soru": "Fiyat sabit tutulup paket gramajı %20 azaltıldığında birim fiyattaki reel zam yüzdesi kaçtır?",
         "cevap": "100 TL / 80 gr = 1.25 TL/gr olur; birim fiyattaki artış tam %25'tir."},
        {"no": 6, "baslik": "Hilbert Sonsuz Oteli",
         "soru": "Tamamen dolu sonsuz odalı otele yeni gelen 1 kişiye kimse atılmadan nasıl oda açılır?",
         "cevap": "Her misafir n numaralı odadan n+1 numaralı odaya kaydırılır, 1 numaralı oda yeni müşteriye boşaltılır."},
        {"no": 7, "baslik": "Üç Bilge ve Şapka",
         "soru": "2 mavi 3 kırmızı şapkadan ikisini gören ilk iki bilge rengini bilemezse 3. bilge kendi rengini nasıl kırmızı bulur?",
         "cevap": "Diğer ikisi mavi olsaydı 1. bilge anlardı; 2. de bilemediğine göre 3. bilge mavi olamaz, kırmızıdır."},
        {"no": 8, "baslik": "Wason Dört Kart Testi",
         "soru": "[E], [K], [4], [7] kartlarında 'Seslinin arkası çift olmalı' kuralını doğrulamak için hangi iki kart çevrilmelidir?",
         "cevap": "[E] ve [7] kartları. Seslinin arkasında çift aranır, tek sayı olan 7'nin arkasında sesli çıkarsa kural çöker."},
        {"no": 9, "baslik": "Yalancılar ve Doğrucular",
         "soru": "Biri hep doğrucu biri hep yalancı iki kardeşten doğru yolu bulmak için sorulacak tek soru nedir?",
         "cevap": "'Kardeşine sorsaydım doğru yol hangisi derdi?' sorusu. İkisi de yalan yolu gösterir, tersine gidilir."},
        {"no": 10, "baslik": "İki Kum Saati ile 15 Dk",
         "soru": "Biri 7 biri 11 dakikalık iki kum saatiyle tam 15 dakika nasıl ölçülür?",
         "cevap": "İkisi başlar; 7 bittiğinde 11'likte 4 dk kalır (süre başlar). 11 bitince ters çevrilir: 4 + 11 = 15 dk."},
        {"no": 11, "baslik": "Nilüfer ve Üstel Artış",
         "soru": "Her gün alanını 2'ye katlayan nilüfer gölü 30 günde kaplıyorsa gölün yarısı kaçıncı günde kaplıdır?",
         "cevap": "29. günde. Her gün ikiye katlandığı için yarım göl bir günde tam göle ulaşır."},
        {"no": 12, "baslik": "Doğum Günü Paradoksu",
         "soru": "Bir sınıfta en az iki kişinin doğum gününün aynı olma olasılığının %50'yi aşması için kaç kişi yeterlidir?",
         "cevap": "Sadece 23 kişi yeterlidir; kombinasyonel ikili eşleşmeler olasılığı hızla katlar."},
        {"no": 13, "baslik": "Tartı ve 9 Altın Para",
         "soru": "9 madeni paradan 1'i sahte ve hafiftir. İki kefeli teraziyle en az kaç tartımda kesin bulunur?",
         "cevap": "En az 2 tartımda. Paralar 3-3-3 ayrılır, ilk tartımda grup bulunur, ikinci tartımda tek para bulunur."},
        {"no": 14, "baslik": "Mahkum İkilemi ve Güven",
         "soru": "İki suçlu birbirini ele vermezse 1 yıl, biri satarsa 0'a 10 yıl, ikisi satarsa 5 yıl yatar. Neden 5 yılı seçerler?",
         "cevap": "Karşılıklı güvensizlik rasyonel bireyi en kötü senaryodan kaçmaya (itirafa) zorlar (Nash dengesi)."},
        {"no": 15, "baslik": "Salyangoz Kuyusu",
         "soru": "20 metre kuyudaki salyangoz gündüz 5 m tırmanıp gece 4 m kayarsa kuyudan kaçıncı günde çıkar?",
         "cevap": "16. günde. 15. gün sonunda 15 metrededir; 16. gün gündüz 5 m tırmanarak 20. metreye (çıkışa) ulaşır."}
    ],
    "Coğrafya": [
        {"no": 1, "baslik": "Zemin Sıvılaşması ve Afet",
         "soru": "Depremde faydan uzaktaki sulu tarım ovalarındaki binaların temeliyle batmasının jeolojik mekanizması nedir?",
         "cevap": "Sarsıntı anında yeraltı suyu kum tanelerini ayırır, zemin taşıma gücünü kaybedip sıvı gibi davranır."},
        {"no": 2, "baslik": "Aral Gölü Kuruması",
         "soru": "Aral Gölü'nü besleyen nehirlerin pamuk tarlalarına akıtılmasının yarattığı iklimsel felaket nedir?",
         "cevap": "Gölün %90'ı kuruyarak dev bir tuz çölüne döndü, bölge termal tamponunu kaybedip aşırı karasallaştı."},
        {"no": 3, "baslik": "Şehir Isı Adası Etkisi",
         "soru": "Metropol merkezlerinin kırsala göre 6-8 derece daha sıcak olmasını tetikleyen temel faktörler nelerdir?",
         "cevap": "Asfalt/betonun ısıyı tutması, yüksek binaların rüzgarı kesmesi ve klima/araç yapay ısı emisyonlarıdır."},
        {"no": 4, "baslik": "Hürmüz ve Malakka Boğazları",
         "soru": "Dünya deniz petrol ticaretinin dar boğazlara bağımlı olmasının yarattığı jeopolitik kırılganlık nedir?",
         "cevap": "Tek bir boğazın çatışmayla kapanması küresel petrol tedarik zincirini ve fabrika üretimlerini kilitler."},
        {"no": 5, "baslik": "Nüfus Piramidinde Yaşlanma",
         "soru": "Gelişmiş ülkelerde piramit tabanının daralıp zirvenin genişlemesi hangi sosyal krizi doğurur?",
         "cevap": "Vergi ödeyen genç işgücünün erimesi ve artan emekli sağlık harcamalarıyla sosyal güvenliğin batmasıdır."},
        {"no": 6, "baslik": "Konya Obruk Oluşumu",
         "soru": "İç Anadolu'da aşırı mısır sulaması için derin kuyulardan su çekilmesinin obrukları tetikleme sebebi nedir?",
         "cevap": "Karstik yeraltı su boşlukları boşalır; üzerindeki toprağın ağırlığını taşıyamayan tavan aniden çöker."},
        {"no": 7, "baslik": "Muson Yağışları ve Pirinç",
         "soru": "Güneydoğu Asya'da 2 milyar insanın gıda güvenliğinin tek bir mevsimlik rüzgara bağlı olması riski nedir?",
         "cevap": "Musonun gecikmesi açlık ve kuraklığa, aşırı yağması sellere yol açarak doğrudan gıda krizini tetikler."},
        {"no": 8, "baslik": "Kitle Turizmi Tahribatı",
         "soru": "Her şey dahil devasa kıyı otellerinin yerel su ve doğayı tüketmesine karşı ekoturizmin farkı nedir?",
         "cevap": "Ekoturizm doğal dokuyu bozmadan yerel halka doğrudan gelir bırakan sürdürülebilir bir kalkınma sunar."},
        {"no": 9, "baslik": "Sahel Kuşağı ve İklim Göçü",
         "soru": "Afrika'da çölün her yıl güneye ilerlemesiyle topraklarını kaybeden kitlelerin yarattığı küresel kriz nedir?",
         "cevap": "Kaynak kıtlığı etnik kabile savaşlarını tetikler ve milyonlarca insanı iklim mültecisi olarak göçe zorlar."},
        {"no": 10, "baslik": "Mikroplastikler ve Besin Ağı",
         "soru": "Okyanusa atılan plastiklerin parçalanıp planktonlardan balıklara ve insana dönme sürecinin adı nedir?",
         "cevap": "Besin zincirinde biyolojik birikimdir; doğaya atılan zehirli kimyasallar insanın sofrasına geri döner."},
        {"no": 11, "baslik": "Troposferde Sıcaklık Düşüşü",
         "soru": "Güneşe daha yakın olmasına rağmen dağların zirvesinin ovalardan çok daha soğuk olmasının sebebi nedir?",
         "cevap": "Atmosfer güneşten doğrudan değil yerden yansıyan ışınlarla ısınır; yükseldikçe gaz yoğunluğu ve ısı tutma azalır."},
        {"no": 12, "baslik": "Amazonların Karbon Yutaklığı",
         "soru": "Amazon yağmur ormanlarının tarla açmak için yakılmasının küresel ısınmayı çifte katlama sebebi nedir?",
         "cevap": "Hem oksijen üreten devasa karbon yutakları yok edilir hem de yanma sırasında atmosfere milyarlarca ton CO2 salınır."},
        {"no": 13, "baslik": "Haliç ve Boğaz Akıntıları",
         "soru": "İstanbul Boğazı'nda üst akıntının Karadeniz'den, alt akıntının Akdeniz'den olmasının hidrolojik sebebi nedir?",
         "cevap": "Karadeniz'in seviye ve su fazlalığı üst akıntıyı; Akdeniz'in yüksek tuzluluk ve yoğunluğu ise dip akıntısını doğurur."},
        {"no": 14, "baslik": "Sera Gazları ve Küresel Isınma",
         "soru": "Atmosferde CO2 ve metan gazlarının artmasının güneşten gelen kısa dalgalı ışınları tutup gezegeni ısıtma mekanizması nedir?",
         "cevap": "Sera etkisidir; yeryüzünden uzaya kaçması gereken kızılötesi ısı enerjisi bu gazlar tarafından soğurulup geri yansıtılır."},
        {"no": 15, "baslik": "Çığ ve Eğim İlişkisi",
         "soru": "Doğu Anadolu'da aşırı dik (60 derece) yamaçlarda değil 30-45 derece yamaçlarda çığ riskinin daha yüksek olma sebebi nedir?",
         "cevap": "Çok dik yamaçta kar birikemez dökülür; 30-45 derecede devasa kar kütlesi birikir ve yerçekimiyle aniden kayar."}
    ],
    "Felsefe": [
        {"no": 1, "baslik": "Wason Kart Seçim Mantığı",
         "soru": "[E], [K], [4], [7] kartlarında 'Seslinin arkası çift olmalı' kuralını doğrulamak için hangi iki kart çevrilmelidir?",
         "cevap": "[E] ve [7] kartları. Seslinin arkasında çift aranır, tek sayı olan 7'nin arkasında sesli çıkarsa kural çöker."},
        {"no": 2, "baslik": "Platon'un Mağara İllüzyonu",
         "soru": "Mağaradaki zincirli insanların duvardaki gölgeleri tek hakikat sanması günümüz dijital dünyasında neye tekabül eder?",
         "cevap": "Sosyal medya algoritmalarının sunduğu filtrelenmiş yapay yankı odalarını mutlak gerçeklik zannetmeye tekabül eder."},
        {"no": 3, "baslik": "Descartes ve Metodik Kuşku",
         "soru": "Descartes'ın her şeyden şüphe ederken 'Düşünüyorum öyleyse varım' sonucuna ulaşmasının sarsılmaz mantığı nedir?",
         "cevap": "Şüphe etmek bir düşünme eylemidir; düşünce ise düşünen bir bilincin varlığını zorunlu kılar."},
        {"no": 4, "baslik": "Kant ve Koşulsuz Buyruk",
         "soru": "Bir esnafın müşteri kaybetmemek için dürüst tartması neden ahlaki değildir de vazife olduğu için tartması ahlakidir?",
         "cevap": "Menfaate dayalı eylem koşulludur; gerçek ahlak hiçbir dünyevi karşılık gözetmeyen saf iyi niyetli ödev bilincidir."},
        {"no": 5, "baslik": "Sartre ve Özgürlüğe Mahkumiyet",
         "soru": "İnsanda varoluşun özden önce gelmesi ve fıtrat mazeretinin olmaması neden 'özgürlüğe mahkumiyet' olarak nitelenir?",
         "cevap": "İnsan seçim yapmaktan kaçamaz; tüm eylemlerinin ve kimliğinin mutlak sorumluluğu tek başına kendi omuzlarındadır."},
        {"no": 6, "baslik": "Tramvay Paradoksu İkilemi",
         "soru": "Freni patlayan trenin 5 kişiyi kurtarmak için 1 kişiyi ezmesi faydacılık ile hak temelli ahlak arasında nasıl çatışır?",
         "cevap": "Faydacılık toplam can kaybını azaltmayı savunur; hak temelli etik masum bir insanı araç olarak feda etmeyi cinayet sayar."},
        {"no": 7, "baslik": "Hobbes'un Leviathan Devleti",
         "soru": "Devletin olmadığı doğa durumunda 'insan insanın kurdudur' diyen Hobbes'a göre devletin varlık meşruiyeti nedir?",
         "cevap": "Herkesin herkesle savaşını bitiren, bireylere can ve mal güvenliği sağlayan tek meşru zor kullanma gücü olmasıdır."},
        {"no": 8, "baslik": "Locke ve Tabula Rasa",
         "soru": "İnsan zihninin doğuştan boş bir levha olduğunu savunan ampirizmin feodal soyluluk anlayışına vurduğu darbe nedir?",
         "cevap": "Kanda doğuştan gelen asalet iddiasını yıkmış; bilginin ve karakterin çevre ve eğitimle inşa edildiğini kanıtlamıştır."},
        {"no": 9, "baslik": "Nietzsche ve Köle Ahlakı",
         "soru": "Nietzsche'nin güçsüzlerin hınç duygusundan doğan tevazu ve boyun eğme ahlakını eleştirip Üstinsan'ı savunma sebebi nedir?",
         "cevap": "Köle ahlakı vasatlığı yüceltip yaşam enerjisini köreltir; Üstinsan dayatılan sürü ahlakını aşıp kendi değerini yaratandır."},
        {"no": 10, "baslik": "Simülasyon Argümanı",
         "soru": "Bostrom'un bir süper uygarlığın simülasyonunda yaşıyor olma ihtimalimizin gerçeğe göre katbekat yüksek olduğu tezi neye dayanır?",
         "cevap": "Sanal evrenler üretilebiliyorsa simülasyon sayısı fiziksel evren sayısını trilyonlarca katlar; duyular sinyalden ibarettir."},
        {"no": 11, "baslik": "Sokrates'in Savunması ve Sorgu",
         "soru": "'Sorgulanmamış bir hayat yaşanmaya değmez' diyen Sokrates'in at sineği metaforuyla topluma yüklediği görev nedir?",
         "cevap": "Toplumun yerleşik dogmalarını ve rehavetini sorgulatıcı sorularla rahatsız ederek hakikate uyandırmaktır."},
        {"no": 12, "baslik": "Epiktetos ve Kontrol Alanı",
         "soru": "Stoacı felsefede mutluluğun 'kontrol edebildiğimiz şeyler' ile 'edemediğimiz şeyler' ayrımına dayanması ne demektir?",
         "cevap": "Dış olaylar elimizde değildir üzülmek anlamsızdır; elimizde olan tek şey olaylara karşı takındığımız zihinsel tavırdır."},
        {"no": 13, "baslik": "Kierkegaard ve Kaygı Çağı",
         "soru": "İnsanın seçim yapma anında hissettiği baş dönmesini (kaygı) özgürlüğün bir bedeli olarak gören yaklaşımı açıklayınız.",
         "cevap": "Sonsuz olasılıklar karşısında karar vermek sorumluluk getirir; kaygı insanı bilinçli kılan varoluşsal bir uyanıştır."},
        {"no": 14, "baslik": "Adorno ve Kültür Endüstrisi",
         "soru": "Popüler kültür ve eğlence sektörünün kitleleri pasifleştirip eleştirel düşünceyi uyuşturan bir afyon olduğu eleştirisi nedir?",
         "cevap": "Standartlaştırılmış tüketim ürünleri bireye sahte mutluluk vererek kurulu adaletsiz düzeni sorgulamasını engeller."},
        {"no": 15, "baslik": "Bacon ve Bilgi Güçtür",
         "soru": "Orta Çağ skolastiğine karşı doğanın gizemlerini deneyle çözüp tabiata hakim olmayı savunan pozitivist yaklaşım nedir?",
         "cevap": "Bilgi kuru bir teoloji tartışması değil, insanlığın doğayı dönüştürüp konforunu artıracağı pratik bir güç aracıdır."}
    ]
}


def _a4_yazdirilabilir_html(sorular, sinav, ders, ogrenci):
    """
    TAM 15 SORUYU 1 TEK A4 SAYFASINA SIĞDIRAN ÇİFT SÜTUNLU YAZICI ŞABLONU:
    11 sayfalık israf tamamen bitti!
    Sayfa atlamaları kaldırıldı, 8pt kompakt font ile sol-sağ iki sütuna tam 15 soru yerleşir!
    """
    soru_bloklari = ""
    cevap_bloklari = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', ' ')
        b_ad = s.get('baslik', f"Soru {s['no']}")
        soru_bloklari += f"""
        <div class="print-soru-kutu">
            <div class="soru-baslik-satir">
                <span class="no-kutu">{s['no']}</span>
                <span class="baslik-kutu">[{b_ad}]</span>
            </div>
            <div class="soru-govde">{f_soru}</div>
            <div class="cevap-cizgi">Çözüm / Yorum: ____________________________________________________________________</div>
        </div>
        """
        f_cvp = s['cevap'].replace('\n', ' ')
        cevap_bloklari += f"<div class='cevap-oge'><b>{s['no']}:</b> {f_cvp}</div>"

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>{sinav} {ders} - 1 Sayfalık A4 Föyü</title>
<style>
@page {{
    size: A4 portrait;
    margin: 6mm 8mm;
}}
body {{
    font-family: -apple-system, 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 0;
    font-size: 7.5pt;
    line-height: 1.16;
}}
.no-print {{
    text-align: right;
    padding: 6px 12px;
    background: #f1f5f9;
    margin-bottom: 6px;
}}
.p-btn {{
    background: #2563eb;
    color: #fff;
    border: none;
    padding: 6px 16px;
    font-weight: 800;
    border-radius: 4px;
    cursor: pointer;
    font-size: 11px;
}}
.kitapcik-header {{
    border-bottom: 1.5px solid #0f172a;
    padding-bottom: 3px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}}
/* İŞTE ÇİFT SÜTUNLU VE TEK SAYFAYA SIĞDIRAN SİHİRLİ DÜZEN */
.cift-sutun-izgara {{
    column-count: 2;
    column-gap: 7mm;
    column-rule: 0.5px solid #cbd5e1;
}}
.print-soru-kutu {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin-bottom: 5px;
    padding-bottom: 3px;
    border-bottom: 0.5px dashed #cbd5e1;
}}
.soru-baslik-satir {{
    font-size: 8pt;
    font-weight: 800;
    margin-bottom: 2px;
}}
.no-kutu {{
    background: #0f172a;
    color: #fff;
    padding: 1px 4px;
    border-radius: 2px;
    font-size: 7.5pt;
}}
.baslik-kutu {{
    color: #2563eb;
    margin-left: 2px;
}}
.soru-govde {{
    color: #0f172a;
    font-weight: 600;
    font-size: 7.5pt;
    line-height: 1.16;
}}
.cevap-cizgi {{
    margin-top: 2px;
    color: #94a3b8;
    font-size: 7pt;
}}
.cevap-alani {{
    margin-top: 5px;
    padding-top: 4px;
    border-top: 1px solid #0f172a;
}}
.cevap-oge {{
    font-size: 7pt;
    color: #334155;
    margin-bottom: 1px;
    line-height: 1.12;
}}
@media print {{
    .no-print {{ display: none !important; }}
}}
</style>
</head>
<body>
<div class="no-print">
    <button class="p-btn" onclick="window.print()">🖨️ Yazdır / PDF Olarak Kaydet (Tam 1 Sayfa)</button>
</div>

<div class="kitapcik-header">
    <div>
        <span style="font-size: 10pt; font-weight: 900;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME FÖYÜ</span>
        <span style="font-size: 8pt; color: #2563eb; font-weight: 800; margin-left: 6px;">{sinav} • {ders.upper()} (15 SORU)</span>
    </div>
    <div style="font-size: 7.5pt; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A | 1 Sayfa Baskı
    </div>
</div>

<div class="cift-sutun-izgara">
    {soru_bloklari}
</div>

<div class="cevap-alani">
    <div style="font-size: 7.5pt; font-weight: 900; margin-bottom: 2px; color: #0f172a;">📌 CEVAP ANAHTARI:</div>
    {cevap_bloklari}
</div>
</body>
</html>"""
    return html


def sayfa(veri, kaydet, kart, G):
    c1, c2 = st.columns([1.5, 2], gap="medium")
    with c1:
        sinavlar = ["YKS-TYT", "YKS-AYT", "KPSS", "ALES & DGS"]
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)
    with c2:
        dersler = list(BRANS_HAVUZLARI.keys())
        secilen_ders = st.selectbox("📚 2. Ders / Branş:", dersler)

    # HER ZAMAN TAM 15 SORULUK SİSTEM
    aktif_sorular = BRANS_HAVUZLARI.get(secilen_ders, BRANS_HAVUZLARI["Türkçe & Paragraf"])
    ogrenci_adi = veri.get("isim", "Öğrenci")

    st.markdown(f"**Aktif Föy:** `{secilen_sinav}` • `{secilen_ders}` — **(Tam 15 Soru • 1 Tek Sayfa A4 Garantisi)**")

    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (1 Sayfa A4 Föyü)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {secilen_ders} alanında tam 15 soru hazır! Paragrafları oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")

        for i, s in enumerate(aktif_sorular):
            f_soru = s['soru'].replace('\n', '<br>')
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:18px 22px; margin-top:16px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_ders)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.65; margin-top:10px;'>
                        {f_soru}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Çözüm ve Analiziniz:",
                key=f"cevap_15_{secilen_ders}_{i}",
                height=110,
                placeholder=f"Bu soru hakkındaki çıkarımınızı ve çözümünüzü buraya yazın..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})", key=f"btn_p_15_{secilen_ders}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"SINAV: {secilen_sinav} | DERS: {secilen_ders}\n"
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
                                f"🏆 Harika! Bu {secilen_ders} analizi 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
                    else:
                        st.warning("Lütfen önce kutuya kendi analizinizi yazın.")

            with st.expander("💡 İdeal Model Analizi ve Açıklamayı Gör"):
                st.write(s['cevap'])

            st.write("")

    # ==================== SEKME 2: YAZICIDAN ÇIKART (1 SAYFA A4 FÖYÜ) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown(
                "📄 **A4 Çıktı Düzeni:** 15 sorunun tamamı çift sütunlu düzen sayesinde **TAM 1 TEK A4 SAYFASINA** sığacak şekilde dizayn edilmiştir.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_sinav, secilen_ders, ogrenci_adi)
            st.download_button(
                label="🖨️ 15 Soruluk A4 Föyünü İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_sinav}_{secilen_ders}_15Soru_TekSayfa.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1050, scrolling=True)