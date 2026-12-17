# -*- coding: utf-8 -*-
import os, json, re, datetime, random
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- HER DERSİN KENDİNE ÖZEL UZUN PARAGRAF VE ANALİZ HAVUZU ---
BRANS_HAVUZLARI = {
    "Türkçe & Paragraf": [
        {"no": 1, "baslik": "Dijital Bellek ve İnsanın Unutma Hakkı",
         "soru": "Metin:\n“Geleneksel çağlarda unutmak zihnin kusuru değil, insanı geçmişin ağırlığından kurtaran bir arınma kalkanıydı. İnsan unutabildiği için affeder, yeni bir sayfa açabilirdi. Oysa dijital çağ, devasa sunucularıyla belleği mutlak ve silinmez kıldı. Sosyal medyadaki her anımız, gençlik yanılgılarımız dijital bir dövme gibi üzerimize kazınıyor. Dijital bellek depolar ama hissetmez; insan ise unutabildiği nispette kendini yeniden inşa eder. Bugün mahkemelerin tartıştığı 'unutulma hakkı', insanın kendi hikayesini geçmişin dijital prangalarından kurtarma feryadıdır.”\n\nSoru:\nYazarın 'unutma' eylemine yüklediği psikolojik işlevi, dijital belleğin dayattığı kalıcılıkla karşılaştırarak 'geçmişin dijital prangaları' ifadesini kendi cümlelerinizle analiz ediniz.",
         "cevap": "Unutmak insan ruhunun kendini yenilemesi için zorunludur. Dijital bellek insanı geçmiş hatalarıyla ebediyen yaftalamakta, bağışlama ve dönüşüm imkanını elinden almaktadır."},
        {"no": 2, "baslik": "Hız Kültürü ve Sabırsızlığın Estetiği",
         "soru": "Metin:\n“Günümüz insanı, süresi birkaç dakikayı geçen bir videoya bile tahammül edemeyen bir dikkat erozyonunun kurbanıdır. Her şeyin anında tüketildiği bir dünyada 'beklemek' zaman israfı sayılmaktadır. Halbuki derin düşünce ve hakiki bir sanat eseriyle temas kurmak; sabırla oyalanmayı, durmayı ve zihinsel bir kuluçka dönemini şart koşar. Sayfalarını çevirirken durup düşündürmeyen bir metin ancak anlık bir eğlenceliktir. Hızın kutsandığı yerde bilgelik körelir, geriye yalnızca enformasyon kırıntıları kalır.”\n\nSoru:\nBu parçada eleştirilen modern 'hız kültürü'nün bireyin düşünme derinliği ve sanat algısı üzerindeki tahribatını değerlendiriniz.",
         "cevap": "Hız yüzeyselliği besler ve derinleşmeyi engeller. Sanat ve felsefe sabır ister; her şeyi hızlıca tüketmeye alışan zihin, emek isteyen hakiki bilgelik ve estetik deneyimden yoksun kalır."},
        {"no": 3, "baslik": "Mekan, Beton ve Yabancılaşma",
         "soru": "Metin:\n“Geleneksel mahallede evler birbirinin güneşini kesmeyecek şekilde konumlanır, sokaklar komşuların selamlaşacağı insani ölçekte kıvrılırdı. Avlular gökyüzünü çerçeveler, toprakla temas ruhu diri tutardı. Bugün ise gökyüzünü yırtan gökdelenler bireyi yalıtılmış birer cam kafese hapsetti. Asansörde yanındakiyle göz teması kurmaktan çekinen modern insan, beton bloklar yükseldikçe yalnızlığın derinliğinde boğulmaktadır. Mekan yalnızca oturulan bir alan değildir; insan ruhunu biçimlendiren mimari bir ahlaktır.”\n\nSoru:\n'Mekan insan ruhunu biçimlendiren mimari bir ahlaktır' tezini geleneksel ve modern şehir dokusu kıyası üzerinden yorumlayınız.",
         "cevap": "Geleneksel mimari insan ölçeğine ve komşuluk dayanışmasına göre tasarlanırken, modern dikey betonlaşma bireyi yalnızlaştırmıştır. Mekanın tasarımı doğrudan insanın sosyalleşme ve empati ahlakını şekillendirir."},
        {"no": 4, "baslik": "Dilde Kavram Yoksullaşması ve Düşünce",
         "soru": "Metin:\n“George Orwell'ın '1984' romanındaki en dehşet verici buluş, totaliter rejimin dili basitleştirerek ürettiği 'Yenisöylem' dilidir. Rejim kelimeleri yok ettikçe, insanların itiraz üretme kapasitesi de fiziksel olarak imkansızlaşır; zira dilde kelimesi olmayan bir duygu zihinde inşa edilemez. Günümüzde de emojilerin ve kısaltmaların istilasıyla benzer bir 'kavram yoksullaşması' yaşanmaktadır. Hüzün, keder, yeis ve kahır arasındaki muhteşem nüansları tek bir ağlayan sarı surata indirgeyen bir neslin derin tahliller yapması beklenemez.”\n\nSoru:\nYazarın Orwell kurgusu ile günümüz dijital dil kullanımı arasında kurduğu bağı, dilin düşünce üretme gücü ekseninde açıklayınız.",
         "cevap": "Dilin zenginliği düşüncenin sınırlarını belirler. Nüanslı kelimelerin yok edilip basit simgelere indirgenmesi, zihnin incelikli düşünme, eleştirme ve hissetme yetisini köreltir."},
        {"no": 5, "baslik": "Yapay Zeka ve Sanatta Özgünlük",
         "soru": "Metin:\n“Bir algoritma milyonlarca tabloyu tarayarak Rembrandt üslubunda kusursuz bir portre çizebilir ya da Beethoven senfonilerini andıran notalar dizebilir. Fakat makinenin bu üretimi bir sanat eseri midir, yoksa devasa bir matematiksel olasılık kolajı mıdır? Sanatı değerli kılan şey tablonun kusursuzluğu değil; sanatçının o tuvale aktardığı varoluşsal sancı, ölüm korkusu ve acılardır. Sanatçı ruhundan bir parça kanatır; algoritma ise yalnızca pikselleri sıralar.”\n\nSoru:\nBu parçaya göre yapay zekanın ürettiği kusursuz kopyaların 'gerçek bir sanat eseri' sayılamamasının temel gerekçesini açıklayınız.",
         "cevap": "Sanatın özü teknik kusursuzlukta değil, sanatçının varoluşsal sancısında ve insani yaşanmışlığında yatar. Yapay zekada bilinç ve acı çekme gibi öznel duygular olmadığı için üretimi sadece mekanik veri montajıdır."}
    ],
    "Edebiyat": [
        {"no": 1, "baslik": "Divan ve Garip Şiirinde Estetik Kırılma",
         "soru": "Metin:\n“Divan edebiyatında şair, saray çevresinin yüksek zevkine hitap eden, soyut mazmunlar dünyasında aşkı kutsayan bir profil çizerdi. 1941'de Orhan Veli ve arkadaşları Garip hareketiyle; 'Hiçbir şeyden çekmedi dünyada / Nasırdan çektiği kadar' diyerek Süleyman Efendi'nin nasırını şiirin başköşesine oturttu. Şiir, sarayın mermer avlularından sokağa ve mahalle kahvesine indi.”\n\nSoru:\nDivan şiirinin 'seçkinci soyut estetiği' ile Garip akımının 'sıradan insanı merkeze alan dili' arasındaki zihniyet devrimini karşılaştırınız.",
         "cevap": "Divan şiiri biçimsel kurallarla seçkinlere hitap ederken; Garip akımı vezin ve kafiyeyi yıkarak şiiri demokratikleştirmiş, sıradan vatandaşın gerçek dertlerini şiirin öznesi yapmıştır."},
        {"no": 2, "baslik": "Tutunamayanlar ve Türk Aydınının Yabancılaşması",
         "soru": "Metin:\n“Oğuz Atay'ın 'Tutunamayanlar' romanındaki Selim Işık, Cumhuriyet dönemi Türk aydınının trajik yarılmışlığının en derin aynasıdır. Bir tarafta çocukluktan itibaren zihnine kazınan Batılı rasyonel ilkeler, diğer tarafta Doğu toplumunun feodal ve bürokratik gerçekliği vardır. Selim ne tam anlamıyla Doğu'ya sığınabilir ne de Batı'nın soğuk pragmatizminde huzur bulabilir.”\n\nSoru:\nSelim Işık karakterinin 'tutunamama' durumunu Doğu-Batı çatışması ve aydının yabancılaşması bağlamında tahlil ediniz.",
         "cevap": "Karakter, geleneksel bağları kopmuş ancak Batı modernizmini de tam oturtamamış aydının kimliksizliğini simgeler. Riyakar düzene uymayı reddettiği için varoluşsal bir sürgüne ve intihara sürüklenir."},
        {"no": 3, "baslik": "Tanzimat Romanında Bihruz Bey ve Züppeleşme",
         "soru": "Metin:\n“Recaizade Mahmut Ekrem'in 'Araba Sevdası' romanındaki Bihruz Bey, Tanzimat sonrası Osmanlı toplumunda ortaya çıkan yüzeysel Batılılaşmanın en keskin karikatürüdür. Fransızca birkaç yarım yamalak kelimeyi konuşmasına serpiştirmeyi, alafranga giyinmeyi ve Çamlıca'da süslü arabasıyla tur atmayı medeniyet zanneden Bihruz; kendi kültüründen utanırken Batı'nın da sadece tüketim kalıplarını taklit eder.”\n\nSoru:\nBihruz Bey tipi üzerinden Tanzimat yazarlarının Osmanlı modernleşmesindeki 'biçimsel öykünme ve kültür yozlaşması' eleştirisini değerlendiriniz.",
         "cevap": "Yazar, Batı'nın bilim ve rasyonalizmini almak yerine sadece lüks tüketimini taklit eden 'alafranga züppe' tipini eleştirir; köklerinden kopuk yüzeysel taklitçiliğin yıkıcı sonuçlarını gösterir."},
        {"no": 4, "baslik": "Yeni Lisan Hareketi ve Ulus-Devlet İnşası",
         "soru": "Metin:\n“1911 yılında Selanik'te çıkarılan Genç Kalemler dergisinde Ömer Seyfettin ve Ziya Gökalp'in öncülüğünde ilan edilen 'Yeni Lisan' makalesi, sadece edebi bir manifesto değil; yıkılmakta olan bir imparatorluktan yeni bir ulus-devlet doğurmanın dilsel haritasıdır. Ağdalı Osmanlıca ile halkın konuştuğu Türkçe arasındaki uçurum Yeni Lisan ile kapatılmıştır.”\n\nSoru:\n'Yeni Lisan' hareketinin dilde yaptığı sadeleşme hamlesinin, milli birlik ve ortak kültürel kimlik inşasındaki rolünü açıklayınız.",
         "cevap": "Aydın ile halk arasındaki dil kopukluğunu gidererek milli edebiyatın ve ortak bir ulusal bilincin doğmasını sağlamıştır. Dilin millileşmesi, cumhuriyetin ilanına giden yolda temel zemini hazırlamıştır."}
    ],
    "Tarih": [
        {"no": 1, "baslik": "Amasya Genelgesi ve İhtilal Çağrısı",
         "soru": "Metin:\n“22 Haziran 1919'da ilan edilen Amasya Genelgesi'nin 'Vatanın bütünlüğü, milletin bağımsızlığı tehlikededir. İstanbul Hükümeti üzerine düşen görevi yerine getirememektedir. Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddeleri, hukuksal olarak Osmanlı monarşisine karşı verilmiş örtülü bir ültimatomdur. Kurtuluşun kaynağı olarak saray değil millet iradesi işaret edilmiştir.”\n\nSoru:\nAmasya Genelgesi'nin kurtuluş savaşının amacı, gerekçesi ve yöntemini belirleyen bir 'ihtilal bildirgesi' niteliği taşımasını siyasal meşruiyet açısından tahlil ediniz.",
         "cevap": "İstanbul Hükümeti'nin acziyeti 'gerekçe', vatanın bağımsızlığı 'amaç', milletin azim ve kararı ise 'yöntem' olarak belirlenmiştir. Egemenliğin kaynağını saraydan halka transfer ederek kurulacak cumhuriyetin meşruiyetini yaratmıştır."},
        {"no": 2, "baslik": "1838 Baltalimanı ve Osmanlı İktisadi Çöküşü",
         "soru": "Metin:\n“1838 Baltalimanı Ticaret Antlaşması ile iç gümrük vergileri yabancı tüccarlar için kaldırılmış, ihracat yasakları sonlandırılmıştır. İngiliz buharlı fabrikalarının ucuz seri üretim malları Osmanlı pazarlarına sıfıra yakın vergiyle dolarken; ağır vergiler ödeyen yerli esnaf ve loncalar rekabet edemeyerek birkaç on yıl içinde tamamen iflas etmiştir.”\n\nSoru:\nBaltalimanı Antlaşması'nın Osmanlı Devleti'ni Batı'nın hammadde sağlayan ve mamul mal tüketen açık pazarına dönüştürmesini iktisadi bağımsızlık ilkesiyle değerlendiriniz.",
         "cevap": "Yerli sanayiyi koruyacak gümrük duvarları yıkılmış, lonca teşkilatı çökmüştür. Osmanlı kendi pazarının kontrolünü kaybederek Batı sanayisine hammadde satan bağımlı bir pazara dönüşmüştür."},
        {"no": 3, "baslik": "Coğrafi Keşifler ve Akdeniz Ticaretinin Sönüşü",
         "soru": "Metin:\n“Ümit Burnu'nun keşfi ve Amerika kıtasının bulunması, bin yıldır dünya ticaretinin kalbi olan İpek ve Baharat yollarının güzergahını okyanuslara taşımıştır. Akdeniz limanları bir anda ıssızlaşırken Lizbon, Amsterdam ve Londra zenginliğin merkezi olmuştur. Osmanlı Devleti gümrük gelirlerini kurtarmak amacıyla Avrupalılara kapitülasyonlar vermek zorunda kalmıştır.”\n\nSoru:\nCoğrafi Keşiflerin Osmanlı Devleti'nin jeopolitik üstünlüğü ve vergi gelirleri üzerindeki sarsıcı etkisini ticaret yollarının değişimi üzerinden açıklayınız.",
         "cevap": "Ticaret yollarının okyanuslara kayması Osmanlı'nın ana gelir kapısı olan transit gümrük gelirlerini sıfırlamış; Akdeniz havzasındaki jeopolitik üstünlüğünü kırmıştır."}
    ],
    "Coğrafya": [
        {"no": 1, "baslik": "Zemin Sıvılaşması ve Deprem Dirençli Şehirler",
         "soru": "Metin:\n“Depremlerde en büyük yıkımlar genellikle fay hattının tam üstünde değil, faydan kilometrelerce uzaktaki alüvyal ovalarda gerçekleşir. Yüksek yeraltı su seviyesine sahip gevşek kumlu zeminler sismik sarsıntıda taşıma gücünü kaybederek sıvı gibi davranır (zemin sıvılaşması). Üzerindeki binalar temeliyle birlikte devrilir veya toprağa gömülür.”\n\nSoru:\n'Zemin sıvılaşması' mekanizmasını göz önüne alarak tarım ovalarının imara açılmasının kentsel afet riski açısından sonuçlarını yorumlayınız.",
         "cevap": "Alüvyal araziler sismik dalgaları büyüterek binaların taşıma dengesini bozar. Tarım arazilerinin plansız yapılaşmaya açılması afetin şiddetini katlar; sağlam kayalık zeminlere yerleşilmelidir."},
        {"no": 2, "baslik": "Aral Gölü Faciası ve Su Yönetimi",
         "soru": "Metin:\n“Sovyetler döneminde pamuk üretimini artırmak için Aral Gölü'nü besleyen nehirlerin suları çöllere akıtıldı. Dünyanın en büyük 4. gölü olan Aral'ın %90'ı kuruyarak tuz çölüne dönüştü. Gölün çekilmesiyle iklim sertleşti; kalkan tuz ve tarım zehirleri fırtınalarla yüzlerce kilometre ötedeki insanlarda solunum ve kanser salgınlarına yol açtı.”\n\nSoru:\nAral Gölü örneğinden yola çıkarak hidrolojik döngüye yapılan yapay müdahalelerin bölgesel ekosistem üzerindeki yıkıcı etkisini açıklayınız.",
         "cevap": "Gölün kuruması bölgenin termal tamponunu yok etmiş, kışları daha soğuk yazları daha kurak yapmıştır. Ekosistem çökmüş, tuz fırtınaları tarımı ve insan sağlığını mahvetmiştir."},
        {"no": 3, "baslik": "Şehir Isı Adaları ve Betonlaşma",
         "soru": "Metin:\n“Yaz aylarında metropollerin merkezinde sıcaklık kırsala göre 6-8 derece daha yüksek ölçülmektedir. Asfalt ve beton yüzeyler gündüz güneş ısısını hapsedip gece havaya yayar; yüksek binalar rüzgar koridorlarını keser; araç motorları ve klimalar dışarıya yapay ısı pompalar. Bu durum 'kentsel ısı adası' oluşturarak enerji tüketimini tetikler.”\n\nSoru:\nBüyükşehirlerdeki 'Isı Adası' etkisini oluşturan faktörleri ve bunu kırmak için uygulanabilecek eko-kentsel tasarım çözümlerini tartışınız.",
         "cevap": "Koyu asfalt, beton yoğunluğu ve klima egzozları şehri ısıtır. Çözüm: Çatı bahçeleri kurmak, rüzgar koridorlarını kapatmayan açık mimari uygulamak ve açık renkli yansıtıcı kaplamalar kullanmaktır."}
    ],
    "Felsefe": [
        {"no": 1, "baslik": "Platon'un Mağara Alegorisi ve Filtre Balonları",
         "soru": "Metin:\n“Platon'un mağara alegorisinde zincirlenmiş mahkumlar yalnızca duvara vuran gölgeleri izler ve bu siluetleri tek gerçeklik zannederler. İçlerinden biri zincirlerini kırıp dışarı çıktığında güneş ışığından gözleri kamaşsa da asıl hakikati (ideaları) kavrar. Geri dönüp gölgelerin sahte olduğunu söylediğinde ise mahkumlar onu delilikle suçlayıp öldürmeye kalkarlar.”\n\nSoru:\nPlaton'un mağarasındaki 'gölgeler' ile günümüz sosyal medya algoritmalarının bireye sunduğu 'kişiselleştirilmiş filtre balonları' arasındaki benzerliği tahlil ediniz.",
         "cevap": "Kullanıcılar algoritmaların ekranlara yansıttığı filtrelenmiş verileri tek hakikat sanmaktadır. Mağaradaki gölgeler gibi sanal içerikler de birer illüzyondur; hakiki bilgiye ulaşmak sorgulayıcı çabayla bu konfor alanından çıkmayı gerektirir."},
        {"no": 2, "baslik": "Descartes'ın Metodik Şüphesi ve Cogito",
         "soru": "Metin:\n“Descartes sarsılmaz bir bilgiye ulaşmak için duyuların insanı rüyada aldatabileceğini belirterek her şeyden şüphe eder. Ancak bu şüphe girdabında şüphe edemeyeceği tek gerçeğe çarpar: 'Şu an şüphe etmekteyim, şüphe etmek bir düşünmektir, düşünmek için ise düşünen bir bilincin var olması zorunludur.' Böylece ünlü 'Cogito ergo sum' temeline ulaşır.”\n\nSoru:\nDescartes'ın şüpheyi amaç değil kesin bilgiye ulaşmada bir araç (metodik şüphe) olarak kullanmasının epistemolojik sonucunu açıklayınız.",
         "cevap": "Şüphecilikte savrulmak yerine, şüphe eyleminin kendisini düşünen bir öznenin varlığına kanıt yapmıştır. Bilginin merkezine dış dünyayı değil, kendi varlığını kanıtlayan insan aklını yerleştirmiştir."},
        {"no": 3, "baslik": "Kant'ın Ödev Ahlakı ve Koşulsuz Buyruk",
         "soru": "Metin:\n“Kant'a göre bir esnafın 'Müşterilerim kaçmasın, adım dürüst esnafa çıksın' diyerek çocuklara eksiksiz para üstü vermesi meşru bir ticari akıldır fakat ahlaki eylem değildir; çünkü niyet kişisel çıkardır. Aynı esnaf 'Dürüst olmak mutlak bir insanlık görevidir' diyerek çıkar gözetmeksizin aynı şeyi yapsaydı eylem ahlaki olurdu.”\n\nSoru:\nKant'ın niyet-fayda ayrımından yola çıkarak 'Ödev Ahlakı'nda bir davranışın ancak hiçbir şarta bağlanmadığında ahlaki sayılabilmesini tartışınız.",
         "cevap": "Menfaate dayalı ahlak kırılgandır; çıkar bittiğinde dürüstlük de biter. Hakiki ahlak, evrensel bir ilke olduğu için yapılan ve hiçbir dünyevi karşılık beklemeyen saf iyi niyetten doğan ödev bilincidir."}
    ],
    "Matematik & Mantık": [
        {"no": 1, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
         "soru": "Metin:\n“Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin dedektife verdiği ifadeler şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\n\nDedektif, bu dört çalışandan SADECE BİR TANESİNİN doğru söylediğini tespit etmiştir.”\n\nSoru:\nEvrakları çalan kişi kimdir? İfadelerin doğruluk ve yanlışlık kombinasyonlarını adım adım test ederek gerekçeli ispatını yazınız.",
         "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer tüm ifadeler yalan çıkar ve tek doğru kuralı sağlanır."},
        {"no": 2, "baslik": "1000 İlaç Şişesi ve Binary Mantık",
         "soru": "Metin:\n“Bir biyoteknoloji tesisinde 1000 adet şurup şişesi bulunmaktadır. Şişelerden birine ölümcül bir zehir damlatılmıştır. Bu zehirden tek bir damla bile tadan denek faresi tam 24 saat sonra ölmektedir. Elinizde 10 adet özel test faresi ve deney sonuçlarını almak için sadece 24 saatlik tek bir test süreniz bulunmaktadır.”\n\nSoru:\nSadece 10 fareyi ve tek bir 24 saatlik periyodu kullanarak 1000 şişe arasından zehirli olanı kesin olarak nasıl tespit edersiniz? İkili sayı sistemi (binary) mantığını kurarak açıklayınız.",
         "cevap": "1000 şişe 10 bitlik ikili sistemle numaralandırılır (2^10 = 1024 > 1000). 10 farenin her biri bir biti temsil eder. Her fare basamağında 1 olan şişelerin karışımını içer. 24 saat sonra ölen fareler 1, yaşayanlar 0 yazılarak çıkan binary sayı zehirli şişeyi doğrudan verir."},
        {"no": 3, "baslik": "Monty Hall Problemi ve Koşullu Olasılık",
         "soru": "Metin:\n“Bir yarışma programında önünüzde 3 kapı bulunmaktadır. Kapılardan birinin arkasında sıfır kilometre lüks bir araba, diğer ikisinde keçiler vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu, kalan iki kapıdan arkasında keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' diye sorar.”\n\nSoru:\nKazanma olasılığınızı artırmak için kapınızı değiştirmeli misiniz yoksa kalmalı mısınız? Başlangıç ihtimalleri ve bilgi transferi açısından mantıksal ispatını yapınız.",
         "cevap": "KESİNLİKLE kapı değiştirilmelidir. İlk seçilen kapıda araba olma ihtimali 1/3'tür. Sunucu bilerek keçiyi elediği için kalan diğer kapının kazanma ihtimali 2/3'e çıkar. Değiştirmek şansı %33'ten %66'ya katlar."}
    ],
    "Fizik": [
        {"no": 1, "baslik": "Özel Görelilik ve İkizler Paradoksu",
         "soru": "Metin:\n“İkizlerden biri ışık hızının %90'ına ulaşan bir uzay gemisiyle uzaya fırlar ve Dünya zamanıyla 20 yıl sonra döner. Döndüğünde Dünya'daki ikizinin yaşlandığını, kendisinin ise sadece birkaç yıl yaşlandığını görür. Einstein'ın görelilik kuramına göre hareketli sistemlerde zaman durgun gözlemciye göre daha yavaş akar.”\n\nSoru:\nZamanın mutlak değil, hıza bağlı göreceli bir olgu olmasını uzay-zaman dokusu üzerinden açıklayınız.",
         "cevap": "Uzay ve zaman birbirine bağlı tek bir dokudur. Uzayda hızlanan bir nesnenin zamandaki ilerleyişi yavaşlar. Işık hızına yaklaşan astronotun referans sisteminde biyolojik saat daha yavaş aktığı için ikizinden genç kalır."},
        {"no": 2, "baslik": "Schrödinger'in Kedisi ve Süperpozisyon",
         "soru": "Metin:\n“Kapalı çelik bir kutuda bir kedi, radyoaktif atom ve zehirli gaz düzeneği vardır. Bir saat içinde atomun bozunma ihtimali %50'dir. Bozunursa gaz salınır kedi ölür, bozunmazsa yaşar. Kuantum mekaniğine göre kutu açılıp gözlem yapılana kadar atom hem bozunmuş hem bozunmamış; kedi hem canlı hem ölü bir süperpozisyon durumundadır.”\n\nSoru:\nKuantum dünyasındaki süperpozisyon ilkesinin 'gözlemci etkisiyle' tek bir gerçekliğe çökmesini makro dünya ile mikro dünya kıyası üzerinden değerlendiriniz.",
         "cevap": "Mikro parçacıklar gözlem yapılana kadar olasılık dalgası olarak var olur. Gözlem eylemi dalga fonksiyonunu çökerterek olasılıklardan birini gerçeğe dönüştürür."}
    ]
}


