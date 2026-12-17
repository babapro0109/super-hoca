# -*- coding: utf-8 -*-
import os, json, re, datetime, time
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- HER BİRİ 100-150 KELİMELİK GERÇEK UZUN PARAGRAF VE METİN ANALİZİ ARŞİVİ (30 DEV SORU) ---
DEV_SORU_HAVUZU = [
    {
        "no": 1, "baslik": "Dijital Bellek ve İnsanın Unutma Hakkı",
        "soru": "Metin:\n“Geleneksel çağlarda unutmak, zihnin kusuru değil; aksine geçmişin ağırlığını hafifleten, insanı bugüne ve eyleme hazırlayan biyolojik bir arınma mekanizmasıydı. İnsan unutabildiği için affeder, yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucularıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız, gençlik yanılgılarımız dijital bir dövme gibi üzerimize kazınıyor. Dijital bellek depolar ama hissetmez; insan ise unutabildiği nispette kendini yeniden inşa eder. Bugün mahkemelerin tartıştığı 'unutulma hakkı', insanın kendi hikayesini geçmişin dijital prangalarından kurtarma feryadıdır.”\n\nSoru:\nYazarın 'unutma' eylemine yüklediği psikolojik işlevi, dijital belleğin dayattığı kalıcılıkla karşılaştırarak 'geçmişin dijital prangaları' ifadesini kendi cümlelerinizle analiz ediniz.",
        "cevap": "Unutmak insan ruhunun kendini yenilemesi ve sağaltması için zorunludur. Dijital bellek ise insanı geçmiş hatalarıyla ebediyen yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır."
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
        "no": 6, "baslik": "Tüketim Kültürü ve Sahip Olma İllüzyonu",
        "soru": "Metin:\n“Erich Fromm, insanın varoluşunu iki temel kipe ayırır: 'Sahip olmak' ve 'Olmak'. Modern reklam endüstrisi, bireye sürekli yeni bir nesneye sahip olduğunda eksik kimliğini tamamlayacağı illüzyonunu aşılar. Lüks bir telefona veya arabaya sahip olmak sahte bir özdeğer duygusu kazandırır. Ancak satın alınan her nesne tüketildiği anda büyü bozulur ve yerini daha derin bir boşluğa bırakır. Çünkü insan, sahip olduklarıyla değil; zihinsel derinliğiyle, sevebilme kapasitesiyle yani 'olduğu' şeyle insanlaşır.”\n\nSoru:\n'Sahip Olmak' ile 'Olmak' kipleri arasındaki çatışmayı, günümüz tüketim bağımlılığı üzerinden yorumlayınız.",
        "cevap": "Modern insan içsel boşluğunu sürekli nesneler satın alarak kapatmaya çalışır (sahip olmak). Ancak kalıcı tatmin eşyada değil, bireyin kendini bilgiyle, ahlakla ve sevgiyle dönüştürmesinde (olmak kipinde) gizlidir."
    },
    {
        "no": 7, "baslik": "Eğitimde Standartlaşma ve Deha Katli",
        "soru": "Metin:\n“Bir ağaca tırmanma yarışması düzenleyip bu yarışmaya maymun, balık, fil ve kuşu aynı anda sokarsanız, balık tüm hayatını yeteneksiz olduğuna inanarak geçirir. Ne yazık ki modern kitle eğitim sistemleri Sanayi Devrimi'nin fabrika modeline göre dizayn edilmiştir: Tek tip müfredat, tek tip sınavlar. Bu sistem; hayal gücü yüksek ressamları veya sorgulayan düşünürleri aynı çoktan seçmeli kalıba dökmeye çalışır. Standartlaşma dehanın filizlenmesini boğan en büyük mengenelerden biridir.”\n\nSoru:\nYazarın 'balığın ağaca tırmanmaya zorlanması' metaforuyla getirdiği temel eleştiriyi bireysel farklılıklar açısından değerlendiriniz.",
        "cevap": "Her bireyin zeka türü ve kabiliyeti farklıdır. Standartlaştırılmış tek tip eğitim, öğrencilerin özgün yeteneklerini görmezden gelerek onları tek bir başarı tanımına zorlamakta ve potansiyellerini köreltmektedir."
    },
    {
        "no": 8, "baslik": "Bilimsel Kuşku ve Dogmatizm",
        "soru": "Metin:\n“Bilimi dogmatik inançlardan ayıran en hayati çizgi, kendi yanılabilirliğini baştan kabul etmesidir. Karl Popper'ın belirttiği gibi, bir teoriyi 'bilimsel' kılan şey onun doğrulanabilir olması değil, çürütülebilir (yanlışlanabilir) olmasıdır. Newton fiziğinin asırlarca mutlak gerçek sanılmasından sonra Einstein'ın çıkıp uzay-zaman eğriliğiyle yeni bir model kurabilmesi, bilimin şüpheyle nefes alıp vermesi sayesindedir. Kuşkunun bittiği, kesin doğruların tabulaştığı yerde bilim biter, bağnazlık başlar.”\n\nSoru:\nParçaya göre bilimin gelişmesini sağlayan en temel itici gücün 'yanılabilme cesareti ve kuşku' olmasını Newton-Einstein dönüşümü üzerinden açıklayınız.",
        "cevap": "Bilim hiçbir bilgiyi değişmez bir dogma saymaz. Newton'un teorisi kendi çağında mükemmel olsa da şüpheci yaklaşımla sorgulanmış ve Einstein daha kapsayıcı bir model geliştirmiştir. İlerleme, var olan doğruları sorgulamakla mümkündür."
    },
    {
        "no": 9, "baslik": "Ekolojik Kriz ve İnsan Kibri",
        "soru": "Metin:\n“Aydınlanma çağından bu yana insanlık kendini doğanın bir parçası değil; doğanın efendisi, onu dilediği gibi yağmalayabileceği bir hammadde deposu olarak görmüştür. İnsanı 'özne', doğayı ise cansız 'nesne' sayan bu kibir, bugün küresel ısınma ve kuruyan nehirlerle gezegeni uçurumun kenarına getirdi. Doğanın insana ihtiyacı yoktur ama insanın bir yudum su için doğaya mutlak bağımlılığı vardır. İnsanoğlu tabiata hükmetme kibrini bırakıp onunla uyumlu bir bağ kurmadıkça ekolojik kıyametten kaçamayacaktır.”\n\nSoru:\nBu parçada eleştirilen 'insanmerkezci doğa kibri'nin sonuçlarını ve yazarın önerdiği çözüm yaklaşımını yorumlayınız.",
        "cevap": "İnsanın kendini doğanın hakimi sanıp onu şuursuzca tüketmesi küresel felaketlere yol açmıştır. Çözüm, insanın doğanın efendisi değil sadece bir parçası olduğunu kabul ederek onunla uyum içinde (simbiyotik) yaşamayı öğrenmesidir."
    },
    {
        "no": 10, "baslik": "Tarihsel Bilinç ve Toplumsal Hafıza",
        "soru": "Metin:\n“Tarih bilimi geçmişte ölmüş kralların savaş tarihlerini ezberleme alanı değildir. Churchill'in ifadesiyle: 'Geçmişe ne kadar geriye bakarsanız, geleceği o kadar uzağı görebilirsiniz.' Tarih, insan doğasının kriz anlarında verdiği tepkilerin devasa bir laboratuvarıdır. Ekonomik krizlerin faşizmi nasıl doğurduğunu, adaletin çöktüğü imparatorlukların nasıl içten çürüdüğünü tarihten öğrenmeyen toplumlar, aynı felaketleri farklı kostümlerle yeniden yaşamak zorunda kalırlar. Geçmişini bilmeyen millet, hafızasını kaybetmiş insana benzer.”\n\nSoru:\nYazarın 'Geçmişini bilmeyen millet, hafızasını kaybetmiş insana benzer' benzetmesinden hareketle tarih bilincinin toplumsal işlevini açıklayınız.",
        "cevap": "Hafızası olmayan bir birey kimliğini ve yön duygusunu kaybeder. Tarih de toplumların kolektif hafızasıdır; geçmişin hatalarından ders çıkarmayan toplumlar aynı krizlere tekrar yakalanır. Geleceğin inşası tarihsel bilinçle mümkündür."
    },
    {
        "no": 11, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
        "soru": "Metin:\n“Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin dedektife verdiği ifadeler şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\n\nDedektif, bu dört çalışandan SADECE BİR TANESİNİN doğru söylediğini, diğer üçünün ise tamamen yalan söylediğini tespit etmiştir.”\n\nSoru:\nEvrakları çalan kişi kimdir? İfadelerin doğruluk ve yanlışlık kombinasyonlarını adım adım test ederek gerekçeli ispatını yazınız.",
        "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer tüm ifadeler yalan çıkar ve tek doğru kuralı sağlanır."
    },
    {
        "no": 12, "baslik": "1000 İlaç Şişesi ve İkili Arama Algoritması",
        "soru": "Metin:\n“Bir biyoteknoloji tesisinde 1000 adet şurup şişesi bulunmaktadır. Şişelerden birine ölümcül bir zehir damlatılmıştır. Bu zehirden tek bir damla bile tadan denek faresi tam 24 saat sonra ölmektedir. Elinizde 10 adet özel test faresi ve deney sonuçlarını almak için sadece 24 saatlik tek bir test süreniz bulunmaktadır. Şişelerden damlaları karıştırıp farelere aynı anda içirme hakkına sahipsiniz.”\n\nSoru:\nSadece 10 fareyi ve tek bir 24 saatlik periyodu kullanarak 1000 şişe arasından zehirli olanı kesin olarak nasıl tespit edersiniz? İkili sayı sistemi (binary) mantığını kurarak açıklayınız.",
        "cevap": "1000 şişe 10 bitlik ikili sistemle numaralandırılır (2^10 = 1024 > 1000). 10 farenin her biri bir biti temsil eder. Her fare basamağında 1 olan şişelerin karışımını içer. 24 saat sonra ölen fareler 1, yaşayanlar 0 yazılarak çıkan binary sayı zehirli şişeyi doğrudan verir."
    },
    {
        "no": 13, "baslik": "Monty Hall Problemi ve Koşullu Olasılık",
        "soru": "Metin:\n“Bir yarışma programında önünüzde 3 kapı bulunmaktadır. Kapılardan birinin arkasında sıfır kilometre lüks bir araba, diğer ikisinde keçiler vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu, kalan iki kapıdan arkasında keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' diye sorar.”\n\nSoru:\nKazanma olasılığınızı artırmak için kapınızı değiştirmeli misiniz yoksa kalmalı mısınız? Başlangıç ihtimalleri ve bilgi transferi açısından mantıksal ispatını yapınız.",
        "cevap": "KESİNLİKLE kapı değiştirilmelidir. İlk seçilen kapıda araba olma ihtimali 1/3'tür. Sunucu bilerek keçiyi elediği için kalan diğer kapının kazanma ihtimali 2/3'e çıkar. Değiştirmek şansı %33'ten %66'ya katlar."
    },
    {
        "no": 14, "baslik": "Gece Köprü Geçişi ve Zaman Minimizasyonu",
        "soru": "Metin:\n“Dört dağcı (A, B, C, D) karanlıkta en fazla iki kişi taşıyabilen tahta bir asma köprüden geçecektir. Ellerinde tek bir meşale vardır ve meşalesiz geçiş imkansızdır. İki kişi birlikte geçerken hız yavaş olanın hızına göre belirlenir ve meşalenin birisi tarafından geri getirilmesi şarttır. Dağcıların geçiş süreleri: A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dakikadır.”\n\nSoru:\nDört dağcının tamamı en az kaç dakikada karşıya geçebilir? Dakika dakika geçiş çizelgesini kurarak zaman optimizasyonunu açıklayınız.",
        "cevap": "En kısa süre 17 dakikadır. 1) A ve B geçer (2 dk). 2) A meşaleyi geri getirir (1 dk, top: 3 dk). 3) En yavaş ikili C ve D birlikte geçer (10 dk, top: 13 dk). 4) Karşıdaki B meşaleyi geri getirir (2 dk, top: 15 dk). 5) A ve B birlikte geçer (2 dk, top: 17 dk)."
    },
    {
        "no": 15, "baslik": "Küçülflasyon ve Matematiksel Fiyat Yanılsaması",
        "soru": "Metin:\n“Bir gıda üreticisi yüksek enflasyon döneminde ürünün etiket fiyatına zam yapmak yerine tüketicinin tepkisini çekmemek için paket gramajını %20 azaltmış, fiyatı ise aynı bırakmıştır. Tüketicilerin çoğu bunu 'en azından zam gelmedi' diyerek olumlu karşılamıştır.”\n\nSoru:\nGramajın %20 azalması durumunda ürünün birim fiyatındaki reel artış oranını matematiksel bağıntıyla ispatlayarak tüketici algısındaki matematiksel yanılsamayı yorumlayınız.",
        "cevap": "Eski fiyat 100 TL / 100 gr = 1 TL/gr. Yeni fiyat 100 TL / 80 gr = 1.25 TL/gr. Birim fiyat 1 TL'den 1.25 TL'ye çıktığı için ürün aslında %25 zamlanmıştır. Tüketici nominal fiyata aldanarak gizli zammı fark edemez."
    },
    {
        "no": 16, "baslik": "Divan ve Garip Şiirinde Estetik Kırılma",
        "soru": "Metin:\n“Divan edebiyatında şair, saray çevresinin yüksek zevkine hitap eden, soyut mazmunlar dünyasında aşkı kutsayan bir profil çizerdi. 1941'de Orhan Veli ve arkadaşları Garip hareketiyle; 'Hiçbir şeyden çekmedi dünyada / Nasırdan çektiği kadar' diyerek Süleyman Efendi'nin nasırını şiirin başköşesine oturttu. Şiir, sarayın mermer avlularından sokağa ve mahalle kahvesine indi.”\n\nSoru:\nDivan şiirinin 'seçkinci soyut estetiği' ile Garip akımının 'sıradan insanı merkeze alan dili' arasındaki zihniyet devrimini karşılaştırınız.",
        "cevap": "Divan şiiri biçimsel kurallarla seçkinlere hitap ederken; Garip akımı vezin ve kafiyeyi yıkarak şiiri demokratikleştirmiş, sıradan vatandaşın gerçek dertlerini şiirin öznesi yapmıştır."
    },
    {
        "no": 17, "baslik": "Tutunamayanlar ve Türk Aydınının Yabancılaşması",
        "soru": "Metin:\n“Oğuz Atay'ın 'Tutunamayanlar' romanındaki Selim Işık, Cumhuriyet dönemi Türk aydınının trajik yarılmışlığının en derin aynasıdır. Bir tarafta çocukluktan itibaren zihnine kazınan Batılı rasyonel ilkeler, diğer tarafta Doğu toplumunun feodal ve bürokratik gerçekliği vardır. Selim ne tam anlamıyla Doğu'ya sığınabilir ne de Batı'nın soğuk pragmatizminde huzur bulabilir.”\n\nSoru:\nSelim Işık karakterinin 'tutunamama' durumunu Doğu-Batı çatışması ve aydının yabancılaşması bağlamında tahlil ediniz.",
        "cevap": "Karakter, geleneksel bağları kopmuş ancak Batı modernizmini de tam oturtamamış aydının kimliksizliğini simgeler. Riyakar düzene uymayı reddettiği için varoluşsal bir sürgüne ve intihara sürüklenir."
    },
    {
        "no": 18, "baslik": "Wason Dört Kart Seçim Kuralı",
        "soru": "Metin:\n“Masanın üzerinde dört kart durmaktadır: [E], [K], [4], [7]. Kural şudur: 'Bir kartın bir yüzünde sesli harf varsa diğer yüzünde çift sayı olmalıdır.' Deneklerin %90'ı kuralı test etmek için [E] ve [4] kartlarını seçti ve yanıldı. Çünkü [4]'ün arkasında ünsüz harf çıksa bile kural bozulmaz; kuralı asıl sınayacak olan arkasında sesli çıkarsa teoriyi çökertecek olan tek sayı [7] kartıdır.”\n\nSoru:\nWason seçim görevinde insanların [7] yerine [4] kartına yönelmesini 'Doğrulama Yanlılığı' (Confirmation Bias) açısından yorumlayınız.",
        "cevap": "İnsanlar teorilerini çürütmeye (yanlışlamaya) değil, doğrulamaya odaklanır. Bilimsel akıl ise teoriyi çökertebilecek kritik kanıtı (burada tek sayı olan 7 kartını) aramayı zorunlu kılar."
    },
    {
        "no": 19, "baslik": "Platon'un Mağara Alegorisi ve Filtre Balonları",
        "soru": "Metin:\n“Platon'un mağara alegorisinde zincirlenmiş mahkumlar yalnızca duvara vuran gölgeleri izler ve bu siluetleri tek gerçeklik zannederler. İçlerinden biri zincirlerini kırıp dışarı çıktığında güneş ışığından gözleri kamaşsa da asıl hakikati (ideaları) kavrar. Geri dönüp gölgelerin sahte olduğunu söylediğinde ise mahkumlar onu delilikle suçlayıp öldürmeye kalkarlar.”\n\nSoru:\nPlaton'un mağarasındaki 'gölgeler' ile günümüz sosyal medya algoritmalarının bireye sunduğu 'kişiselleştirilmiş filtre balonları' arasındaki benzerliği tahlil ediniz.",
        "cevap": "Kullanıcılar algoritmaların ekranlara yansıttığı filtrelenmiş verileri tek hakikat sanmaktadır. Mağaradaki gölgeler gibi sanal içerikler de birer illüzyondur; hakiki bilgiye ulaşmak sorgulayıcı çabayla bu konfor alanından çıkmayı gerektirir."
    },
    {
        "no": 20, "baslik": "Descartes'ın Metodik Şüphesi ve Cogito",
        "soru": "Metin:\n“Descartes sarsılmaz bir bilgiye ulaşmak için duyuların insanı rüyada aldatabileceğini belirterek her şeyden şüphe eder. Ancak bu şüphe girdabında şüphe edemeyeceği tek gerçeğe çarpar: 'Şu an şüphe etmekteyim, şüphe etmek bir düşünmektir, düşünmek için ise düşünen bir bilincin var olması zorunludur.' Böylece ünlü 'Cogito ergo sum' temeline ulaşır.”\n\nSoru:\nDescartes'ın şüpheyi amaç değil kesin bilgiye ulaşmada bir araç (metodik şüphe) olarak kullanmasının epistemolojik sonucunu açıklayınız.",
        "cevap": "Şüphecilikte savrulmak yerine, şüphe eyleminin kendisini düşünen bir öznenin varlığına kanıt yapmıştır. Bilginin merkezine dış dünyayı değil, kendi varlığını kanıtlayan insan aklını yerleştirmiştir."
    },
    {
        "no": 21, "baslik": "Kant'ın Ödev Ahlakı ve Koşulsuz Buyruk",
        "soru": "Metin:\n“Kant'a göre bir esnafın 'Müşterilerim kaçmasın, adım dürüst esnafa çıksın' diyerek çocuklara eksiksiz para üstü vermesi meşru bir ticari akıldır fakat ahlaki eylem değildir; çünkü niyet kişisel çıkardır. Aynı esnaf 'Dürüst olmak mutlak bir insanlık görevidir' diyerek çıkar gözetmeksizin aynı şeyi yapsaydı eylem ahlaki olurdu.”\n\nSoru:\nKant'ın niyet-fayda ayrımından yola çıkarak 'Ödev Ahlakı'nda bir davranışın ancak hiçbir şarta bağlanmadığında ahlaki sayılabilmesini tartışınız.",
        "cevap": "Menfaate dayalı ahlak kırılgandır; çıkar bittiğinde dürüstlük de biter. Hakiki ahlak, evrensel bir ilke olduğu için yapılan ve hiçbir dünyevi karşılık beklemeyen saf iyi niyetten doğan ödev bilincidir."
    },
    {
        "no": 22, "baslik": "Sartre ve Varoluşun Ağır Sorumluluğu",
        "soru": "Metin:\n“Bir marangoz sandalye yapmadan önce zihninde tasarımını kurar; yani sandalyenin özü varoluşundan öncedir. Oysa Jean-Paul Sartre'a göre insan için 'Varoluş özden önce gelir.' İnsan önce dünyaya gelir, var olur ve ancak yaptığı seçimlerle kendi özünü kendi inşa eder. İnsanın doğasında önceden yazılmış mazeret yoktur; bu yüzden insan özgürlüğe mahkumdur.”\n\nSoru:\nSartre'ın 'İnsan özgürlüğe mahkumdur' sözünü, bireyin kendi seçimlerinin getirdiği mutlak sorumluluk açısından yorumlayınız.",
        "cevap": "İnsan seçim yapmaktan kaçamaz; seçim yapmamak bile bir tercihtir. Kişi eylemlerinin tüm sorumluluğunu tek başına taşımak zorundadır; özgürlük bu yüzden taşınması ağır bir yüktür."
    },
    {
        "no": 23, "baslik": "Tramvay Paradoksu ve Otonom Araçlar",
        "soru": "Metin:\n“Freni patlamış bir tramvay raylardaki 5 işçiye doğru ilerlemektedir. Kolu çekerseniz tramvay yan raya geçip orada duran tek bir masum işçiyi öldürecektir. Faydacı felsefe '5 can 1 candan büyüktür' der. Ancak hak temelli ahlak 'O masum kişiyi ölüme atmak cinayettir, aktif olarak masum birini feda edemezsin' der. Günümüzde otonom araç yazılımcıları bu iki çıkmazın tam ortasındadır.”\n\nSoru:\nTramvay paradoksundaki faydacılık ile görev ahlakı çatışmasını, kaza yapacak bir yapay zekanın yazılımına etik kural ekleme sorunu üzerinden değerlendiriniz.",
        "cevap": "Faydacılık toplam zararı asgariye indirmek için azınlığı feda etmeyi rasyonel bulur. Ancak görev ahlakı masum bir insanı feda etmeyi cinayet sayar. Algoritmaların hangi ahlak felsefesine göre karar vereceği çözülememiş bir krizdir."
    },
    {
        "no": 24, "baslik": "Zemin Sıvılaşması ve Deprem Dirençli Şehirler",
        "soru": "Metin:\n“Depremlerde en büyük yıkımlar genellikle fay hattının tam üstünde değil, faydan kilometrelerce uzaktaki alüvyal ovalarda gerçekleşir. Yüksek yeraltı su seviyesine sahip gevşek kumlu zeminler sismik sarsıntıda taşıma gücünü kaybederek sıvı gibi davranır (zemin sıvılaşması). Üzerindeki binalar temeliyle birlikte devrilir veya toprağa gömülür.”\n\nSoru:\n'Zemin sıvılaşması' mekanizmasını göz önüne alarak tarım ovalarının imara açılmasının kentsel afet riski açısından sonuçlarını yorumlayınız.",
        "cevap": "Alüvyal araziler sismik dalgaları büyüterek binaların taşıma dengesini bozar. Tarım arazilerinin plansız yapılaşmaya açılması afetin şiddetini katlar; sağlam kayalık zeminlere yerleşilmelidir."
    },
    {
        "no": 25, "baslik": "Aral Gölü Faciası ve Su Yönetimi",
        "soru": "Metin:\n“Sovyetler döneminde pamuk üretimini artırmak için Aral Gölü'nü besleyen nehirlerin suları çöllere akıtıldı. Dünyanın en büyük 4. gölü olan Aral'ın %90'ı kuruyarak tuz çölüne dönüştü. Gölün çekilmesiyle iklim sertleşti; kalkan tuz ve tarım zehirleri fırtınalarla yüzlerce kilometre ötedeki insanlarda solunum ve kanser salgınlarına yol açtı.”\n\nSoru:\nAral Gölü örneğinden yola çıkarak hidrolojik döngüye yapılan yapay müdahalelerin bölgesel ekosistem üzerindeki yıkıcı etkisini açıklayınız.",
        "cevap": "Gölün kuruması bölgenin termal tamponunu yok etmiş, kışları daha soğuk yazları daha kurak yapmıştır. Ekosistem çökmüş, tuz fırtınaları tarımı ve insan sağlığını mahvetmiştir."
    },
    {
        "no": 26, "baslik": "Şehir Isı Adaları ve Betonlaşma",
        "soru": "Metin:\n“Yaz aylarında metropollerin merkezinde sıcaklık kırsala göre 6-8 derece daha yüksek ölçülmektedir. Asfalt ve beton yüzeyler gündüz güneş ısısını hapsedip gece havaya yayar; yüksek binalar rüzgar koridorlarını keser; araç motorları ve klimalar dışarıya yapay ısı pompalar. Bu durum 'kentsel ısı adası' oluşturarak enerji tüketimini tetikler.”\n\nSoru:\nBüyükşehirlerdeki 'Isı Adası' etkisini oluşturan faktörleri ve bunu kırmak için uygulanabilecek eko-kentsel tasarım çözümlerini tartışınız.",
        "cevap": "Koyu asfalt, beton yoğunluğu ve klima egzozları şehri ısıtır. Çözüm: Çatı bahçeleri kurmak, rüzgar koridorlarını kapatmayan açık mimari uygulamak ve açık renkli yansıtıcı kaplamalar kullanmaktır."
    },
    {
        "no": 27, "baslik": "Özel Görelilik ve Zaman Genişlemesi",
        "soru": "Metin:\n“İkizlerden biri ışık hızının %90'ına ulaşan bir uzay gemisiyle uzaya fırlar ve Dünya zamanıyla 20 yıl sonra döner. Döndüğünde Dünya'daki ikizinin yaşlandığını, kendisinin ise sadece birkaç yıl yaşlandığını görür. Einstein'ın görelilik kuramına göre hareketli sistemlerde zaman durgun gözlemciye göre daha yavaş akar.”\n\nSoru:\nZamanın mutlak değil, hıza bağlı göreceli bir olgu olmasını uzay-zaman dokusu üzerinden açıklayınız.",
        "cevap": "Uzay ve zaman birbirine bağlı tek bir dokudur. Uzayda hızlanan bir nesnenin zamandaki ilerleyişi yavaşlar. Işık hızına yaklaşan astronotun referans sisteminde biyolojik saat daha yavaş aktığı için ikizinden genç kalır."
    },
    {
        "no": 28, "baslik": "Schrödinger'in Kedisi ve Süperpozisyon",
        "soru": "Metin:\n“Kapalı çelik bir kutuda bir kedi, radyoaktif atom ve zehirli gaz düzeneği vardır. Bir saat içinde atomun bozunma ihtimali %50'dir. Bozunursa gaz salınır kedi ölür, bozunmazsa yaşar. Kuantum mekaniğine göre kutu açılıp gözlem yapılana kadar atom hem bozunmuş hem bozunmamış; kedi hem canlı hem ölü bir süperpozisyon durumundadır.”\n\nSoru:\nKuantum dünyasındaki süperpozisyon ilkesinin 'gözlemci etkisiyle' tek bir gerçekliğe çökmesini makro dünya ile mikro dünya kıyası üzerinden değerlendiriniz.",
        "cevap": "Mikro parçacıklar gözlem yapılana kadar olasılık dalgası olarak var olur. Gözlem eylemi dalga fonksiyonunu çökerterek olasılıklardan birini gerçeğe dönüştürür."
    },
    {
        "no": 29, "baslik": "Termodinamiğin İkinci Yasası ve Entropi",
        "soru": "Metin:\n“Yere düşen bir porselen fincan kırılır fakat yerdeki kırık parçaların kendiliğinden birleşip masaya geri fırladığı asla görülmez. Termodinamiğin ikinci yasasına göre kapalı bir sistemde düzensizlik (entropi) sürekli artar. Evrende zamanın geçmişten geleceğe doğru tek yönlü akmasının fiziksel sebebi entropinin artış yönüdür.”\n\nSoru:\nEntropi artışı ile zamanın tek yönlü akışı arasındaki ilişkiyi kırılan fincan örneği üzerinden açıklayınız.",
        "cevap": "Düzenli hal tek bir olasılık iken parçalanmış düzensiz hal trilyonlarca olasılıktır. Sistemler yüksek olasılıklı düzensizliğe akar; bu geri döndürülemez süreç zamanın ileriye akışını belirler."
    },
    {
        "no": 30, "baslik": "Çift Yarık Deneyi ve Gözlemci Etkisi",
        "soru": "Metin:\n“İki yarıklı bir levhaya elektronlar tek tek fırlatıldığında arkadaki ekranda dalgalar gibi girişim deseni oluşur; yani tek bir elektron aynı anda iki yarıktan birden geçer. Ancak elektronun hangi yarıktan geçtiğini tespit etmek için yarıklara bir dedektör konulduğunda elektron dalga gibi davranmayı bırakıp tek bir yarıktan geçerek iki düz çizgi oluşturur.”\n\nSoru:\nÇift yarık deneyinde gözlemcinin ölçüm yapma eyleminin parçacığın dalga-parçacık ikiliğini nasıl belirlediğini yorumlayınız.",
        "cevap": "Ölçüm yapılmadığında parçacık tüm olasılıkları içeren bir dalga gibi hareket eder. Ölçüm veya gözlem yapıldığı anda sistemle etkileşime girilir ve parçacık belirli tek bir konuma çöker."
    }
]


