# -*- coding: utf-8 -*-
import os, json, re, datetime
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- HER BRANŞ İÇİN TAM 10 ADET DERİNLEMESİNE AÇIK UÇLU SORU ---
VARSAYILAN_SORU_HAVUZU = {
    "Türkçe & Paragraf": [
        {
            "no": 1, "baslik": "Kelimelerin Sessiz Mimarisi",
            "soru": "Bir yazar şöyle der: 'Yapay zekanın ürettiği metinler kusursuz bir dilbilgisine sahip olabilir ancak bir insanın kırık dökük cümlelerindeki yaşanmışlık sızısını asla taklit edemez.' Yazarın bu görüşünü edebi yaratıcılıkta 'kusursuz teknik' ile 'öznel insani deneyim' ilişkisi açısından yorumlayınız.",
            "cevap": "Edebiyat yalnızca kurallara uygun cümle dizimi değil; duyguların, zaafların ve öznel travmaların aktarımıdır. Yapay zeka var olan şablonları harmanlarken insan kendi kırılganlıklarından özgün bir üslup doğurur."
        },
        {
            "no": 2, "baslik": "Sokağın Dili ve Kalıcılık",
            "soru": "Kalıcı yazarların sadece kendi fildişi kulelerindeki iç dünyalarını değil, sokağın sesini ve halkın canlı dilini de eserlerine taşımasının edebiyatın kalıcılığı üzerindeki etkisini gerekçelendirerek tartışınız.",
            "cevap": "Toplumsal gerçeklikle temas etmeyen metinler dönemsel bir heves olarak kalır. İnsanlığın ortak acılarına, sokağın nabzına ve dilin yaşayan zenginliğine dokunan metinler zamana direnerek evrenselleşir."
        },
        {
            "no": 3, "baslik": "Çeviride Anlam Kaybı",
            "soru": "Bir dilden başka bir dile edebi metin çevrilirken 'Kelimeler çevrilir ama kültür çevrilemez' sözüyle anlatılmak istenen temel dilbilimsel zorluğu açıklayınız.",
            "cevap": "Her kelime ait olduğu toplumun tarihsel birikimini ve çağrışımlarını taşır. Sözlük karşılığı aktarılsa bile o kelimenin uyandırdığı kültürel duygu diğer dilde tam olarak karşılanamaz."
        },
        {
            "no": 4, "baslik": "Anlatımda Duruluk ve Süs",
            "soru": "Yazıda aşırı söz sanatları kullanmanın metnin anlatım gücünü zenginleştirmek yerine düşünceyi boğma riskini 'duruluk ilkesi' çerçevesinde değerlendiriniz.",
            "cevap": "Sanat fikrin önüne geçtiğinde okur mesaja değil biçime odaklanır. Duruluk ilkesi gereksiz süslerden arınmayı emreder; aşırı süs metni yapaylaştırarak samimiyetini zedeler."
        },
        {
            "no": 5, "baslik": "Dil ve Düşünce Etkileşimi",
            "soru": "Sapir-Whorf hipotezine göre bir insanın düşünce dünyasının sınırlarını konuştuğu dilin kelime hazinesi belirler. Bu görüşü bir kavramın dilde karşılığı olmaması durumu üzerinden tartışınız.",
            "cevap": "Dilde kelimesi olmayan bir kavramı zihinde berraklaştırmak çok zordur. Kelime dağarcığı dar olan bir birey karmaşık soyut düşünceleri formüle edemez, düşünme kapasitesi dilin sınırlarıyla kısıtlanır."
        },
        {
            "no": 6, "baslik": "Güvenilmez Anlatıcı Tekniği",
            "soru": "Modern edebiyatta yazarın olayları akıl sağlığı yerinde olmayan veya taraflı bir anlatıcının gözünden aktarmasının okurun metinle kurduğu etkileşime katkısını açıklayınız.",
            "cevap": "Okur pasif bir alıcı olmaktan çıkar, anlatıcının her söylediğini sorgulayan bir dedektif gibi metnin altındaki asıl hakikati inşa eden aktif bir katılımcıya dönüşür."
        },
        {
            "no": 7, "baslik": "Şiirde Anlam Kapalılığı",
            "soru": "Ahmet Haşim'in 'Şiirde anlam aramak, bülbülü eti için öldürmeye benzer' sözünü şiirin musiki ve çağrışım boyutu açısından yorumlayınız.",
            "cevap": "Şiir düzyazı gibi bilgi vermek için yazılmaz; hissettirmek, sezgisel bir estetik atmosfer yaratmak içindir. Şiiri tek bir düz anlama indirgemek onun çağrışım zenginliğini yok eder."
        },
        {
            "no": 8, "baslik": "Dijital Çağda Derin Okuma Kaybı",
            "soru": "Sosyal medya ve dijital ekranların insan zihnini hızlı ve yüzeysel taramaya (skimming) alıştırmasının, edebi romanları derinlemesine kavrama becerisine etkilerini yorumlayınız.",
            "cevap": "Kısa ve dopamin odaklı içerikler derin odaklanma kaslarını zayıflatır. Okur uzun betimlemelere ve karmaşık alt metinlere sabır gösteremez hale gelerek yüzeyselleşir."
        },
        {
            "no": 9, "baslik": "Metinlerarasılık ve Özgünlük",
            "soru": "'Yazılmış her metin, kendinden önce yazılmış metinlerin bir yankısıdır.' görüşü ışığında sanatta mutlak özgünlüğün mümkün olup olmadığını tartışınız.",
            "cevap": "Hiçbir yazar sıfırdan bir dil yaratamaz; geçmiş kültürel birikimden beslenir. Özgünlük tamamen yeni bir konu bulmak değil, var olan malzemeyi kendine has yeni bir bakışla yeniden harmanlamaktır."
        },
        {
            "no": 10, "baslik": "Açık Uçlu Edebi Sonlar",
            "soru": "Bir romanın sonunda olayların net bir çözüme kavuşturulmayıp sonun okurun hayal gücüne bırakılmasının estetik gerekçesini açıklayınız.",
            "cevap": "Hayatta her sorun net bir sonuca bağlanmaz. Açık uçlu sonlar eserin gerçekçilik etkisini artırır ve roman bittikten sonra bile okurun zihninde yaşamaya devam etmesini sağlar."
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
        },
        {
            "no": 3, "baslik": "Tanzimat Romanında Yanlış Batılılaşma",
            "soru": "Tanzimat Dönemi romanlarında (Felatun Bey ile Rakım Efendi, Araba Sevdası) Batılılaşmanın neden sadece giyim-kuşam ve lüks tüketim üzerinden bir karikatür olarak ele alındığını yorumlayınız.",
            "cevap": "Toplum Batı'nın bilim ve felsefesini değil yüzeysel tüketim kalıplarını taklit etmiştir. Yazarlar bu yozlaşmayı göstermek ve toplumu eğitmek için tipleri karikatürize ederek yansıtmıştır."
        },
        {
            "no": 4, "baslik": "Milli Edebiyat ve Yeni Lisan",
            "soru": "Ömer Seyfettin ve arkadaşlarının Genç Kalemler dergisinde başlattığı 'Yeni Lisan' hareketinin dildeki Arapça-Farsça gramer kurallarını tasfiye etmesinin ulus-devlet inşasındaki rolünü açıklayınız.",
            "cevap": "Halkın konuştuğu İstanbul Türkçesini yazı dili haline getirerek aydın ile halk arasındaki uçurumu kapatmış, milli bilincin geniş kitlelere yayılmasında temel araç olmuştur."
        },
        {
            "no": 5, "baslik": "İkinci Yeni ve Soyut İmge",
            "soru": "İkinci Yeni şairlerinin (Cemal Süreya, Edip Cansever, Ece Ayhan) dili deforme ederek 'akıl dışı imgeler' kurmasının 1950'ler Türkiye'sinin siyasal atmosferiyle bağını değerlendiriniz.",
            "cevap": "Baskıcı ve kısıtlayıcı siyasi ortamda açıkça konuşamayan aydınlar şiirde anlamsal kapalılığa sığınmış; dili kırarak iç dünyalarındaki huzursuzluğu soyut imgelerle dışa vurmuştur."
        },
        {
            "no": 6, "baslik": "Toplumcu Gerçekçilik ve Ağa-Köylü Çatışması",
            "soru": "Yaşar Kemal ve Kemal Tahir gibi toplumcu gerçekçi yazarların romanlarında ağa-köylü, fabrika-işçi çatışmasını ele alırken Marksist estetik ilkelerini nasıl kullandıklarını açıklayınız.",
            "cevap": "Edebiyatı toplumsal eşitsizlikleri teşhir etme ve ezilen sınıfların bilinçlenmesini sağlama aracı olarak görmüşler; çatışmayı diyalektik materyalizm mantığıyla kurgulamışlardır."
        },
        {
            "no": 7, "baslik": "Tasavvufta Mecazi ve Hakiki Aşk",
            "soru": "Fuzuli'nin Leyla ile Mecnun mesnevisinde Mecnun'un Leyla'ya duyduğu beşeri aşkın ilahi aşka dönüşme sürecinin tasavvufi basamaklarını açıklayınız.",
            "cevap": "Mecnun Leyla'nın fani güzelliğinde Tanrı'nın mutlak güzelliğini (tecelli) görmüş; maddi bedeni aşıp Yaratan'a ulaşarak nefis mertebelerinden geçip vahdet-i vücud sırrına ermiştir."
        },
        {
            "no": 8, "baslik": "Postmodernizmde Üstkurmaca",
            "soru": "Postmodern romanlarda yazarın anlatının içine girerek 'Bu bir romandır, ben de şu an bunu yazıyorum' demesinin (üstkurmaca tekniği) gerçeklik algısını nasıl yıktığını açıklayınız.",
            "cevap": "Klasik realizmin 'metin gerçek hayatın aynasıdır' yanılsamasını parçalar; okura okuduğu şeyin yalnızca bir kurgu ve dil oyunu olduğunu sürekli hatırlatır."
        },
        {
            "no": 9, "baslik": "Servet-i Fünun Melankolisi",
            "soru": "Tevfik Fikret ve Cenap Şahabettin gibi Servet-i Fünun yazarlarının eserlerinde sürekli kaçış (Yeşil Yurt arzusu), karamsarlık ve sonbahar temalarının baskın olmasının nedenlerini açıklayınız.",
            "cevap": "İkinci Abdülhamit döneminin sıkı sansür politikaları ve sosyal hayattan izole olmaları, onları toplumsal meselelerden uzaklaştırıp içe kapanık ve melankolik bir sanat anlayışına itmiştir."
        },
        {
            "no": 10, "baslik": "Dede Korkut'ta Geçiş Dönemi Özellikleri",
            "soru": "Dede Korkut Hikayeleri'nin İslamiyet öncesi Türk destan geleneği ile İslami kültür arasındaki 'geçiş dönemi' özelliklerini metindeki unsurlar üzerinden yorumlayınız.",
            "cevap": "Alplık geleneği ve Şamanist doğa motifleri devam ederken, kahramanların zor durumda Allah'a dua etmesi ve gaza anlayışının yerleşmesi iki kültürün iç içe geçtiğini gösterir."
        }
    ],
    "Matematik & Mantık": [
        {
            "no": 1, "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
            "soru": "Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin ifadeleri şöyledir:\n• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n• Deniz: 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'\nDedektif bu 4 kişiden SADECE BİRİNİN DOĞRU söylediğini tespit etmiştir. Buna göre evrakları çalan kimdir? Gerekçelendiriniz.",
            "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Bu durumda diğer ifadelerin tamamı yalan çıkar ve tek doğru şartı sağlanır."
        },
        {
            "no": 2, "baslik": "1000 İlaç Şişesi ve Binary Mantık",
            "soru": "1000 şurup şişesinden 1 tanesi zehirlidir. Zehirli damlayı tadan fare 24 saat sonra ölmektedir. Elinizde 10 fare ve sadece 24 saatlik tek bir test süresi vardır. İkili sayı sistemi (binary) mantığını kurarak zehirli şişeyi tek seferde nasıl bulursunuz?",
            "cevap": "1000 şişe 10 bitlik binary kodla numaralandırılır (2^10 = 1024 > 1000). 10 farenin her biri bir biti temsil eder. Ölen fareler '1', yaşayanlar '0' kabul edilerek zehirli şişe doğrudan bulunur."
        },
        {
            "no": 3, "baslik": "Üç Bilge ve Renkli Şapkalar",
            "soru": "Birbirini gören ancak kendi şapkasını göremeyen 3 bilgeye 3 kırmızı ve 2 mavi şapka arasından rastgele birer şapka takılır. 1. ve 2. bilge sırayla 'Rengimi bilmiyorum' der. Sıra 3. bilgeye geldiğinde 'Ben şapkamın kırmızı olduğunu kesin biliyorum' der. 3. bilge bunu nasıl bilmiştir?",
            "cevap": "Eğer diğer ikisi mavi olsaydı 1. bilge hemen bilirdi. 1. bilmediğine göre ikisi birden mavi değildir. 2. bilge de bilemediğine göre 3. bilge mavi olamaz; bunu anlayan 3. bilge kendi renginin kırmızı olduğunu çıkarır."
        },
        {
            "no": 4, "baslik": "Gece Köprü Geçişi ve Tek Meşale",
            "soru": "Dört kişi (A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dk) karanlıkta en fazla 2 kişi taşıyan bir köprüden tek meşaleyle geçecektir. İki kişi birlikte geçerken yavaş olanın hızında yürünür ve meşalenin geri getirilmesi şarttır. Dördü en az kaç dakikada karşıya geçer?",
            "cevap": "17 dakikada. 1) A ve B geçer (2 dk). 2) A meşaleyi geri getirir (1 dk, top: 3 dk). 3) En yavaş ikili C ve D geçer (10 dk, top: 13 dk). 4) Karşıdaki B meşaleyi getirir (2 dk, top: 15 dk). 5) A ve B birlikte geçer (2 dk, top: 17 dk)."
        },
        {
            "no": 5, "baslik": "Üç Şalter ve Kapalı Oda",
            "soru": "Dışarıdaki 1, 2, 3 numaralı şalterlerden sadece biri kapalı odadaki klasik akkor ampulü yakmaktadır. Odaya yalnızca BİR KEZ girme hakkınız olduğuna göre doğru şalteri kesin olarak nasıl anlarsınız?",
            "cevap": "1. şalteri açıp 10 dakika bekleyin ve kapatın. Hemen 2. şalteri açıp odaya girin. Lamba yanıyorsa 2'dir. Lamba sönük ama ampul sıcaksa 1'dir. Lamba sönük ve soğuksa hiç dokunulmayan 3 numaradır."
        },
        {
            "no": 6, "baslik": "Yalancılar Adası ve Tek Soru",
            "soru": "Biri hep doğru, diğeri hep yalan söyleyen iki kardeş bir yol ayrımında durmaktadır. Yollardan biri hedefe, diğeri uçuruma gider. Kardeşlerden birine sorulacak TEK BİR SORU ile doğru yol nasıl kesin bulunur?",
            "cevap": "'Diğer kardeşine doğru yolu sorsaydım bana nereyi gösterirdi?' sorusu sorulur. Her iki kardeş de kesinlikle YANLIŞ yolu gösterir. Gösterilen yolun tersine gidilerek doğru yol bulunur."
        },
        {
            "no": 7, "baslik": "Monty Hall Kapı Değiştirme Paradoksu",
            "soru": "3 kapıdan birinde araba, ikisinde keçi vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu içinde keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' der. Kazanma şansını artırmak için kapı değiştirilmeli midir?",
            "cevap": "KESİNLİKLE değiştirilmelidir. İlk seçilen kapının kazanma ihtimali 1/3'tür. Sunucu keçiyi elediği için kalan diğer kapının kazanma ihtimali 2/3'e (2 katına) çıkar."
        },
        {
            "no": 8, "baslik": "Wason Dört Kart Kuralı",
            "soru": "Masanın üzerinde [E], [K], [4], [7] kartları durmaktadır. 'Bir yüzde sesli harf varsa diğer yüzde çift sayı olmalıdır' kuralını doğrulamak için en az hangi iki kartı çevirmek zorundasınız?",
            "cevap": "[E] ve [7] kartları çevrilmelidir. [E] seslidir, arkasında çift sayı olduğunu teyit etmek gerekir. [7] tek sayıdır, arkasında sesli harf çıkarsa kural çöker. [4] ve [K] kuralı bozamaz."
        },
        {
            "no": 9, "baslik": "Sonsuz Otel ve Yeni Müşteri",
            "soru": "Sonsuz sayıda odası olan ve her odası tamamen dolu bir Hilbert Oteli'ne yeni bir müşteri gelir. Müdür kimseyi dışarı atmadan ve tek kişilik oda kuralını bozmadan yeni müşteriye nasıl yer açar?",
            "cevap": "Her müşteriye 'Oda numaranız n ise n+1 numaralı odaya geçin' anonsu yapılır. Herkes bir sonraki odaya kayar; böylece 1 numaralı oda tamamen boşalır ve yeni müşteri yerleştirilir."
        },
        {
            "no": 10, "baslik": "İki Kum Saati ile 15 Dakika",
            "soru": "Biri 7 dakikalık, diğeri 11 dakikalık iki kum saatini kullanarak tam 15 dakikalık süreyi nasıl ölçersiniz?",
            "cevap": "İkisini aynı anda başlatın. 7 bittiğinde 11'likte 4 dk kalır (bu anda süreyi başlatın). 11'lik bittiğinde 4 dk geçmiştir. Hemen 11'liği ters çevirip tam bitmesini bekleyin: 4 + 11 = 15 dakika ölçülür."
        }
    ],
    "Tarih": [
        {
            "no": 1, "baslik": "Amasya Genelgesi ve İhtilal Çağrısı",
            "soru": "Amasya Genelgesi'nde yer alan 'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır.' maddesi, Osmanlı mutlakiyet rejimine karşı üstü örtülü bir milli egemenlik ve ihtilal çağrısı mıdır? Tarihsel bağlamda açıklayınız.",
            "cevap": "Evet, doğrudan bir ihtilal bildirgesidir. İstanbul Hükümeti'nin görevini yapamadığı belirtilmiş; kurtuluşun adresi saray değil millet iradesi olarak tanımlanarak TBMM ve cumhuriyetin temeli atılmıştır."
        },
        {
            "no": 2, "baslik": "Sanayi İnkılabı ve Loncaların Çöküşü",
            "soru": "Sanayi Devrimi'nin Osmanlı Devleti üzerindeki etkisini geleneksel lonca teşkilatının çöküşü ve 1838 Baltalimanı Antlaşması ile açık pazar haline geliş süreci açısından yorumlayınız.",
            "cevap": "Osmanlı el tezgahları Avrupa'nın ucuz fabrika mallarıyla rekabet edemeyip iflas etmiş; düşük gümrük vergileriyle ülke hammadde satan ve işlenmiş sanayi ürünü ithal eden dışa bağımlı bir pazara dönüşmüştür."
        },
        {
            "no": 3, "baslik": "Coğrafi Keşifler ve Akdeniz Ticareti",
            "soru": "Ümit Burnu'nun keşfiyle İpek ve Baharat yollarının okyanuslara kaymasının Osmanlı ekonomik yapısına ve Akdeniz limanlarına vurduğu darbeyi değerlendiriniz.",
            "cevap": "Akdeniz ticareti önemini yitirmiş, Osmanlı'nın gümrük gelirleri hızla erimiştir. Ticareti canlandırmak için Avrupalılara verilen kapitülasyonlar ise uzun vadede devletin egemenliğini zedelemiştir."
        },
        {
            "no": 4, "baslik": "Fransız İhtilali ve Milliyetçilik",
            "soru": "Fransız İhtilali ile yayılan milliyetçilik fikrinin çok uluslu Osmanlı İmparatorluğu'nda özellikle Balkan halkları üzerinde yarattığı çözülme sürecini analiz ediniz.",
            "cevap": "Balkanlardaki Hristiyan topluluklar bağımsızlık talebiyle ayaklanmış (Sırp ve Yunan isyanları); Avrupalı devletlerin kışkırtmasıyla Osmanlı toprak bütünlüğü parçalanma sürecine girmiştir."
        },
        {
            "no": 5, "baslik": "Tanzimat Fermanı ve Hukukun Üstünlüğü",
            "soru": "1839 Tanzimat Fermanı ile padişahın kendi yetkilerini kanun gücüyle sınırlandırmasının Türk anayasal tarihindeki dönüm noktası değerini açıklayınız.",
            "cevap": "Padişah ilk kez kanunların üstünlüğünü kabul etmiş; can, mal ve namus güvenliği devlet teminatına alınarak mutlak monarşiden meşrutiyete giden anayasal sürecin kapısı aralanmıştır."
        },
        {
            "no": 6, "baslik": "Kavimler Göçü ve Roma'nın Yıkılışı",
            "soru": "Hunların batıya hareketiyle başlayan Kavimler Göçü'nün Roma İmparatorluğu'nu ikiye bölmesi ve Avrupa'da feodalite (derebeylik) rejimini doğurmasının mekanizmasını açıklayınız.",
            "cevap": "Barbar kavimlerin akınlarıyla merkezi otorite çökmüş; krallar halkı koruyamayınca halk şatolara ve yerel beylere (senyör) sığınmış, böylece toprağa dayalı feodal düzen kurulmuştur."
        },
        {
            "no": 7, "baslik": "Kuvayı Milliye'den Düzenli Orduya Geçiş",
            "soru": "Kurtuluş Savaşı'nda halk direnişi olan Kuvayı Milliye birliklerinin kaldırılıp düzenli orduya geçilmesinin askeri ve siyasi zorunluluklarını gerekçelendiriniz.",
            "cevap": "Kuvayı Milliye gerilla taktiğiyle Yunan ordusunu durdurmaya yetmiyor, yalnızca oyalıyordu. Ayrıca merkezi otoriteyi tanımayan başına buyruk tutumları kesin bir zafer için düzenli orduyu şart kılmıştır."
        },
        {
            "no": 8, "baslik": "Lozan'da Kapitülasyonların Kaldırılması",
            "soru": "Lozan Barış Antlaşması'nda Türkiye'nin adli, mali ve ekonomik kapitülasyonların tavizsiz kaldırılmasını şart koşmasının 'tam bağımsızlık' ilkesi açısından önemini açıklayınız.",
            "cevap": "Kapitülasyonlar yabancı devletlere kendi topraklarında ayrıcalıklı yargı ve vergi muafiyeti tanıyordu. Kaldırılmasıyla Türkiye ekonomik egemenliğini geri almış ve bağımsız bir ulus-devlet olmuştur."
        },
        {
            "no": 9, "baslik": "İslamiyet Öncesi Kurultay ve Kut İnancı",
            "soru": "Eski Türk devletlerinde hakanın yetkilerini sınırlayan 'Kurultay' meclisi ile hükümdarlık yetkisinin tanrısal olduğuna inanılan 'Kut' inancı arasındaki dengeyi yorumlayınız.",
            "cevap": "Kut inancı hakana meşruiyet sağlasa da hakan mutlak bir tiran değildi; töre kuralları ve boy beylerinin katıldığı Kurultay kararları hakanın icraatlarını denetleyip sınırlandırıyordu."
        },
        {
            "no": 10, "baslik": "Tevhid-i Tedrisat ve Eğitimde Birlik",
            "soru": "1924 Tevhid-i Tedrisat Kanunu ile medreseler, azınlık okulları ve modern okulların tek çatı altında MEB'e bağlanmasının kültürel çatışmaları önlemedeki rolünü açıklayınız.",
            "cevap": "Farklı zihniyet ve dünya görüşüne sahip üç farklı neslin yetişmesini engellemiş; laik, çağdaş ve milli bir ortak kültür kimliği inşa ederek toplumdaki çatışmaları sonlandırmıştır."
        }
    ],
    "Felsefe & Düşünce": [
        {
            "no": 1, "baslik": "Wason Dört Kart Kuralı",
            "soru": "Masanın üzerinde [E], [K], [4], [7] kartları durmaktadır. 'Bir yüzde sesli harf varsa diğer yüzde çift sayı olmalıdır' kuralını doğrulamak için en az hangi iki kartı çevirmek zorundasınız? Mantığını kurunuz.",
            "cevap": "[E] ve [7] kartları çevrilmelidir. [E] seslidir, arkasında çift sayı olduğunu teyit etmek gerekir. [7] tek sayıdır; arkasında sesli harf çıkarsa kural çöker. [4] ve [K] kuralı bozamaz."
        },
        {
            "no": 2, "baslik": "Platon'un Mağara Alegorisi",
            "soru": "Platon'un mağara benzetmesinde zincire vurulmuş insanların duvardaki gölgeleri tek gerçeklik sanmasını günümüz kitle iletişim araçları ve sosyal medya algısı açısından yorumlayınız.",
            "cevap": "İnsanlar ekranlarda sunulan filtrelenmiş yapay imgeleri hakikat zannetmektedir. Mağaradan çıkıp güneşe (gerçeğe) bakmak eleştirel düşünceyle dijital illüzyonları sorgulamayı gerektirir."
        },
        {
            "no": 3, "baslik": "Descartes'ın Metodik Şüphesi",
            "soru": "Descartes'ın her şeyden şüphe ederek başladığı sorgulamasında en sonunda 'şüphe ettiğinden şüphe edemeyeceği' noktasına ulaşıp 'Düşünüyorum öyleyse varım' demesinin mantıksal ispatını açıklayınız.",
            "cevap": "Duyular insanı yanıltabilir fakat şüphe etmek bir düşünme eylemidir; düşünmek için düşünen bir bilincin var olması zorunludur. Düşünce kendi varlığının en kesin kanıtıdır."
        },
        {
            "no": 4, "baslik": "Kant'ın Ödev Ahlakı ve Koşulsuz Buyruk",
            "soru": "Kant'a göre bir esnafın 'müşteri kaybetmemek için dürüst tartması' neden ahlaki değildir de 'dürüst olmak ödev olduğu için doğru tartması' ahlakidir? Niyet-fayda ikilemini açıklayınız.",
            "cevap": "Fayda odaklı eylem koşulludur; menfaat bittiğinde dürüstlük de biter. Gerçek ahlak hiçbir kişisel çıkar gözetmeksizin sırf görev olduğu için yapılan saf iyi niyetten doğar."
        },
        {
            "no": 5, "baslik": "Sartre ve Varoluşçuluk",
            "soru": "Jean-Paul Sartre'ın 'Varoluş özden önce gelir' sözünü insanın seçim yapma özgürlüğü ve kaderini kendisinin belirlemesi sorumluluğu açısından yorumlayınız.",
            "cevap": "İnsan önceden belirlenmiş sabit bir fıtratla doğmaz; dünyada önce var olur, ardından yaptığı eylemler ve kararlarla kendi kimliğini (özünü) inşa eder. İnsan özgürlüğe mahkumdur."
        },
        {
            "no": 6, "baslik": "Otonom Araç ve Tramvay Paradoksu",
            "soru": "Freni patlayan bir otonom aracın 5 kişiyi ezmek yerine direksiyonu kırıp 1 kişiyi ezmesi kararını faydacılık (Bentham) ve birey hakları etiği (Kant) açısından kıyaslayınız.",
            "cevap": "Faydacılık en çok sayıda insanın mutluluğu için 1 kişiyi feda etmeyi rasyonel görür. Kantçı etik ise masum bir insanı diğerlerinin kurtuluşu için araç olarak kullanmayı kesinlikle reddeder."
        },
        {
            "no": 7, "baslik": "Hobbes ve İnsan İnsanın Kurdudur",
            "soru": "Thomas Hobbes'un doğa durumunu 'herkesin herkese karşı savaşı' olarak tanımlayıp güçlü bir devlet otoritesini (Leviathan) zorunlu görmesinin antropolojik gerekçesini açıklayınız.",
            "cevap": "İnsan doğası gereği bencil ve çıkarlarının peşindedir; yasalar ve cezalandırıcı bir güç olmazsa sürekli bir kaos ve ölüm korkusu hakim olur, toplum sözleşmesi devleti zorunlu kılar."
        },
        {
            "no": 8, "baslik": "Epistemolojide Rasyonalizm vs Ampirizm",
            "soru": "Bilginin kaynağını doğuştan gelen akla bağlayan Descartes ile 'Zihin boş bir levhadır (Tabula Rasa)' diyerek deneyimi savunan Locke arasındaki uzlaşmaz zıtlığı açıklayınız.",
            "cevap": "Rasyonalizm mantık ve matematiği doğuştan zihinde var kabul eder; ampirizm ise duyular olmaksızın zihnin hiçbir kavram üretemeyeceğini, tüm bilginin beş duyuyla kazanıldığını savunur."
        },
        {
            "no": 9, "baslik": "Nietzsche ve Efendi-Köle Ahlakı",
            "soru": "Nietzsche'nin zayıfların ve ezilenlerin güçlüleri dizginlemek için geliştirdiği merhamet ve tevazu ahlakını (köle ahlakı) yaşam enerjisini köreltici bulmasını yorumlayınız.",
            "cevap": "Köle ahlakı hınç duygusundan doğmuştur; güçlülerin yaşam arzusunu bastırıp vasatlığı yüceltir. Nietzsche insanın kendi değerlerini kendi yaratan bir 'Üstinsan' olmasını savunur."
        },
        {
            "no": 10, "baslik": "Simülasyon Argümanı ve Şüphecilik",
            "soru": "Nick Bostrom'un 'Çok gelişmiş bir uygarlığın bilgisayar simülasyonu içinde yaşıyor olma ihtimalimiz gerçeğe göre çok daha yüksektir' tezini duyuların güvenilirliği açısından tartışınız.",
            "cevap": "Teknolojik gelişim sonsuz sayıda simülasyon yaratmaya imkan veriyorsa sanal evren sayısı gerçek evren sayısını katlar. Bize gelen duyusal verilerin dijital bir kod olmadığını kanıtlamak imkansızdır."
        }
    ]
}