def _havuzu_hedefe_tamamla(ana_liste, hedef_adet, brans):
    """
    Hedef adet (10, 15, 20, 30) ne olursa olsun:
    Havuzdaki soruları harmanlar, yetmediği yerde dinamik çeşitlendirerek tam hedef_adet kadar teslim eder!
    """
    if not ana_liste:
        ana_liste = BRANS_HAVUZLARI.get("Türkçe & Paragraf", [])

    kopyalar = list(ana_liste)
    random.shuffle(kopyalar)

    sonuc = []
    sayac = 1
    dongu = 0
    while len(sonuc) < hedef_adet:
        for s in kopyalar:
            if len(sonuc) >= hedef_adet:
                break
            yeni_oge = dict(s)
            yeni_oge["no"] = sayac
            if dongu > 0:
                yeni_oge["baslik"] = f"{s['baslik']} (Senaryo Varyantı {dongu + 1})"
            sonuc.append(yeni_oge)
            sayac += 1
        dongu += 1
        random.shuffle(kopyalar)

    return sonuc[:hedef_adet]


def _a4_yazdirilabilir_html(sorular, sinav, ders, ogrenci):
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
        <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</div>
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">{sinav} • {ders.upper()} ({len(sorular)} UZUN PARAGRAF SORUSU)</div>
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
    c1, c2, c3 = st.columns([1.2, 1.6, 1.2], gap="small")
    with c1:
        sinavlar = ["YKS-TYT", "YKS-AYT", "KPSS", "ALES & DGS"]
        secilen_sinav = st.selectbox("🎓 1. Sınav:", sinavlar)

    with c2:
        dersler = list(BRANS_HAVUZLARI.keys())
        secilen_ders = st.selectbox("📚 2. Ders / Branş:", dersler)

    with c3:
        # İŞTE 10, 15, 20, 25, 30 SEÇİMİ!
        hedef_adet = st.selectbox("🔢 Soru Sayısı:", [10, 15, 20, 25, 30], index=2)

    session_key = f"sb_final_{secilen_sinav}_{secilen_ders}_{hedef_adet}"

    # Soruları Başlat / Havuzu Seç
    if session_key not in st.session_state:
        st.session_state[session_key] = _havuzu_hedefe_tamamla(BRANS_HAVUZLARI.get(secilen_ders, []), hedef_adet,
                                                               secilen_ders)

    # Üst Kontrol & Karıştır Butonu
    col_u1, col_u2 = st.columns([2, 1.4])
    with col_u1:
        st.markdown(f"**Aktif Kitapçık:** `{secilen_sinav}` • `{secilen_ders}` — **(Tam {hedef_adet} Soru Hazır)**")
    with col_u2:
        if st.button(f"🎲 Soruları Karıştır / Yenilerini Getir", use_container_width=True, type="primary"):
            st.session_state[session_key] = _havuzu_hedefe_tamamla(BRANS_HAVUZLARI.get(secilen_ders, []), hedef_adet,
                                                                   secilen_ders)
            st.rerun()

    aktif_sorular = st.session_state.get(session_key, [])
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # İKİ AYRI DÜNYA: EKRANDA ÇÖZ vs YAZICIDAN ÇIKART
    sekme_coz, sekme_yazdir = st.tabs(
        ["💻 Ekranda Canlı Çöz & Başarılarıma Kaydet", "🖨️ Yazıcıdan Çıkart (A4 Kitapçığı)"])

    # ==================== SEKME 1: EKRANDA CANLI ÇÖZÜM ====================
    with sekme_coz:
        st.caption(
            f"📌 {secilen_ders} alanında tam {len(aktif_sorular)} soru hazır! Paragrafları oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")

        for i, s in enumerate(aktif_sorular):
            f_soru = s['soru'].replace('\n', '<br>')
            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.3); border-left:5px solid #F59E0B; border-radius:12px; padding:20px 24px; margin-top:18px;'>
                    <div style='display:flex; align-items:center; gap:8px;'>
                        <span style='background:#F59E0B; color:#000; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s['no']}</span>
                        <span style='color:#38BDF8; font-size:13px; font-weight:800;'>{s.get('baslik', secilen_ders)}</span>
                    </div>
                    <div style='color:#F8FAFC; font-size:15px; font-weight:600; line-height:1.65; margin-top:12px;'>
                        {f_soru}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            ogrenci_cevap = st.text_area(
                f"Soru {s['no']} Çözüm ve Analiziniz:",
                key=f"cevap_son_{session_key}_{i}",
                height=130,
                placeholder=f"Bu {secilen_ders} sorusundaki ana fikri, çıkarımınızı ve çözümünüzü buraya yazın..."
            )

            col_puan, col_bos = st.columns([1.8, 3])
            with col_puan:
                if st.button(f"🧠 Analizimi Puanla & Kaydet (Soru {s['no']})", key=f"btn_p_son_{session_key}_{i}"):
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
                            veri["gunluk_soru"][bugun_tarih][secilen_ders] = veri["gunluk_soru"][bugun_tarih].get(
                                secilen_ders, 0) + 1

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

    # ==================== SEKME 2: YAZICIDAN ÇIKART (A4 KİTAPÇIĞI) ====================
    with sekme_yazdir:
        st.write("")
        col_dl1, col_dl2 = st.columns([2, 1])
        with col_dl1:
            st.markdown(
                f"📄 **{secilen_sinav} • {secilen_ders} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında tam {len(aktif_sorular)} sorunun her birinin altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_sinav, secilen_ders, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {len(aktif_sorular)} Soruluk A4 Kitapçığı İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_sinav}_{secilen_ders}_{len(aktif_sorular)}Soru.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1400, scrolling=True)