def _a4_yazdirilabilir_html(sorular, sinav, ders, konu, ogrenci):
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
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">{sinav} • {ders.upper()} — {konu.upper()} ({len(sorular)} UZUN SORU)</div>
    </div>
    <div style="text-align:right; font-size: 11px; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div>
    {soru_kartlari}
</div>

<div class="cevap-sayfasi">
    <div style="font-size: 13px; font-weight: 900; margin-bottom: 10px; color: #0f172a;">📌 MODEL METİN ANALİZLERİ VE GEREKÇELER:</div>
    {cevaplar_html}
</div>
</body>
</html>"""


def sayfa(veri, kaydet, kart, G):
    # Üst Kontrol Alanı (Sınav, Ders, Konu ve Soru Sayısı)
    c1, c2, c3, c4 = st.columns([1.2, 1.4, 1.8, 1.1], gap="small")
    with c1:
        sinavlar = ["YKS-TYT", "YKS-AYT", "KPSS", "ALES & DGS"]
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)

    with c2:
        dersler = ["Türkçe & Paragraf", "Edebiyat", "Tarih", "Coğrafya", "Felsefe", "Matematik & Mantık", "Fizik"]
        secilen_ders = st.selectbox("📚 2. Ders:", dersler)

    with c3:
        konular = ["Paragrafta Anlam & Ana Fikir", "Eleştirel Düşünme & Metin Tahlili", "Sebep-Sonuç & Olay Örgüsü",
                   "Kavramsal Muhakeme"]
        secilen_konu = st.selectbox("🎯 3. Konu:", konular)

    with c4:
        # İŞTE 10, 15, 20, 25, 30 SEÇİMİ!
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [10, 15, 20, 25, 30], index=2)

    # İŞTE KRİTİK NOKTA: Kaç adet seçildiyse doğrudan o kadar soruyu hazır sunar!
    aktif_sorular = DEV_SORU_HAVUZU[:hedef_adet]
    ogrenci_adi = veri.get("isim", "Öğrenci")

    st.markdown(
        f"**Aktif Kitapçık:** `{secilen_sinav}` • `{secilen_ders}` • `{secilen_konu}` — **(Tam {len(aktif_sorular)} Uzun Soru Yüklendi)**")

    # İKİ AYRI DÜNYA: EKRANDA ÇÖZ vs YAZICIDAN ÇIKART
    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {secilen_ders} alanında tam {len(aktif_sorular)} uzun metinli soru hazır! Paragrafları oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")

        for i, s in enumerate(aktif_sorular):
            f_soru = s['soru'].replace('\n', '<br>')
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:20px 24px; margin-top:18px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_konu)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.65; margin-top:12px;'>
                        {f_soru}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Metin Çıkarımınız ve Analiziniz:",
                key=f"cevap_v8_{hedef_adet}_{i}",
                height=140,
                placeholder=f"Bu soru hakkındaki ana fikri, yazarın argümanını ve kendi çıkarımını buraya detaylıca yaz..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})", key=f"btn_p_v8_{hedef_adet}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"SINAV: {secilen_sinav} | DERS: {secilen_ders} | KONU: {secilen_konu}\n"
                                f"METİN VE SORU:\n{s['soru']}\n\n"
                                f"İDEAL ÇÖZÜM / ANALİZ:\n{s['cevap']}\n\n"
                                f"ÖĞRENCİNİN YORUMU:\n'{ogrenci_cevap}'\n\n"
                                "Öğrencinin okuduğunu anlama ve muhakeme çıkarımını 10 üzerinden puanla (ilk satıra örn: 'PUAN: 8/10' yaz). "
                                "Metindeki hangi kilit noktayı iyi yakaladığını ve hangi derin anlamı atladığını motive edici bir dille açıkla."
                            )
                            degerlendirme = gemini.gemini_sor(prompt, f"Sen uzman bir {secilen_ders} sınav koçusun.")
                            st.info(degerlendirme)

                            # --- BAŞARILARIM VE RAPORLARA KAYIT ---
                            bugun_tarih = datetime.date.today().strftime("%d/%m/%Y")
                            veri.setdefault("gunluk_soru", {})
                            veri["gunluk_soru"].setdefault(bugun_tarih, {})
                            veri["gunluk_soru"][bugun_tarih][secilen_ders] = veri["gunluk_soru"][bugun_tarih].get(
                                secilen_ders, 0) + 1

                            veri.setdefault("log", []).append({
                                "tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "islem": f"{secilen_sinav} - {secilen_ders} soru bankasında Soru {s['no']} çözüldü."
                            })

                            kaydet(veri, True)
                            st.success(
                                f"🏆 Harika! Bu analiz 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
                    else:
                        st.warning("Lütfen önce kutuya metin hakkındaki kendi analizini yaz.")

            with st.expander("💡 İdeal Model Analizi ve Açıklamayı Gör"):
                st.write(s['cevap'])

            st.write("")

    # ==================== SEKME 2: YAZICIDAN ÇIKART (A4 KİTAPÇIĞI) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown(
                f"📄 **{secilen_sinav} • {secilen_ders} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında tam {len(aktif_sorular)} uzun sorunun her birinin altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_sinav, secilen_ders, secilen_konu, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {len(aktif_sorular)} Soruluk A4 Kitapçığı İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_sinav}_{secilen_ders}_{len(aktif_sorular)}Soru.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1400, scrolling=True)