def _ai_yeni_sorular_uret(brans, konu):
    prompt = (
        f"ÖSYM YKS ve ALES standartlarında {brans} alanında tam 10 adet derinlemesine analitik, açık uçlu ve çok kaliteli YORUM VE MUHAKEME SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D GİBİ ÇOKTAN SEÇMELİ ŞIKLAR KULLANMA!\n"
        "Her soruyu şu formatta alt alta yaz:\n"
        "[SORU] [Başlık] Soru metni buraya\n"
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
    return sorular if len(sorular) >= 5 else VARSAYILAN_SORU_HAVUZU.get(brans,
                                                                        VARSAYILAN_SORU_HAVUZU["Matematik & Mantık"])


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
                <div class="cizgi-etiket">ÖĞRENCİ ÇÖZÜM VE YORUM ALANI:</div>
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
    margin-bottom: 20px;
    padding-bottom: 14px;
    border-bottom: 1px dashed #cbd5e1;
}}
.soru-header {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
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
    font-size: 12.5px;
    font-weight: 800;
    color: #2563eb;
}}
.soru-metin {{
    font-size: 12px;
    font-weight: 600;
    line-height: 1.5;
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
    col1, col2 = st.columns([1.5, 1], gap="medium")
    with col1:
        brans_listesi = list(VARSAYILAN_SORU_HAVUZU.keys())
        secilen_brans = st.selectbox("📚 Ders / Branş Seç:", brans_listesi)
    with col2:
        session_key = f"sb_brans_v3_{secilen_brans}"
        if session_key not in st.session_state:
            st.session_state[session_key] = VARSAYILAN_SORU_HAVUZU.get(secilen_brans, [])

        if st.button(f"⚡ {secilen_brans} İçin 10 Yeni Soru Üret", use_container_width=True, type="primary"):
            with st.spinner(f"Süper Hoca {secilen_brans} için 10 yeni analitik soru hazırlıyor..."):
                yeni = _ai_yeni_sorular_uret(secilen_brans, "Yeni Nesil ÖSYM Muhakemesi")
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
            f"📌 {secilen_brans} alanında tam {len(aktif_sorular)} soru hazır! Soruları oku, analizini yaz ve puanlat. Çözdüğün her soru otomatik olarak 'Başarılarım' ve 'Haftalık Rapor' sayfana işlenir!")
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
                placeholder="Bu soru hakkındaki çözüm adımlarını, çıkarımını ve mantığını buraya yaz..."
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
                f"📄 **{secilen_brans} A4 Çıktı Önizlemesi:** Bu föy yazdırıldığında tam 10 sorunun her birinin altında **5 satırlık geniş çizgili cevap alanı** ve en arkasında **Model Cevaplar** yer alır.")
        with col_dl2:
            pdf_html = _a4_yazdirilabilir_html(aktif_sorular, secilen_brans, ogrenci_adi)
            st.download_button(
                label=f"🖨️ {secilen_brans} (10 Soru) A4 İndir / Yazdır",
                data=pdf_html,
                file_name=f"A4_{secilen_brans}_10Soru_Kitapcik.html",
                mime="text/html",
                use_container_width=True,
                type="primary"
            )

        components.html(pdf_html, height=1300, scrolling=True)