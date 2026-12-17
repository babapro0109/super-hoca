```python
# -*- coding: utf-8 -*-
import os, json, re, datetime
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- TÜM BRANŞLAR İÇİN TAM 10'AR ADET UZUN METİNLİ OKUDUĞUNU ANLAMA VE ANALİZ SORUSU ---
VARSAYILAN_SORU_HAVUZU = {
    "Türkçe & Paragraf": [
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
        }
    ],

    "Edebiyat": [
        {
            "no": 1, "baslik": "Divan ve Garip Şiirinde Estetik Kırılma",
            "soru": "Metin:\n“Divan edebiyatında şair, saray çevresinin yüksek zevkine hitap eden, soyut mazmunlar dünyasında aşkı ve sevgiliyi adeta kutsayan bir sanatkar profili çizerdi. Sevgilinin boyu servi, kirpikleri oktur; günlük hayatın tozu bu şiire asla sızamazdı. Oysa 1941'de Orhan Veli, Oktay Rifat ve Melih Cevdet'in başlattığı Garip hareketi; 'Hiçbir şeyden çekmedi dünyada / Nasırdan çektiği kadar' diyerek Süleyman Efendi'nin nasırını şiirin başköşesine oturttu. Şiir, sarayın mermer avlularından fırlayıp mahallenin kahvehanesine, tramvay biletçisinin yanına indi.”\n\nSoru:\nDivan şiirinin 'seçkinci soyut estetiği' ile Garip akımının 'sıradan insanı merkeze alan sokağın dili' arasındaki zihniyet devrimini şiir anlayışları üzerinden karşılaştırınız.",
            "cevap": "Divan şiiri biçimsel kusursuzluk ve soyut bir aşk anlayışıyla saray elitlerine hitap ederken; Garip akımı vezin, kafiye ve söz sanatlarını reddederek şiiri demokratikleştirmiş, sokaktaki sıradan vatandaşın gerçek dertlerini şiirin öznesi yapmıştır."
        },
        {
            "no": 2, "baslik": "Tutunamayanlar ve Türk Aydınının Kimlik Bunalımı",
            "soru": "Metin:\n“Oğuz Atay'ın 'Tutunamayanlar' romanındaki Selim Işık ve Turgut Özben karakterleri, Cumhuriyet dönemi Türk aydınının trajik yarılmışlığının en derin aynasıdır. Bir tarafta çocukluktan itibaren zihnine kazınan Batılı rasyonel ilkeler, diğer tarafta içine doğduğu Doğu toplumunun duygusal, feodal ve bürokratik gerçekliği vardır. Selim ne tam anlamıyla Doğu'ya sığınabilir ne de Batı'nın soğuk pragmatizminde huzur bulabilir. Bu çift taraflı köksüzlük, onu toplumun ikiyüzlü ahlakına uyum sağlayamayan, 'tutunamayan' ve sonunda intihara sürüklenen bir zihinsel sürgüne dönüştürür.”\n\nSoru:\nSelim Işık karakterinin 'tutunamama' durumunu, Doğu-Batı medeniyet çatışması ve Türk aydınının yabancılaşması bağlamında tahlil ediniz.",
            "cevap": "Karakter, geleneksel bağları kopmuş ancak Batı modernizmini de tam içselleştirememiş aydının kimliksizliğini simgeler. Toplumun riyakar düzenine uyum sağlamayı reddettiği için varoluşsal bir sürgüne ve yalnızlığa mahkum olur."
        },
        {
            "no": 3, "baslik": "Tanzimat Romanında Bihruz Bey ve Züppeleşme",
            "soru": "Metin:\n“Recaizade Mahmut Ekrem'in 'Araba Sevdası' romanındaki Bihruz Bey, Tanzimat sonrası Osmanlı toplumunda ortaya çıkan yüzeysel Batılılaşmanın en keskin karikatürüdür. Fransızca birkaç yarım yamalak kelimeyi konuşmasına serpiştirmeyi, alafranga giyinmeyi ve Çamlıca'da süslü arabasıyla tur atmayı medeniyet zanneden Bihruz; kendi kültüründen utanırken Batı'nın da sadece tüketim kalıplarını taklit eder. Roman, bilgi ve felsefeden yoksun bir Batılılaşma taklidinin bireyi nasıl gülünç ve savunmasız bir mirasyediye dönüştürdüğünü sergiler.”\n\nSoru:\nBihruz Bey tipi üzerinden Tanzimat yazarlarının Osmanlı modernleşmesindeki 'biçimsel öykünme ve kültür yozlaşması' eleştirisini değerlendiriniz.",
            "cevap": "Yazar, Batı'nın bilim, ahlak ve rasyonalizmini almak yerine sadece lüks tüketim ve modasını taklit eden 'alafranga züppe' tipini eleştirir; köklerinden kopuk yüzeysel taklitçiliğin yıkıcı sonuçlarını gösterir."
        },
        {
            "no": 4, "baslik": "Yeni Lisan Hareketi ve Ulus-Devlet İnşası",
            "soru": "Metin:\n“1911 yılında Selanik'te çıkarılan Genç Kalemler dergisinde Ömer Seyfettin ve Ziya Gökalp'in öncülüğünde ilan edilen 'Yeni Lisan' makalesi, sadece edebi bir manifesto değil; yıkılmakta olan bir imparatorluktan yeni bir ulus-devlet doğurmanın dilsel haritasıdır. Yüzyıllardır aydınların yazdığı ağdalı Osmanlıca ile halkın konuştuğu sade Türkçe arasındaki uçurum, toplumu iki ayrı millete bölmüştü. Yeni Lisan, Arapça ve Farsça gramer kurallarını atıp İstanbul halk Türkçesini yazı dili yaparak millet bilincinin harcını karmıştır.”\n\nSoru:\n'Yeni Lisan' hareketinin dilde yaptığı sadeleşme hamlesinin, milli birlik ve ortak kültürel kimlik inşasındaki rolünü açıklayınız.",
            "cevap": "Aydın ile halk arasındaki dil kopukluğunu gidererek milli edebiyatın ve ortak bir ulusal bilincin doğmasını sağlamıştır. Dilin millileşmesi, cumhuriyetin ilanına giden yolda en temel zihinsel zemini hazırlamıştır."
        },
        {
            "no": 5, "baslik": "İkinci Yeni ve Anlamsızlığın Anlamı",
            "soru": "Metin:\n“İkinci Yeni şairleri (İlhan Berk, Cemal Süreya, Ece Ayhan), Garip akımının aşırı basitleştirdiği sokak diline tepki olarak dili sentaksından koparmış, kelimelerin sözlük anlamlarını dağıtarak 'akıl dışı soyut imgeler' kurmuşlardır. 'Gözleri göz değil gözistan', 'güvercin curnatası' gibi kalıplarla dilin bilinen mantığını kıran bu şairler, aslında 1950'li yılların tekdüzeleşen, baskıcı siyasal ve toplumsal atmosferinde bireyin içsel çığlığını ve boğuntusunu konvansiyonel dille anlatılamayacağı için bu yola başvurmuşlardır.”\n\nSoru:\nİkinci Yeni'nin dili deforme ederek anlamsal kapalılığa sığınmasının arkasındaki bireysel ve dönemsel gerekçeleri tahlil ediniz.",
            "cevap": "Dönemin boğucu siyasi ve sosyal atmosferinde düz anlatımın yetersiz kalması, şairleri soyut imgelere ve bilinçaltına yöneltmiştir. Dili bozarak kurulu düzenin mantığına başkaldırmış ve varoluşsal sıkıntılarını kapalı bir üslupla ifade etmişlerdir."
        },
        {
            "no": 6, "baslik": "Toplumcu Gerçekçilik ve Çukurova Gerçeği",
            "soru": "Metin:\n“Yaşar Kemal'in 'İnce Memed'inde dağlara çıkan Memed, yalnızca zalim Abdi Ağa'ya kurşun sıkan bir eşkıya değildir; yüzyıllardır Toros köylüsünün topraksızlığa, feodal zulme ve sömürüye karşı birikmiş kolektif öfkesinin ete kemiğe bürünmüş destansı bir simgesidir. Roman, Türk edebiyatında romantik köy güzellemelerini yıkmış; ağa-köylü, jandarma-çiftçi çatışmasını Anadolu'nun yakıcı coğrafi ve sınıfsal gerçekliğiyle birleştirerek evrensel bir adalet arayışına dönüştürmüştür.”\n\nSoru:\nİnce Memed romanındaki eşkıyalık temasının bireysel bir suç eylemi değil, sınıfsal bir başkaldırı ve adalet arayışı olmasını yorumlayınız.",
            "cevap": "Eşkıyalık feodal toprak ağalığının yarattığı hukuksuzluğa ve sömürüye karşı köylünün yegane adalet arama çaresi olarak meşrulaşır. Memed bireysel çıkarı için değil, ezilen bir halkın hürriyeti ve toprağı için isyan etmiştir."
        },
        {
            "no": 7, "baslik": "Fuzuli'de Aşkın Metafizik Dönüşümü",
            "soru": "Metin:\n“Fuzuli'nin 'Leyla ile Mecnun' mesnevisinde Mecnun'un çöldeki serüveni, basit bir kavuşamayan aşık hikayesi değildir; ruhun maddeden manaya, kesretten vahdete (birlikte çokluktan tekliğe) doğru yaptığı çetin bir tasavvufi seyrüsülüktür. Çölde vahşi hayvanlarla dost olan, kendi bedenini unutan Mecnun'un karşısına sonunda kanlı canlı Leyla çıktığında ona 'Benden uzak dur, sen Leyla isen benim içimdeki Leyla kimdir?' demesi, aşkın etten kemikten sıyrılıp mutlak Yaratıcı'nın cemaline dönüşümünü simgeler.”\n\nSoru:\nMecnun'un somut Leyla'yı reddedip içindeki Leyla'ya sarılmasının tasavvuftaki 'Mecazi aşktan Hakiki aşka geçiş' aşamalarıyla bağını açıklayınız.",
            "cevap": "Mecnun Leyla'nın fani suretinde Tanrı'nın mutlak güzelliğini görmüş; benliğini ve bedensel arzularını yok ederek (fena mertebesi) Yaratan'ın nurunda erimiştir. Surete takılmayı bırakıp manaya ulaşmıştır."
        },
        {
            "no": 8, "baslik": "Postmodernizmde Üstkurmaca ve Gerçekliğin İllüzyonu",
            "soru": "Metin:\n“Klasik gerçekçi roman, okura bir anahtar deliğinden gerçek hayatı izliyormuş hissi vermeyi amaçlardı. Oysa postmodern romanlarda (İhsan Oktay Anar'ın Puslu Kıtalar Atlası'nda olduğu gibi) yazar aniden araya girerek 'Şu an bir roman okuyorsunuz, ben de kahramanımı biraz sonra öldüreceğim' diyerek üstkurmaca tekniğini kullanır. Bu tutum, metnin bir ayna değil; sadece dilden ibaret kurgusal bir oyun olduğunu ilan ederek okurun gerçeklik yanılsamasını acımasızca parçalar.”\n\nSoru:\nÜstkurmaca tekniğinin klasik gerçekçiliğin 'roman hayatın aynasıdır' iddiasını nasıl tersyüz ettiğini edebiyat felsefesi açısından değerlendiriniz.",
            "cevap": "Gerçekliğin tek ve mutlak olduğu inancını yıkar; metnin dış dünyayı değil kendi kurgusal evrenini anlattığını gösterir. Yazarın sürece dahil olması, metnin yapaylığını teşhir ederek okuru eleştirel bir mesafede tutar."
        },
        {
            "no": 9, "baslik": "Servet-i Fünun Melankolisi ve Yeşil Yurt Kaçışı",
            "soru": "Metin:\n“Tevfik Fikret ve arkadaşlarının 19. yüzyıl sonunda Yeni Zelanda'ya ya da Manisa'da bir çiftliğe kaçma hayalleri (Yeşil Yurt tasarısı), Servet-i Fünun edebiyatının temel karakteristiği olan melankoli ve içe kapanışın zirvesidir. İkinci Abdülhamit döneminin sıkı denetimi altında sosyal ve siyasi meselelere dokunamayan şairler; sonbahar, yağmur, solgun güller ve kırık hayaller gibi içe dönük temalara sığınmış, gerçek dünyadan düşsel bir kaçış estetiği üretmişlerdir.”\n\nSoru:\nServet-i Fünun şairlerindeki 'kaçış psikolojisi'nin edebi temalara ve üsluba nasıl yansıdığını dönemsel koşullarla açıklayınız.",
            "cevap": "Baskıcı siyasi şartlar ve sansür yüzünden toplumsal alandan kopan şairler, düş ile gerçek çatışmasını merkeze almış; hüzünlü, içe kapanık ve son derece ağır, süslü bir dille melankolik şiirler üretmiştir."
        },
        {
            "no": 10, "baslik": "Dede Korkut'ta Alp ile Gazi Sentezi",
            "soru": "Metin:\n“Dede Korkut Kitabı, Türk kültürünün İslamiyet öncesi bozkır göçebe geleneğinden yerleşik İslami medeniyete geçiş döneminin en eşsiz kültürel belgesidir. Boy boylayan kahramanlar bir yandan at sırtında devlerle savaşan, doğa ruhlarıyla konuşan eski 'Alp' tipinin savaşçı cesaretini taşırken; diğer yandan sefere çıkarken abdest alıp namaz kılan, gaza eden 'Gazi' tipinin dini motivasyonuna bürünürler. Bu destanlar, iki farklı medeniyet dairesinin çatışmadan nasıl kaynaştığını belgeler.”\n\nSoru:\nDede Korkut anlatılarında 'Alp' tipi ile 'Gazi' tipinin kaynaşmasını Türk kültür tarihindeki geçiş dönemi özellikleri açısından yorumlayınız.",
            "cevap": "Eski Şamanist savaşçı töresi ile İslami cihat anlayışı harmanlanmıştır. Kahramanların töreye bağlılığı ile dini inançları iç içe geçerek Türk-İslam sentezinin ilk ve en sağlam edebi omurgasını oluşturmuştur."
        }
    ],

    "Tarih": [
        {
            "no": 1, "baslik": "Amasya Genelgesi ve İhtilal Çağrısı",
            "soru": "Metin:\n“22 Haziran 1919'da ilan edilen Amasya Genelgesi'nin 'Vatanın bütünlüğü, milletin bağımsızlığı tehlikededir. İstanbul Hükümeti üzerine düşen görevi yerine getirememektedir. Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddeleri, hukuksal olarak Osmanlı monarşisine karşı verilmiş örtülü bir ültimatomdur. Bu belge ile ilk kez mevcut meşru otorite gayrimeşru ilan edilmiş ve kurtuluşun kaynağı olarak saray değil, milletin iradesi işaret edilmiştir.”\n\nSoru:\nAmasya Genelgesi'nin kurtuluş savaşının amacı, gerekçesi ve yöntemini belirleyen bir 'ihtilal bildirgesi' niteliği taşımasını siyasal meşruiyet açısından tahlil ediniz.",
            "cevap": "İstanbul Hükümeti'nin acziyeti 'gerekçe', vatanın bağımsızlığı 'amaç', milletin azim ve kararı ise 'yöntem' olarak belirlenmiştir. Egemenliğin kaynağını saraydan halka transfer ederek kurulacak cumhuriyetin kurucu meşruiyetini yaratmıştır."
        },
        {
            "no": 2, "baslik": "1838 Baltalimanı ve Osmanlı İktisadi Çöküşü",
            "soru": "Metin:\n“1838 yılında İngiltere ile imzalanan Baltalimanı Ticaret Antlaşması, Mehmet Ali Paşa isyanına karşı İngiliz askeri desteğini sağlamak amacıyla verilmiş devasa bir ekonomik tavizdir. Antlaşmayla iç gümrük vergileri yabancı tüccarlar için kaldırılmış, ihracat yasakları sonlandırılmıştır. İngiliz buharlı fabrikalarının ucuz seri üretim malları Osmanlı pazarlarına sıfıra yakın vergiyle dolarken; ağır vergiler ödeyen yerli esnaf ve loncalar rekabet edemeyerek birkaç on yıl içinde tamamen iflas etmiştir.”\n\nSoru:\nBaltalimanı Antlaşması'nın Osmanlı Devleti'ni Batı'nın hammadde sağlayan ve mamul mal tüketen açık pazarına dönüştürmesini iktisadi bağımsızlık ilkesiyle değerlendiriniz.",
            "cevap": "Yerli sanayiyi koruyacak gümrük duvarları yıkılmış, lonca teşkilatı çökmüştür. Osmanlı kendi pazarının kontrolünü kaybederek Batı sanayisine hammadde satan ve işlenmiş ürün ithal eden bağımlı bir sömürge ekonomisine evrilmiştir."
        },
        {
            "no": 3, "baslik": "Coğrafi Keşifler ve Akdeniz Ticaretinin Sönüşü",
            "soru": "Metin:\n“Vasco da Gama'nın Ümit Burnu'nu dolaşarak Hindistan'a ulaşması ve Amerika kıtasının keşfi, bin yıldır dünya ticaretinin kalbi olan İpek ve Baharat yollarının güzergahını okyanuslara taşımıştır. Akdeniz limanları (Venedik, İskenderiye, İzmir) bir anda ıssızlaşırken; Lizbon, Amsterdam ve Londra zenginliğin merkezi olmuştur. Osmanlı Devleti gümrük gelirlerini kurtarmak amacıyla Avrupalı devletlere tek taraflı ticari ayrıcalıklar (kapitülasyonlar) vermek zorunda kalmıştır.”\n\nSoru:\nCoğrafi Keşiflerin Osmanlı Devleti'nin jeopolitik üstünlüğü ve vergi gelirleri üzerindeki sarsıcı etkisini ticaret yollarının değişimi üzerinden açıklayınız.",
            "cevap": "Ticaret yollarının okyanuslara kayması Osmanlı'nın ana gelir kapısı olan transit gümrük gelirlerini sıfırlamış; Akdeniz havzasındaki jeopolitik üstünlüğünü kırmış ve devleti kapitülasyon tavizlerine mecbur bırakmıştır."
        },
        {
            "no": 4, "baslik": "Fransız İhtilali ve Balkan İsyanları",
            "soru": "Metin:\n“1789 Fransız İhtilali'nin yaydığı 'her millete bir devlet' ilkesi, çok uluslu ve çok dinli Osmanlı İmparatorluğu'nun temellerine konmuş bir dinamit etkisi yaratmıştır. Rusya'nın Panslavizm politikası ve Avrupalı devletlerin kışkırtmalarıyla birleşen milliyetçilik ateşi; ilk olarak 1804'te Sırpları, ardından 1821'de Rumları ayaklandırmıştır. Osmanlı aydınlarının geliştirdiği 'Osmanlıcılık' (din farkı gözetmeksizin herkesi eşit vatandaş sayma) ideolojisi bu ayrılıkçı dalgayı durdurmaya yetmemiştir.”\n\nSoru:\nMilliyetçilik akımının çok uluslu imparatorluk yapısını parçalama sürecini Osmanlıcılık fikrinin başarısızlığı üzerinden tartışınız.",
            "cevap": "Balkan ulusları ortak bir Osmanlı kimliği yerine kendi etnik bağımsızlıklarını tercih etmiştir. Büyük güçlerin desteğini alan milliyetçi ayrılıkçılık, Osmanlı'nın eşit vatandaşlık projesini hükümsüz kılıp toprak kayıplarını hızlandırmıştır."
        },
        {
            "no": 5, "baslik": "Tanzimat Fermanı ve Hukukun Üstünlüğü",
            "soru": "Metin:\n“3 Kasım 1839'da Gülhane Parkı'nda okunan Tanzimat Fermanı ile Osmanlı Padişahı Sultan Abdülmecid; can, mal, namus emniyeti ve adil vergi dağılımı konularında hiçbir ayrım gözetmeksizin tüm tebaaya eşit güvence vermiştir. Daha da önemlisi padişah, 'Ben dahi bu kanunlara uyacağıma yemin ederim' diyerek kendi mutlak iradesini ilk kez yazılı bir yasanın altına bağlamıştır.”\n\nSoru:\nPadişahın kendi yetkilerini kanun gücüyle sınırlandırmasının Türk anayasal tarihindeki dönüm noktası değerini hukuk devleti kavramı ekseninde değerlendiriniz.",
            "cevap": "Hükümdarın keyfi otoritesinin yerini hukukun üstünlüğü ilkesi almıştır. Padişahın kanuna bağlı kalacağını taahhüt etmesi, mutlak monarşiden meşrutiyete ve demokratik anayasacılığa giden sürecin ilk resmi adımıdır."
        },
        {
            "no": 6, "baslik": "Kavimler Göçü ve Feodalitenin Doğuşu",
            "soru": "Metin:\n“Balamir komutasındaki Hunların 375 yılında Karadeniz'in kuzeyinden batıya ilerlemesi, önlerindeki Vizigot, Ostrogot ve Vandallar gibi Cermen kavimlerini domino taşı gibi Roma topraklarına itmiştir. Bu kitlesel göç dalgası Roma İmparatorluğu'nu 395'te ikiye bölmüş, Batı Roma 476'da çökmüştür. Merkezi otoritenin yok olduğu Avrupa'da can güvenliği kalmayan halk; yerel şato sahiplerinin, zırhlı şövalyelerin ve derebeylerin korumasına sığınmıştır.”\n\nSoru:\nKavimler Göçü'nün merkezi imparatorluk otoritesini yıkarak toprağa dayalı hiyerarşik 'Feodalite' rejimini nasıl kurduğunu açıklayınız.",
            "cevap": "Güvenlik açığı merkezi krallıkların yerini yerel beylerin almasına yol açmıştır. Köylülerin can güvenliği karşılığında toprağını ve hürriyetini derebeye teslim etmesiyle Avrupa'yı asırlarca yönetecek feodal düzen doğmuştur."
        },
        {
            "no": 7, "baslik": "Kuvayı Milliye'den Düzenli Orduya Geçiş",
            "soru": "Metin:\n“Yunan işgaline karşı halkın bağrından kopan Kuvayı Milliye birlikleri; işgal kuvvetlerini yıpratmış, TBMM'ye zaman kazandırmış ve milli direniş ruhunu ateşlemiştir. Ancak bu çete birlikleri belirli bir askeri disiplinden uzaktı, merkezi emir-komuta zincirini tanımıyor ve düzenli bir düşman ordusunu taarruzla söküp atacak donanıma sahip değildi. Gediz Muharebesi'ndeki başarısızlık, düzenli ordunun kurulmasını ertelenemez bir ölüm-kalım meselesine çevirmiştir.”\n\nSoru:\nKurtuluş Savaşı'nda Kuvayı Milliye birliklerinin kaldırılıp düzenli orduya geçilmesinin askeri ve siyasi zorunluluklarını açıklayınız.",
            "cevap": "Gerilla birlikleri düşmanı oyalasa da kesin zafer için yeterli değildi. Ayrıca merkezi otoriteye başkaldırmaları devlet düzenini tehdit ediyordu; taarruz gücüne sahip disiplinli bir düzenli ordu zafer için kaçınılmazdı."
        },
        {
            "no": 8, "baslik": "Lozan'da Kapitülasyonların Tavizsiz Reddi",
            "soru": "Metin:\n“1923 Lozan görüşmelerinde Türk heyetinin başında bulunan İsmet İnönü'nün en sert çatışmaları yaşadığı ve taviz vermemek için konferansı terk etmeyi göze aldığı konu kapitülasyonlar olmuştur. Avrupalı devletler yüzyıllardır süren adli, mali ve ticari ayrıcalıklarını korumak istemiştir. Türkiye ise 'Biz buraya Sevr'i düzeltmeye değil, bağımsız bir devlet olarak eşit şartlarda antlaşma imzalamaya geldik' diyerek kapitülasyonların koşulsuz kaldırılmasını sağlamıştır.”\n\nSoru:\nKapitülasyonların kaldırılmasının yeni Türkiye Cumhuriyeti'nin 'mali ve adli tam bağımsızlığı' açısından taşıdığı hayati önemi değerlendiriniz.",
            "cevap": "Kapitülasyonlar yabancılara kendi yasalarına tabi olma ve vergi muafiyeti tanıyarak devletin egemenlik haklarını felç ediyordu. Kaldırılmasıyla Türkiye kendi mahkemelerinde ve ekonomisinde tam bağımsız bir devlet olmuştur."
        },
        {
            "no": 9, "baslik": "Eski Türklerde Kut ve Töre Dengesi",
            "soru": "Metin:\n“İslamiyet öncesi Türk devletlerinde hükümdarlık yetkisinin Gök Tanrı tarafından verildiğine inanılan 'Kut' anlayışı mevcuttu. Ancak bu tanrısal meşruiyet, hakanı Batı monarşilerindeki gibi mutlak ve keyfi bir despot yapmaya yetmiyordu. Çünkü hakanın üstünde bağlayıcı olan ve hakanın dahi değiştiremeyeceği adalet, eşitlik ve iyilik ilkelerine dayanan yazısız kurallar bütünü olan 'Töre' vardı. Ayrıca boy beylerinin katıldığı Kurultay meclisi kararları denetleyebilirdi.”\n\nSoru:\nKut anlayışının sağladığı ilahi yetki ile Töre ve Kurultay'ın getirdiği anayasal sınırlamalar arasındaki yönetim dengesini açıklayınız.",
            "cevap": "Kut hükümdara otorite ve halkı itaat ettirme meşruiyeti sağlarken; Töre ve Kurultay hakanın tiranlaşmasını engellemiştir. Hakan töreye uymaz ve halkı doyuramazsa kutun geri alındığına inanılıp tahttan indirilirdi."
        },
        {
            "no": 10, "baslik": "Tevhid-i Tedrisat ve Zihniyet Bütünlüğü",
            "soru": "Metin:\n“Osmanlı'nın son yüzyılında eğitim sistemi üçe bölünmüştü: Dini eğitim veren geleneksel medreseler, Batı tarzı laik eğitim veren mektepler ve yabancı misyoner okulları. Bu durum; aynı millet içinde birbiriyle konuşamayan, birbirinin hayat tarzını düşman gören üç farklı zihniyette nesil yetiştiriyordu. 3 Mart 1924'te çıkarılan Tevhid-i Tedrisat (Öğretim Birliği) Kanunu tüm eğitim kurumlarını MEB'e bağlayarak medreseleri kapatmış ve eğitimde tek bir laik, çağdaş çatı kurmuştur.”\n\nSoru:\nTevhid-i Tedrisat Kanunu'nun toplumdaki kültürel çatışmaları ve zihniyet yarılmasını önlemedeki rolünü milli eğitim felsefesi açısından değerlendiriniz.",
            "cevap": "Farklı dünya görüşlerine sahip bölünmüş nesillerin yetişmesi engellenmiştir. Eğitim tek merkezde toplanarak akla, bilime ve ortak cumhuriyet değerlerine dayalı birlik içinde bir toplum kimliği inşa edilmiştir."
        }
    ],

    "Coğrafya": [
        {
            "no": 1, "baslik": "Zemin Sıvılaşması ve Deprem Dirençli Şehirler",
            "soru": "Metin:\n“Jeolojik araştırmalar, 1999 Marmara ve 2023 Kahramanmaraş depremlerinde en büyük yıkımların fay hattının tam üstünde değil, faydan kilometrelerce uzaktaki alüvyal dolgu ovalarda ve eski nehir yataklarında gerçekleştiğini göstermiştir. Yüksek yeraltı su seviyesine sahip gevşek kumlu zeminler, sismik sarsıntı anında taşıma gücünü aniden kaybederek sıvı gibi davranır (zemin sıvılaşması). Üzerindeki binalar temeliyle birlikte yana yatar veya toprağa gömülür. Depremin bir doğa olayı olmaktan çıkıp felakete dönüşmesi zemin-yapı uyuşmazlığından kaynaklanır.”\n\nSoru:\n'Zemin sıvılaşması' mekanizmasını göz önüne alarak tarım ovalarının ve alüvyal arazilerin imara açılmasının kentsel afet riski açısından sonuçlarını yorumlayınız.",
            "cevap": "Alüvyal araziler sismik dalgaları büyüterek binaların taşıma dengesini bozar. Tarım arazilerinin plansız yapılaşmaya açılması afetin şiddetini katlar; sağlam kayalık zeminlere ve zemin iyileştirmesi yapılan alanlara yerleşilmelidir."
        },
        {
            "no": 2, "baslik": "Aral Gölü Faciası ve Yanlış Su Politikaları",
            "soru": "Metin:\n“Sovyetler Birliği döneminde Orta Asya'da pamuk üretimini artırmak amacıyla Aral Gölü'nü besleyen Seyhun ve Ceyhun nehirlerinin suları devasa sulama kanallarıyla çöllere akıtıldı. Birkaç on yıl içinde dünyanın en büyük 4. gölü olan Aral'ın %90'ı kuruyarak dev bir tuz çölüne (Aralkum) dönüştü. Gölün çekilmesiyle yerel iklim sertleşti, balıkçılık bitti; kalkan tuz ve tarım zehirleri fırtınalarla yüzlerce kilometre ötedeki insanlarda solunum ve kanser salgınlarına yol açtı.”\n\nSoru:\nAral Gölü örneğinden yola çıkarak hidrolojik döngüye yapılan yapay insan müdahalelerinin bölgesel ekosistem ve iklim üzerindeki yıkıcı etkisini açıklayınız.",
            "cevap": "Gölün kuruması bölgenin termal tamponunu yok etmiş, kışları daha soğuk yazları daha kurak yapmıştır. Ekosistemin dengesi çökmüş, tuz fırtınaları tarımı ve insan sağlığını mahvederek geri dönülemez bir felaket yaratmıştır."
        },
        {
            "no": 3, "baslik": "Şehir Isı Adaları ve Betonlaşmanın Mikroklimal Etkisi",
            "soru": "Metin:\n“Yaz aylarında İstanbul veya Ankara gibi metropollerin merkezinde termometreler 38 dereceyi gösterirken, şehrin birkaç kilometre dışındaki ormanlık kırsal alanda sıcaklık 31 derece ölçülmektedir. Asfalt ve beton yüzeyler gündüz güneş ışınlarını hapsedip gece boyunca havaya yayar; yüksek binalar rüzgar koridorlarını keser; araç motorları ve klimalar dışarıya sürekli yapay ısı pompalar. Bu süreç şehirlerin üzerinde devasa bir 'kentsel ısı adası' oluşturarak enerji tüketimini ve sıcak dalgalarını tetikler.”\n\nSoru:\nBüyükşehirlerdeki 'Isı Adası' etkisini oluşturan faktörleri ve bu etkiyi kırmak için uygulanabilecek eko-kentsel tasarım çözümlerini tartışınız.",
            "cevap": "Koyu asfalt, beton yoğunluğu, yeşil alan azlığı ve klima/araç egzozları şehri ısıtır. Çözüm: Çatı ve dikey bahçeler kurmak, rüzgar koridorlarını kapatmayan açık mimari uygulamak ve açık renkli yansıtıcı kaplamalar kullanmaktır."
        },
        {
            "no": 4, "baslik": "Küresel Boğazlar ve Enerji Jeopolitiği",
            "soru": "Metin:\n“Dünya petrol ticaretinin yaklaşık üçte biri Basra Körfezi'nin çıkışındaki Hürmüz Boğazı'ndan geçmektedir. Benzer şekilde Doğu Asya sanayisinin Ortadoğu petrolüne erişimi Malakka Boğazı'na, Akdeniz ile Asya ticareti ise Süveyş Kanalı ve Babülmendep Boğazı'na mutlak bağımlıdır. Birkaç kilometrelik bu dar deniz darboğazlarının (choke points) askeri bir kriz veya kaza sebebiyle tek bir gün bile kapanması, küresel petrol fiyatlarında sıçramaya ve dünya lojistik zincirinin kilitlenmesine neden olmaktadır.”\n\nSoru:\nDünya deniz ticaretindeki kritik boğaz ve kanalların stratejik hassasiyetini, tek bir güzergahın küresel tedarik zincirine etkisi üzerinden değerlendiriniz.",
            "cevap": "Darboğazlar alternatifi zor su yollarıdır. Buralarda yaşanacak yerel bir jeopolitik çatışma veya blokaj tüm dünyada navlun fiyatlarını, petrol tedarikini ve fabrikaların üretim zincirini felç etme potansiyeline sahiptir."
        },
        {
            "no": 5, "baslik": "Nüfus Piramidinde Yaşlanma ve Avrupa'nın Sosyal Krizi",
            "soru": "Metin:\n“Batı Avrupa ve Japonya'nın nüfus piramitleri, tabanı daralan ve zirvesi genişleyen bir ters çan formuna bürünmüştür. Düşen doğurganlık oranları ve uzayan yaşam süresi neticesinde 65 yaş üstü nüfus hızla artarken, vergi ödeyen ve istihdamda olan genç nüfus erimektedir. Bu demografik dönüşüm; emeklilik sistemlerinin çökmesi, sağlık harcamalarının bütçeleri batırması ve fabrikalarda çalışacak işgücü açığı gibi devasa krizleri beraberinde getirmektedir.”\n\nSoru:\nNüfusun yaşlanmasının gelişmiş ülkelerin ekonomik büyümesi, sosyal güvenlik dengesi ve göç politikaları üzerindeki dönüştürücü etkisini analiz ediniz.",
            "cevap": "Aktif çalışan sayısının emekli sayısını karşılayamaması sosyal güvenlik sistemlerini batırır. Bu ülkeler ekonomik üretimi sürdürebilmek için genç nüfusa sahip ülkelerden kontrollü işgücü göçü kabul etmek zorunda kalmaktadır."
        },
        {
            "no": 6, "baslik": "Akiferlerin Çöküşü ve İç Anadolu Obruk Tehlikesi",
            "soru": "Metin:\n“Konya Kapalı Havzası gibi yarı kurak bölgelerde aşırı su tüketen mısır ve şeker pancarı gibi ürünlerin ekilmesi, binlerce ruhsatsız derin artezyen kuyusunun açılmasına yol açmıştır. Binlerce yılda dolan yeraltı su depoları (akiferler) seviyesi her yıl onlarca metre aşağı inmektedir. Yeraltındaki kalkerli kireçtaşı boşluklarını dolduran su çekildiğinde üzerindeki toprağın ağırlığını taşıyamayan tavan aniden çökmekte ve tarım arazilerinin ortasında devasa uçurumlar (obruklar) açılmaktadır.”\n\nSoru:\nİç Anadolu'daki obruk oluşumlarının hidrojeolojik nedenlerini ve kurak havzalarda iklime uygun olmayan tarım politikalarının yarattığı felaketi değerlendiriniz.",
            "cevap": "Aşırı sulu tarım yeraltı sularını tüketmiş, karstik boşlukların çökmesiyle obruklar türemiştir. Çözüm: Su zengini olmayan bu havzada mısır yerine az su isteyen tahıl ve baklagil tarımına geçilmesidir."
        },
        {
            "no": 7, "baslik": "Muson Asyası ve Yağış Rejimine Bağımlılık",
            "soru": "Metin:\n“Hindistan ve Güneydoğu Asya'da yaşayan yaklaşık iki milyar insanın beslenmesi, Hint Okyanusu'ndan karaya esen yaz musonlarının getirdiği bereketli yağmurlara bağlıdır. Pirinç tarlaları bu yağmurlarla su altında kalır ve yıllık rekolte belirlenir. Ancak küresel iklim kriziyle muson döngüsünün kırılması; kimi yıllarda devasa sel felaketlerine, kimi yıllarda ise kavurucu kuraklıklara yol açarak dünya pirinç piyasasında açlık ve fiyat şoklarını tetiklemektedir.”\n\nSoru:\nMuson Asyası'nda tarımsal üretimin meteorolojik bir rüzgar sistemine mutlak bağımlı olmasının yarattığı gıda güvenliği kırılganlığını açıklayınız.",
            "cevap": "İklimdeki küçük bir sapma milyarlarca insanın temel besin kaynağı olan pirinç hasadını mahveder. Aşırı yağış sellere, gecikmesi ise kuraklığa yol açarak bölgesel tarımı doğrudan küresel bir gıda krizine bağlar."
        },
        {
            "no": 8, "baslik": "Ekoturizm vs Kitle Turizmi",
            "soru": "Metin:\n“Antalya kıyılarında binlerce yataklı her şey dahil devasa oteller kıyı ekosistemini tahrip etmekte, yerel su kaynaklarını tüketmekte ve sahilleri betonlaştırmaktadır (kitle turizmi). Buna karşılık doğayı bozmadan korunan alanlarda yapılan, yerel köylüye doğrudan gelir bırakan ve ekolojik dengeyi gözeten küçük ölçekli 'ekoturizm' modelleri yükselmektedir. Turizm kalkınma için bir motor olabilir; ancak doğayı yok eden turizm kendi bindiği dalı keser.”\n\nSoru:\nKitle turizminin doğal kaynaklar üzerindeki yıkıcı etkisini sürdürülebilir ekoturizm prensipleriyle kıyaslayınız.",
            "cevap": "Kitle turizmi kısa vadeli yüksek kazanç sağlasa da su ve kıyı tahribatıyla kendini tüketir. Ekoturizm ise doğayı tüketmeden yerel kültürü ve biyoçeşitliliği koruyarak uzun vadeli sürdürülebilir bir kalkınma sunar."
        },
        {
            "no": 9, "baslik": "Sahel Kuşağı ve Çölleşme Mülteciliği",
            "soru": "Metin:\n“Afrika'da Sahra Çölü ile savanlar arasında uzanan Sahel kuşağında aşırı otlatma, ağaç kesimi ve iklim değişikliği sebebiyle çöl her yıl güneye doğru kilometrelerce ilerlemektedir. Verimli topraklarını kaybeden çiftçiler ve otlak bulamayan çobanlar arasında kabile savaşları patlak vermektedir. Hayatta kalma imkanı tükenen milyonlarca insan sahra altından kuzeye, Akdeniz üzerinden Avrupa'ya doğru ölümcül bir göç yolculuğuna çıkmaktadır (iklim mülteciliği).”\n\nSoru:\nToprak bozulması ve çölleşmenin salt bir çevre sorunu olmayıp bölgesel savaşları ve uluslararası göç dalgalarını tetikleyen jeopolitik boyutunu tartışınız.",
            "cevap": "Çölleşme temel yaşam kaynağı olan su ve otlağı yok eder; kaynak kıtlığı etnik çatışmaları ve devlet otoritesinin çöküşünü tetikler. Yerinden edilen kitleler küresel bir mülteci krizine dönüşür."
        },
        {
            "no": 10, "baslik": "Mikroplastikler ve Okyanus Çöp Girdapları",
            "soru": "Metin:\n“Pasifik Okyanusu'nun ortasında Fransa'nın üç katı büyüklüğünde bir plastik atık girdabı yüzmektedir. İnsanların doğaya fırlattığı plastik ambalajlar dalgalar ve güneş ışınlarıyla parçalanarak milimetreden küçük mikroplastiklere dönüşmektedir. Bu partiküller planktonlar tarafından yutulmakta, balıklara geçmekte ve besin zincirinin en tepesindeki insanın tabağına geri dönmektedir. İnsanoğlu doğaya attığı zehri sofrasında kendi eliyle tüketmektedir.”\n\nSoru:\nBesin zincirinde biyolojik birikim mekanizmasını göz önüne alarak plastik atık krizinin insan sağlığına geri dönüş döngüsünü açıklayınız.",
            "cevap": "Plastik doğada yok olmaz, sadece mikroskobik parçalara ayrılır. Deniz canlılarının bünyesinde biriken bu zehirli kimyasallar besin piramidinin zirvesindeki insana kadar taşınarak kanserojen bir tehdide dönüşür."
        }
    ],

    "Felsefe & Düşünce": [
        {
            "no": 1, "baslik": "Wason Dört Kart Kuralı ve Doğrulama Yanlılığı",
            "soru": "Metin:\n“Psikolog Peter Wason, deneklerin önüne dört kart koydu: [E], [K], [4], [7]. Kural şuydu: 'Bir kartın bir yüzünde sesli harf varsa diğer yüzünde çift sayı olmalıdır.' Deneklerin %90'ı kuralı test etmek için [E] ve [4] kartlarını seçti ve yanıldı. Çünkü [4]'ün arkasında ünsüz harf çıksa bile kural bozulmaz; kural sadece sesli harflerin arkasıyla ilgilidir. Kuralı asıl sınayacak olan, arkasında sesli harf çıkarsa kuralı paramparça edecek olan tek sayı [7] kartıdır. İnsan zihni doğası gereği teorisini doğrulayacak kanıtları arar, çürütecek olanları ise görmezden gelir.”\n\nSoru:\nWason seçim görevinde insanların [7] yerine [4] kartına yönelmesini 'Doğrulama Yanlılığı' (Confirmation Bias) ve bilimsel metodoloji açısından yorumlayınız.",
            "cevap": "İnsanlar hipotezlerini çürütmeye (yanlışlamaya) değil, doğrulamaya odaklanır. Bilimsel ilerleme ise Popper'ın dediği gibi tersini yapmayı, teoriyi çökertecek kritik kanıtı (burada tek sayı olan 7 kartını) aramayı zorunlu kılar."
        },
        {
            "no": 2, "baslik": "Platon'un Mağara Alegorisi ve Dijital Gölgeler",
            "soru": "Metin:\n“Platon'un Devlet diyaloğundaki mağara alegorisinde, çocukluktan beri boyunlarından zincirlenmiş mahkumlar yalnızca önlerindeki duvara vuran gölgeleri izlerler. Arkalarındaki ateşin önünden geçen nesnelerin duvardaki siluetlerini tek hakikat zannederler. İçlerinden biri zincirlerini kırıp mağaradan dışarı çıktığında ilk başta güneş ışığından gözleri körleşir fakat zamanla asıl gerçekliği yani idealar dünyasını kavrar. Geri dönüp mağaradakilere gölgelerin sahte olduğunu söylediğinde ise mahkumlar onu delilikle suçlayıp öldürmeye kalkarlar.”\n\nSoru:\nPlaton'un mağara alegorisindeki 'gölgeler' ile günümüz sosyal medya algoritmalarının bireye sunduğu 'filtre balonları ve kişiselleştirilmiş sanal gerçeklik' arasındaki benzerliği tahlil ediniz.",
            "cevap": "Kullanıcılar algoritmaların ekranlara yansıttığı filtrelenmiş verileri tek hakikat sanmaktadır. Mağaradaki gölgeler gibi sanal içerikler de birer illüzyondur; hakiki bilgiye ulaşmak sorgulayıcı çabayla bu konfor alanından çıkmayı gerektirir."
        },
        {
            "no": 3, "baslik": "Descartes'ın Metodik Şüphesi ve Cogito",
            "soru": "Metin:\n“Descartes, sarsılmaz kesinlikte bir bilgiye ulaşabilmek için radikal bir yöntem izler: Duyuların insanı rüyada veya serapta aldatabileceğini belirterek tüm duyusal bilgileri paranteze alır. Hatta kötü niyetli bir cinin zihnini sürekli yanılttığını varsayar. Matematiksel doğrulardan bile kuşku duyar. Ancak tüm bu şüphe girdabında şüphe edemeyeceği tek bir kaya gibi gerçeğe çarpar: 'Şu an şüphe etmekteyim, şüphe etmek bir düşünmektir, düşünmek için ise düşünen bir bilincin var olması zorunludur.' Böylece ünlü 'Cogito ergo sum' (Düşünüyorum, öyleyse varım) temeline ulaşır.”\n\nSoru:\nDescartes'ın şüpheyi bir amaç değil, kesin bilgiye ulaşmada bir araç (metodik şüphe) olarak kullanmasının epistemolojik sonucunu açıklayınız.",
            "cevap": "Şüphecilikte amaçsızca savrulmak yerine, şüphe eyleminin kendisini düşünen bir öznenin varlığına kanıt yapmıştır. Bilginin merkezine dış dünyayı değil, kendi varlığını kanıtlayan insan aklını (rasyonalizmi) yerleştirmiştir."
        },
        {
            "no": 4, "baslik": "Kant'ın Ödev Ahlakı ve Koşulsuz Buyruk",
            "soru": "Metin:\n“Kant'a göre bir eylemin ahlaki değerini belirleyen şey onun sonuçları veya getirdiği fayda değil, o eylemi yaptıran niyet ve ilkedir. Bir bakkalın 'Müşterilerim kaçmasın, adım dürüst esnafa çıksın' diyerek çocuklara eksiksiz para üstü vermesi meşru bir ticari akıldır fakat asla ahlaki bir eylem değildir. Çünkü niyet kişisel çıkardır. Aynı bakkal 'Dürüst olmak mutlak bir insanlık görevidir' diyerek çıkar gözetmeksizin aynı şeyi yapsaydı bu eylem ahlaki olurdu. Kant buna 'Koşulsuz Buyruk' (Kategorik İmperatif) der.”\n\nSoru:\nKant'ın niyet-fayda ayrımından yola çıkarak 'Ödev Ahlakı'nda bir davranışın ancak hiçbir şarta ve menfaate bağlanmadığında ahlaki sayılabilmesini tartışınız.",
            "cevap": "Menfaate dayalı ahlak kırılgandır; çıkar bittiğinde dürüstlük de terk edilir. Hakiki ahlak, evrensel bir ilke olduğu için yapılan ve hiçbir dünyevi karşılık beklemeyen saf iyi niyetten doğan ödev bilincidir."
        },
        {
            "no": 5, "baslik": "Sartre ve Varoluşun Ağır Sorumluluğu",
            "soru": "Metin:\n“Bir marangoz bir sandalye yapmadan önce zihninde sandalyenin tasarımını, amacını kurar; yani sandalyenin özü varoluşundan öncedir. Oysa Jean-Paul Sartre'a göre insan için durum tam tersidir: 'Varoluş özden önce gelir.' İnsan önce dünyaya fırlatılır, var olur, acı çeker ve ancak yaptığı seçimlerle, eylemleriyle kendi özünü kendi inşa eder. İnsanın doğasında önceden yazılmış sabit bir kader ya da bahane yoktur. 'Korkak' doğulmaz, korkak olmayı kişi kendi tercihleriyle seçer. Bu yüzden insan özgürlüğe mahkumdur.”\n\nSoru:\nSartre'ın 'İnsan özgürlüğe mahkumdur' sözünü, bireyin kendi seçimlerinin getirdiği mutlak sorumluluk ve suçlayacak bir bahanesinin olmaması açısından yorumlayınız.",
            "cevap": "İnsan seçim yapmaktan kaçamaz; seçim yapmamayı seçmek bile bir tercihtir. Tanrısal veya genetik bahanelerin arkasına sığınamayacağı için eylemlerinin tüm sorumluluğu kendi omuzlarındadır; özgürlük bu yüzden bir yüktür."
        },
        {
            "no": 6, "baslik": "Tramvay Paradoksu ve Otonom Araçlar",
            "soru": "Metin:\n“Freni patlamış bir tramvay hızla raylardaki 5 işçiye doğru ilerlemektedir. Makas kolunun yanındasınız; kolu çekerseniz tramvay yan raya geçecek ve orada duran tek bir masum işçiyi öldürecektir. Faydacı felsefe (Bentham) '5 can 1 candan büyüktür' diyerek kolun çekilmesini emreder. Ancak hak temelli ahlak (Kant) 'O tek masum kişiyi ölüme atmak onu cinayete alet etmektir, aktif olarak masum birini öldüremezsin' der. Günümüzde otonom araç yazılımcıları kaza anında kimi koruyacaklarına karar verirken bu iki felsefi çıkmazın tam ortasında kalmıştır.”\n\nSoru:\nTramvay paradoksundaki faydacılık ile görev ahlakı çatışmasını, kaza yapacak bir yapay zekanın yazılımına etik kural ekleme sorunu üzerinden değerlendiriniz.",
            "cevap": "Faydacılık toplam zararı asgariye indirmek için azınlığı feda etmeyi rasyonel bulur. Ancak görev ahlakı kurallara uyan masum bir yayayı feda etmeyi cinayet sayar. Algoritmaların hangi ahlak felsefesine göre karar vereceği çözülememiş bir etik krizdir."
        },
        {
            "no": 7, "baslik": "Hobbes'un Leviathan'ı ve Güvenlik İhtiyacı",
            "soru": "Metin:\n“Thomas Hobbes'a göre devletin olmadığı doğal yaşam durumunda insan insanın kurdudur (Homo homini lupus). Yasa ve kolluk kuvveti yoksa herkes her şey üzerinde hak iddia eder; bu da sürekli bir ölüm korkusu ve herkesin herkese karşı savaşı (bellum omnium contra omnes) demektir. İnsanlar bu vahşi kaostan kurtulmak için aralarında bir toplum sözleşmesi yaparak tüm güç ve yetkilerini mutlak bir egemene (Leviathan / Devlet) devrederler. Devletin varlık sebebi adalet değil, bireyi diğer bireylerin gazabından koruyan güvenlik tekeli olmasıdır.”\n\nSoru:\nHobbes'un doğa durumunu bir kargaşa olarak görüp devlet otoritesini bireyin can güvenliği için mutlak kılmasını toplum sözleşmesi teorisi açısından açıklayınız.",
            "cevap": "İnsan bencil dürtülerini dizginleyemez. Sürekli ölüm korkusundan kurtulmak için özgürlüklerinin bir kısmını devlete devreder; devletin temel meşruiyeti bireye can ve mal güvenliği sağlayan bir zor gücü olmasında yatar."
        },
        {
            "no": 8, "baslik": "Locke'un Tabula Rasa'sı ve Deneyim",
            "soru": "Metin:\n“John Locke, insan zihninde doğuştan gelen hiçbir fikir, Tanrı kavramı ya da mantık ilkesi olmadığını savunur. Ona göre zihin başlangıçta üzerine hiçbir şey yazılmamış bembeyaz boş bir levhadır (Tabula Rasa). Tüm kavramlar, inançlar ve fikirler beş duyu organı aracılığıyla dış dünyadan toplanan deneyimlerle bu levhaya sonradan işlenir. Locke'un bu yaklaşımı feodal soyluluğun 'kanda doğuştan gelen asalet' iddiasını yıkarak eşitlikçi eğitim anlayışının temellerini atmıştır.”\n\nSoru:\n'Tabula Rasa' teorisinin doğuştan gelen bilgi (rasyonalizm) anlayışını reddederek eğitimin insanı dönüştürme gücüne getirdiği felsefi katkıyı açıklayınız.",
            "cevap": "Bilgi doğuştan değil çevresel deneyimle kazanılır. Bu durum insanların doğuştan üstün veya aşağı doğmadığını kanıtlar; doğru eğitim ve eşit imkanlarla her insanın potansiyelini inşa edebileceği hümanist zemini oluşturur."
        },
        {
            "no": 9, "baslik": "Nietzsche ve Efendi-Köle Ahlakı",
            "soru": "Metin:\n“Friedrich Nietzsche, insanlık tarihindeki ahlak sistemlerini ikiye ayırır: Güçlülerin, cesurların, yaratıcıların yaşam enerjisinden doğan 'Efendi Ahlakı' ve ezilenlerin, güçsüzlerin duyduğu hınç (ressentiment) duygusundan türeyen 'Köle Ahlakı'. Köle ahlakı; güçsüzlüğü 'erdem', boyun eğmeyi 'tevazu', korkaklığı 'sabır' olarak yücelterek güçlülerin yaşama sevincini prangalar. Nietzsche'ye göre insan sürü psikolojisinden sıyrılmalı, dayatılan ahlakı parçalayarak kendi değerlerini kendi yaratan bir 'Üstinsan' (Übermensch) olmalıdır.”\n\nSoru:\nNietzsche'nin köle ahlakını bir 'hınç ve zayıflık ürünü' olarak görmesini geleneksel erdem anlayışları ekseninde tartışınız.",
            "cevap": "Güçsüzler güçlülere karşı duramadığı için onların niteliklerini 'günah', kendi acizliklerini ise 'iyilik ve tevazu' ilan ederek ahlakı tersine çevirmiştir. Nietzsche bunun yaşam enerjisini körelten hastalıklı bir sürü ahlakı olduğunu savunur."
        },
        {
            "no": 10, "baslik": "Simülasyon Argümanı ve Gerçeklik Kuşkusu",
            "soru": "Metin:\n“Filozof Nick Bostrom mantıksal bir üçleme kurar: 1) İnsanlık simülasyon üretecek teknolojik aşamaya gelmeden yok olacaktır. 2) O aşamaya ulaşsa bile etik veya yasal sebeplerle atalarının simülasyonunu çalıştırmaktan vazgeçecektir. 3) Eğer bu iki şık doğru değilse, şu an evrende milyarlarca simülasyon çalışıyor demektir ve matematiksel olarak bizim temel biyolojik gerçeklikte değil, bir simülasyon içinde yaşıyor olma ihtimalimiz gerçeğe göre katbekat yüksektir. Beynimize gelen tüm duyular sadece birer elektriksel sinyalden ibaretken dış dünyanın varlığı nasıl kanıtlanabilir?”\n\nSoru:\nBostrom'un Simülasyon Argümanı'nı Descartes'ın 'Kötü Cin' şüphesiyle kıyaslayarak duyuların gerçekliği kanıtlama yetersizliği açısından tahlil ediniz.",
            "cevap": "Descartes zihni yanıltan bir varlıktan şüphelenirken, Bostrom bunu teknolojik olasılıkla temellendirir. Beyne ulaşan veriler elektriksel koddur; bu sinyallerin fiziksel bir dünyadan mı yoksa bir süper bilgisayardan mı geldiğini duyularla ayırt etmek imkansızdır."
        }
    ],

    "Matematik & Mantık": [
        {
            "no": 1, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
            "soru": "Metin:\n“Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin dedektife verdiği ifadeler şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\n\nDedektif, bu dört çalışandan SADECE BİR TANESİNİN doğru söylediğini, diğer üçünün ise tamamen yalan söylediğini tespit etmiştir.”\n\nSoru:\nEvrakları çalan kişi kimdir? İfadelerin doğruluk ve yanlışlık kombinasyonlarını adım adım test ederek gerekçeli ispatını yazınız.",
            "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu senaryoda Burak tek doğrucu olur; Ahmet, Cemal ve Deniz'in ifadeleri tamamen yalan çıkar ve kural sağlanır."
        },
        {
            "no": 2, "baslik": "1000 İlaç Şişesi ve İkili Arama Algoritması",
            "soru": "Metin:\n“Bir biyoteknoloji tesisinde 1000 adet şurup şişesi bulunmaktadır. Şişelerden birine ölümcül bir zehir damlatılmıştır. Bu zehirden tek bir damla bile tadan denek faresi tam 24 saat sonra ölmektedir. Elinizde 10 adet özel test faresi ve deney sonuçlarını almak için sadece 24 saatlik tek bir test süreniz bulunmaktadır. Şişelerden damlaları karıştırıp farelere aynı anda içirme hakkına sahipsiniz.”\n\nSoru:\nSadece 10 fareyi ve tek bir 24 saatlik periyodu kullanarak 1000 şişe arasından zehirli olanı kesin olarak nasıl tespit edersiniz? İkili sayı sistemi (binary) mantığını kurarak açıklayınız.",
            "cevap": "1000 şişe 10 bitlik ikili sistemle (binary) numaralandırılır (2^10 = 1024 > 1000). 10 farenin her biri bir biti temsil eder. Her fare temsil ettiği basamağında '1' yazan şişelerin karışımını içer. 24 saat sonra ölen fareler '1', yaşayanlar '0' yazılarak çıkan 10 haneli binary sayı zehirli şişeyi doğrudan verir."
        },
        {
            "no": 3, "baslik": "Monty Hall Problemi ve Koşullu Olasılık",
            "soru": "Metin:\n“Bir yarışma programında önünüzde 3 kapı bulunmaktadır. Kapılardan birinin arkasında sıfır kilometre lüks bir araba, diğer ikisinde keçiler vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu, kalan iki kapıdan arkasında keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' diye sorar.”\n\nSoru:\nKazanma olasılığınızı artırmak için kapınızı değiştirmeli misiniz yoksa kalmalı mısınız? Başlangıç ihtimalleri ve bilgi transferi açısından mantıksal ispatını yapınız.",
            "cevap": "KESİNLİKLE kapı değiştirilmelidir. İlk seçtiğiniz kapıda araba olma ihtimali 1/3'tür. Diğer iki kapının toplam ihtimali 2/3'tür. Sunucu keçiyi bilerek elediği için o 2/3'lük devasa olasılık açılmayan diğer kapıya transfer olur. Değiştirmek kazanma şansını %33'ten %66'ya katlar."
        },
        {
            "no": 4, "baslik": "Gece Köprü Geçişi ve Zaman Minimizasyonu",
            "soru": "Metin:\n“Dört dağcı (A, B, C, D) karanlıkta en fazla iki kişi taşıyabilen tahta bir asma köprüden geçecektir. Ellerinde tek bir meşale vardır ve meşalesiz geçiş imkansızdır. İki kişi birlikte geçerken hız yavaş olanın hızına göre belirlenir ve meşalenin birisi tarafından geri getirilmesi şarttır. Dağcıların geçiş süreleri: A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dakikadır.”\n\nSoru:\nDört dağcının tamamı en az kaç dakikada karşıya geçebilir? Dakika dakika geçiş çizelgesini kurarak zaman optimizasyonunu açıklayınız.",
            "cevap": "En kısa süre 17 dakikadır. 1) A ve B geçer (2 dk). 2) A meşaleyi geri getirir (1 dk, top: 3 dk). 3) En yavaş ikili C ve D birlikte geçer (10 dk, top: 13 dk). 4) Karşıdaki B meşaleyi geri getirir (2 dk, top: 15 dk). 5) A ve B birlikte geçer (2 dk, top: 17 dk)."
        },
        {
            "no": 5, "baslik": "Küçülflasyon ve Matematiksel Fiyat Yanılsaması",
            "soru": "Metin:\n“Bir gıda üreticisi yüksek enflasyon döneminde ürünün etiket fiyatına zam yapmak yerine tüketicinin tepkisini çekmemek için paket gramajını %20 azaltmış, fiyatı ise aynı bırakmıştır. Tüketicilerin çoğu bunu 'en azından zam gelmedi' diyerek olumlu karşılamıştır.”\n\nSoru:\nGramajın %20 azalması durumunda ürünün birim fiyatındaki reel artış oranını matematiksel bağıntıyla ispatlayarak tüketici algısındaki matematiksel yanılsamayı yorumlayınız.",
            "cevap": "Eski fiyat 100 TL / 100 gr = 1 TL/gr. Yeni fiyat 100 TL / 80 gr = 1.25 TL/gr. Birim fiyat 1 TL'den 1.25 TL'ye çıktığı için ürün aslında %25 zamlanmıştır. Tüketici nominal fiyata aldanarak gizli zammı (%25) fark edemez."
        },
        {
            "no": 6, "baslik": "Hilbert'in Sonsuz Oteli ve Kümeler Kuramı",
            "soru": "Metin:\n“Sonsuz sayıda odası bulunan ve her odası tamamen dolu olan bir Hilbert Oteli'ne bir gün yeni bir tekil müşteri gelir. Otel müdürü hiçbir müşteriyi dışarı atmadan ve odalardaki tek kişilik konaklama kuralını bozmadan yeni müşteriye boş bir oda tahsis edebileceğini söyler.”\n\nSoru:\nOtel müdürünün uyguladığı 'n numaralı odadaki misafirin n+1 numaralı odaya kaydırılması' algoritmasını sonsuz kümelerin alt kümelerine eşlenebilmesi ilkesiyle açıklayınız.",
            "cevap": "Sonsuz kümelere bir eleman eklendiğinde eleman sayısı değişmez. Her misafir bir sonraki odaya (n -> n+1) kaydırıldığında 1 numaralı oda boşalır. Sonsuz küme açık uçlu olduğu için hiçbir müşteri açıkta kalmaz."
        },
        {
            "no": 7, "baslik": "Üç Bilge ve Şapka Paradoksu",
            "soru": "Metin:\n“Birbirini gören ancak kendi şapkasını göremeyen mükemmel mantık yeteneğindeki 3 bilgeye 3 kırmızı ve 2 mavi şapka arasından rastgele birer şapka takılır. Gardiyan sırayla sorar:\n1. Bilge: 'Rengimi bilmiyorum.'\n2. Bilge: 'Ben de bilmiyorum.'\n3. Bilge sırası geldiğinde: 'Ben şapkamın kırmızı olduğunu kesin olarak biliyorum!' der.”\n\nSoru:\n3. Bilgenin diğer iki bilgenin 'bilmiyorum' cevaplarından yola çıkarak kendi rengini kesinlikle bulmasının mantık zincirini kurunuz.",
            "cevap": "Eğer diğer ikisi mavi olsaydı maviler bittiği için 1. bilge hemen bilirdi. 1. bilmediğine göre ikisi birden mavi değildir. 2. bilge de sırası geldiğinde bilemediğine göre 3. bilge mavi olamaz; bunu anlayan 3. bilge kendi renginin kesinlikle kırmızı olduğunu çıkarır."
        },
        {
            "no": 8, "baslik": "Tutuklu İkilemi ve Nash Dengesi",
            "soru": "Metin:\n“Ayrı hücrelerde tutulan iki zanlıya savcı şu teklifi yapar: İkiniz de susarsanız delil yetersizliğinden 1'er yıl ceza alırsınız. Biri itiraf edip diğeri susarsa itiraf eden serbest kalır, susan 10 yıl hapis yatar. İkiniz de itiraf ederseniz 5'er yıl ceza alırsınız. Rasyonel düşünen iki bencil suçlu ortak fayda olan 'susma'yı (1 yıl) seçmek yerine birbirini satarak 5'er yıl hapse mahkum olur.”\n\nSoru:\nOyun teorisindeki bu ikilemi, bireysel rasyonel çıkarların toplam toplumsal faydayı nasıl felce uğrattığı açısından değerlendiriniz.",
            "cevap": "Güven ortamının olmadığı yerde her birey en kötü senaryodan kaçınmak için kendi bencil çıkarını (itirafı) seçer (Nash dengesi). Karşılıklı güvensizlik, iki taraf için de en kötü ikinci sonucun (5'er yıl hapis) doğmasına yol açar."
        },
        {
            "no": 9, "baslik": "Üstel Büyüme vs Doğrusal İlerleme",
            "soru": "Metin:\n“Bir nilüfer çiçeği her gün yaprak alanını ikiye katlamaktadır. Çiçek gölün yüzeyini tam 30 günde tamamen kaplamaktadır. İnsan zihni doğrusal düşünmeye alışık olduğu için gölün yarısının 15. günde kaplandığını varsayar.”\n\nSoru:\nGölün tam olarak kaçıncı günde yarı yarıya kaplanmış olduğunu hesaplayarak, üstel büyümenin insan algısını neden yanılttığını açıklayınız.",
            "cevap": "Göl 29. günde yarı yarıya kaplıdır. Çünkü her gün ikiye katlandığı için 29. gündeki yarım göl bir sonraki gün (30. gün) tam göle ulaşır. İnsan zihni geometrik/üstel artışın son aşamalardaki patlama hızını kavramakta zorlanır."
        },
        {
            "no": 10, "baslik": "İki Kum Saati ile 15 Dakika Ölçümü",
            "soru": "Metin:\n“Elinizde yalnızca biri 7 dakikayı, diğeri 11 dakikayı ölçebilen iki adet hassas kum saati bulunmaktadır. Bu iki kum saatini kullanarak tam 15 dakikalık bir pişirme süresini hatasız olarak ölçmeniz gerekmektedir.”\n\nSoru:\nİki kum saatini aynı anda veya ardışık kullanarak 15 dakikalık süreyi adım adım nasıl ölçersiniz? Zaman farkı algoritmasını açıklayınız.",
            "cevap": "İki saat aynı anda başlatılır. 7 bittiğinde 11'likte tam 4 dakika kalır (bu anda 15 dakikalık süreyi başlatın). 11'lik bittiğinde 4 dakika geçmiş olur. Hemen 11'lik saati ters çevirip tam bitmesini bekleyin: 4 + 11 = 15 dakika hatasız ölçülür."
        }
    ],

    "Fizik & Doğa": [
        {
            "no": 1, "baslik": "Özel Görelilik ve İkizler Paradoksu",
            "soru": "Metin:\n“İkiz kardeşlerden biri ışık hızının %90'ına ulaşan son derece hızlı bir uzay gemisiyle uzaya fırlar ve Dünya zamanıyla 20 yıl sonra geri döner. Geri döndüğünde Dünya'da kalan ikizinin yaşlanmış, kendisinin ise sadece birkaç yıl yaşlanmış olduğunu görür. Einstein'ın özel görelilik kuramına göre ışık hızı evrensel bir sabittir ve hareketli sistemlerde zaman durgun gözlemciye göre daha yavaş akar.”\n\nSoru:\nZamanın mutlak değil, hıza ve kütleçekimine bağlı göreceli bir olgu olmasını uzay-zaman dokusu üzerinden açıklayınız.",
            "cevap": "Uzay ve zaman birbirine bağlı tek bir dokudur. Uzayda hızlanan bir nesnenin zamandaki ilerleyişi yavaşlar. Işık hızına yaklaşan astronotun referans sisteminde biyolojik saat daha yavaş aktığı için ikizinden çok daha genç kalır."
        },
        {
            "no": 2, "baslik": "Schrödinger'in Kedisi ve Kuantum Belirsizliği",
            "soru": "Metin:\n“Kapalı çelik bir kutuda bir kedi, radyoaktif bir atom ve zehirli gaz mekanizması bulunmaktadır. Bir saat içinde atomun bozunma ihtimali %50'dir. Bozunursa gaz salınacak ve kedi ölecektir; bozunmazsa kedi yaşayacaktır. Kuantum mekaniğinin Kopenhag yorumuna göre kutu açılıp gözlem yapılana kadar atom hem bozunmuş hem bozunmamış; dolayısıyla kedi aynı anda 'hem canlı hem ölü' bir süperpozisyon durumundadır.”\n\nSoru:\nKuantum dünyasındaki süperpozisyon ilkesinin 'gözlemci etkisiyle' tek bir gerçekliğe çökmesini makro dünya ile mikro dünya kıyası üzerinden değerlendiriniz.",
            "cevap": "Mikro parçacıklar gözlem yapılana kadar olasılık dalgası olarak var olur. Gözlem eylemi dalga fonksiyonunu çökerterek olasılıklardan birini gerçeğe dönüştürür. Makro dünyada absürt duran bu durum kuantum ölçeğinde maddenin temel doğasıdır."
        },
        {
            "no": 3, "baslik": "Termodinamiğin İkinci Yasası ve Entropi",
            "soru": "Metin:\n“Yere düşen porselen bir fincan tuzla buz olur ancak yerdeki kırık parçaların kendiliğinden birleşip masaya geri fırladığı asla görülmez. Termodinamiğin ikinci yasasına göre kapalı bir sistemde düzensizlik (entropi) sürekli artar. Evren düzenli bir durumdan düzensizliğe doğru tek yönlü bir akış içindedir. Zamanın geçmişten geleceğe doğru tek yönlü akmasının (zaman oku) yegane fiziksel sebebi entropinin artış yönüdür.”\n\nSoru:\nEntropi artışı ile zamanın tek yönlü akışı arasındaki nedensellik ilişkisini kırılan fincan örneği üzerinden açıklayınız.",
            "cevap": "Olasılıklar evreninde düzenli hal tek bir olasılık iken düzensiz parçalanmış hal trilyonlarca olasılıktır. Sistemler yüksek olasılıklı düzensizliğe akar. Bu geri döndürülemez termodinamik süreç zamanın ileriye akışını belirler."
        },
        {
            "no": 4, "baslik": "Çift Yarık Deneyi ve Işığın İkili Doğası",
            "soru": "Metin:\n“Fizikçiler iki yarıklı bir levhaya elektronları tek tek fırlattığında arkadaki ekranda dalgalar gibi girişim deseni oluştuğunu gördüler; yani tek bir elektron aynı anda iki yarıktan birden geçiyordu. Ancak elektronun hangi yarıktan geçtiğini tespit etmek için yarıklara bir dedektör yerleştirildiğinde elektron dalga gibi davranmayı aniden bırakıp klasik bir mermi gibi tek bir yarıktan geçerek iki düz çizgi oluşturdu. Gözlemcinin varlığı fiziksel davranışı değiştirmişti.”\n\nSoru:\nÇift yarık deneyinde gözlemcinin ölçüm yapma eyleminin parçacığın dalga-parçacık ikiliğini nasıl belirlediğini yorumlayınız.",
            "cevap": "Ölçüm yapılmadığında parçacık tüm olasılıkları içeren bir dalga gibi hareket eder. Ölçüm veya gözlem yapıldığı anda sistemle etkileşime girilir ve parçacık belirli tek bir konuma çökmek zorunda kalır."
        },
        {
            "no": 5, "baslik": "Eylemsizlik ve Emniyet Kemerinin Fiziği",
            "soru": "Metin:\n“Newton'un birinci hareket yasasına (eylemsizlik) göre bir cisim üzerine net bir dış kuvvet etki etmedikçe duruyorsa durmaya, hareket halindeyse sabit hızla doğrusal hareketine devam etmek ister. 100 km/s hızla giden bir otomobil aniden frene bastığında yolcuların öne doğru fırlamasının sebebi otomobilin durması fakat yolcunun bedeninin mevcut 100 km/s hızını koruma arzusudur.”\n\nSoru:\nEylemsizlik prensibini açıklayarak emniyet kemerinin bu fizik yasasındaki yıkıcı enerjiyi nasıl sönümlediğini analiz ediniz.",
            "cevap": "Madde mevcut hareket durumunu korumaya çalışır. Araç dursa da beden ilerlemeye devam eder. Emniyet kemeri bedene zıt yönde kontrollü bir dış kuvvet uygulayarak eylemsizlik kuvvetini dengeler ve darbeyi önler."
        },
        {
            "no": 6, "baslik": "Kara Delikler ve Olay Ufku",
            "soru": "Metin:\n“Devasa bir yıldız yakıtını bitirip kendi kütleçekimi altında çöktüğünde uzay-zaman dokusunda öyle derin bir kuyu açar ki bu bölgeden evrenin en hızlı şeyi olan ışık dahi kaçamaz. Bu dönüşü olmayan sınır 'Olay Ufku'dur. Bir nesne olay ufkuna yaklaştığında nesnenin ayağına etki eden kütleçekimi başından katbekat fazla olacağı için nesne dikey olarak aşırı uzayıp yatay olarak sıkışır; fizikçiler bu olaya 'Spagettileşme' adını verir.”\n\nSoru:\nGenel Görelilik teorisinde kütleçekiminin bir kuvvet değil uzay-zaman bükülmesi olmasını kara deliğin olay ufku üzerinden açıklayınız.",
            "cevap": "Kütle uzayı büker. Kara delik kütleyi sıfır hacme sıkıştırdığı için uzay dokusunu sonsuz eğrilikte büker. Işık kütleçekiminden dolayı değil, uzayın kendisi ışığın hızından daha hızlı şekilde içeri aktığı için dışarı kaçamaz."
        },
        {
            "no": 7, "baslik": "Bernoulli İlkesi ve Uçakların Havalanması",
            "soru": "Metin:\n“Yüzlerce ton ağırlığındaki devasa çelik bir uçağın gökyüzünde süzülmesi büyü değil, akışkanlar mekaniğidir. Uçak kanatlarının üst kısmı kavisli, alt kısmı ise düzdür. Uçak ileri doğru hızlandığında kanadın üstünden geçen hava daha uzun bir yol katetmek zorunda kalarak hızlanır. Bernoulli ilkesine göre bir akışkanın hızı arttıkça basıncı düşer. Kanadın üstündeki alçak basınç ile altındaki yüksek basınç farkı yukarı doğru devasa bir 'taşıma kuvveti' (lift) doğurur.”\n\nSoru:\nBernoulli prensibinde basınç ve hız arasındaki ters orantıyı uçak kanadının aerodinamik tasarımı üzerinden açıklayınız.",
            "cevap": "Kanadın üst yüzeyindeki kavis havayı hızlandırır; hızı artan havanın basıncı düşer. Kanadın altındaki yüksek basınç uçağı yukarı doğru iterek yerçekimini yenen net bir kaldırma kuvveti üretir."
        },
        {
            "no": 8, "baslik": "Havasız Ortamda Tüy ve Kurşun Düşüşü",
            "soru": "Metin:\n“Gündelik hayatta bir kurşun bilye ile bir kuş tüyünü aynı anda bıraktığımızda bilyenin çok daha hızlı düştüğünü görür ve sezgisel olarak 'ağır cisimler daha hızlı düşer' yanılgısına kapılırız. Oysa Galileo'nun öne sürdüğü ve Apollo 15 astronotunun Ay'da test ettiği gibi, havasız (vakumlu) bir tüpte aynı yükseklikten bırakılan bir çekiç ile kuş tüyü aynı anda yere çarpar.”\n\nSoru:\nDünya yüzeyinde hafif cisimlerin yavaş düşmesinin gerçek sebebini havanın sürtünme direnci ve serbest düşme ivmesi açısından açıklayınız.",
            "cevap": "Yerçekimi ivmesi (g) kütleden bağımsızdır; tüm cisimleri aynı ivmeyle çeker. Günlük hayattaki fark kütleden değil, tüyün geniş yüzeyine çarpan hava sürtünme kuvvetinin tüyü yavaşlatmasından kaynaklanır."
        },
        {
            "no": 9, "baslik": "Van Allen Kuşakları ve Gezegenin Manyetik Kalkanı",
            "soru": "Metin:\n“Güneş, uzaya sürekli olarak ölümcül radyasyon ve yüksek enerjili yüklü plazma parçacıkları (Güneş rüzgarları) fırlatmaktadır. Mars bu rüzgarlar yüzünden atmosferini ve suyunu kaybederek ölü bir gezegene dönüşmüştür. Dünya'yı ise merkezindeki erimiş sıvı demir-nikel çekirdeğin dönmesiyle oluşan devasa bir manyetosfer (Van Allen Kuşakları) korur. Bu görünmez manyetik kalkan radyasyonu saptırarak kutuplara yönlendirir ve kutup ışıklarını (Aurora) oluşturur.”\n\nSoru:\nDünya'nın iç çekirdek dinamoları ile yüzeydeki biyolojik yaşamın varlığı arasındaki nedensellik ilişkisini manyetik kalkan üzerinden değerlendiriniz.",
            "cevap": "Sıvı çekirdeğin hareketi manyetik alanı üretir. Bu alan ölümcül güneş radyasyonunu saptırarak atmosferin uzaya süpürülmesini engeller; böylece biyolojik yaşamın sürmesi için gerekli kalkanı sağlar."
        },
        {
            "no": 10, "baslik": "Kütle-Enerji Eşdeğerliği ve E=mc²",
            "soru": "Metin:\n“Einstein'ın ünlü E=mc² formülü, maddenin ve enerjinin aslında aynı madalyonun iki farklı yüzü olduğunu ilan etmiştir. Madde, son derece yoğunlaşmış donmuş bir enerjidir. Bu formüldeki 'c²' (ışık hızının karesi) akıl almaz büyüklükte bir çarpan olduğu için ufacık bir kütle parçasında bile devasa bir enerji hapsolmuştur. Nükleer santrallerde veya atom bombasında yok edilen gramlık bir kütle açığı tüm bir şehri aydınlatacak ya da yerle bir edecek enerjiye dönüşür.”\n\nSoru:\nKütlenin yok olmayıp doğrudan enerjiye dönüşmesini Einstein'ın formülü ve yıldızların nükleer füzyon mekanizması üzerinden açıklayınız.",
            "cevap": "Kütle enerjinin yoğunlaşmış halidir. Güneş'te hidrojen atomları birleşip helyuma dönüşürken kaybolan binde birlik kütle farkı E=mc² uyarınca saf ışık ve ısı enerjisine dönüşerek Güneş'in milyarlarca yıldır parlamasını sağlar."
        }
    ]
}


def _ai_yeni_sorular_uret(brans, konu):
    prompt = (
        f"ÖSYM YKS, AYT ve ALES standartlarında {brans} alanında tam 10 adet GERÇEK UZUN METİNLİ (her biri 120-180 kelimelik zengin metin içeren) AÇIK UÇLU OKUDUĞUNU ANLAMA VE ANALİZ SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D GİBİ ŞIKLAR KULLANMA!\n"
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
            sorular.append({"no": no, "baslik": f"{brans} Analizi #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 4 else VARSAYILAN_SORU_HAVUZU.get(brans,
                                                                        VARSAYILAN_SORU_HAVUZU["Türkçe & Paragraf"])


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
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">BRANŞ: {brans.upper()} ({len(sorular)} UZUN ANALİZ SORUSU)</div>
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
    col1, col2 = st.columns([1.5, 1], gap="medium")
    with col1:
        brans_listesi = list(VARSAYILAN_SORU_HAVUZU.keys())
        secilen_brans = st.selectbox("📚 Ders / Branş Seç:", brans_listesi)
    with col2:
        session_key = f"sb_tam_v5_{secilen_brans}"
        if session_key not in st.session_state:
            st.session_state[session_key] = VARSAYILAN_SORU_HAVUZU.get(secilen_brans, [])

        if st.button(f"⚡ {secilen_brans} İçin 10 Yeni Soru Üret", use_container_width=True, type="primary"):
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
            f"📌 {secilen_brans} alanında tam {len(aktif_sorular)} uzun metinli soru hazır! Metinleri dikkatle oku, çıkarımını yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")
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
                f"Soru {s['no']} Analiziniz ve Çözümünüz:",
                key=f"cevap_input_v5_{session_key}_{v_num}_{i}",
                height=140,
                placeholder=f"Bu {secilen_brans} metnindeki ana fikri, yazarın argümanını ve kendi çıkarımını buraya detaylıca yaz..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})",
                             key=f"btn_p_v5_{session_key}_{v_num}_{i}"):
                    if ogrenci_cevap.strip():
                        with st.spinner("Süper Hoca analizinizi inceliyor ve başarılarınıza işliyor..."):
                            prompt = (
                                f"BRANŞ: {secilen_brans}\n"
                                f"METİN VE SORU:\n{s['soru']}\n\n"
                                f"İDEAL ÇÖZÜM / ANALİZ:\n{s['cevap']}\n\n"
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
                                f"🏆 Harika! Bu {secilen_brans} analizi 'Haftalık Rapor' ve 'Başarılarım' karnene kaydedildi! (+1 Soru eklendi)")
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
                f"📄 **{secilen_brans} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında tam 10 uzun sorunun her birinin altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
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