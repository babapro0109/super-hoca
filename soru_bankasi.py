# -*- coding: utf-8 -*-
import os, json, re, datetime, time, random
import streamlit as st
import gemini

# --- HER BİR BRANŞ İÇİN TAM 15 ADET ANALİTİK VE AÇIK UÇLU SORU ---
BRANS_HAVUZLARI = {
    "Türkçe & Paragraf": [
        {"no": 1, "soru": "Geleneksel çağda unutmak zihnin bir kusuru değil, insanı geçmişin yükünden kurtaran arınma kalkanıydı. Dijital çağ ise her anı kaydederek insanı geçmişin prangalarına mahkum etti. Yazarın 'unutma hakkı' savunusu insan psikolojisi açısından neyi amaçlamaktadır?", "cevap": "Geçmiş yanılgıların ebediyen yaftalanmasını önleyip bireye kendini yeniden inşa etme ve dönüşme özgürlüğü kazandırmayı amaçlar."},
        {"no": 2, "soru": "Bir videoya birkaç dakika bile tahammül edemeyen modern dikkat erozyonu derin tefekkürü yok etmektedir. Sanat ve felsefe durup beklemeyi şart koşarken hız kültürü bilgelik yerine neyi ikame etmektedir?", "cevap": "Derin anlama yerine anlık tüketilen yüzeysel enformasyon kırıntılarını ikame etmektedir."},
        {"no": 3, "soru": "Geleneksel mahalle insani ölçekte dayanışma üretirken gökyüzünü yırtan beton kuleler bireyi cam kafeslere hapsetti. 'Mekan mimari bir ahlaktır' sözüyle vurgulanan temel ilişki nedir?", "cevap": "Fiziki mekanın tasarımı bireyin sosyalleşme, empati kurma ve yalnızlaşma biçimini doğrudan belirler."},
        {"no": 4, "soru": "Hüzün, keder, yeis ve kahır gibi zengin nüansları tek bir sarı ağlayan emojiye indirgeyen bir neslin düşünce üretme kapasitesindeki temel kısıt ne olacaktır?", "cevap": "Dilde kelimesi olmayan soyut duygular zihinde işlenemez; kavram yoksullaşması düşünceyi sığlaştırır."},
        {"no": 5, "soru": "Bir algoritma Rembrandt üslubunda kusursuz bir portre çizebilir ama ona sanat eseri denemez. Sanatı teknik mükemmellikten ayıran asıl insani unsur nedir?", "cevap": "Sanatçının varoluşsal sancısı, acıları ve bilincidir; makinede acı ve ölüm kaygısı yoktur."},
        {"no": 6, "soru": "Fromm'un 'Sahip Olmak' ile 'Olmak' ayrımında, sürekli eşya satın alarak içsel boşluğu kapatmaya çalışan modern insanın düştüğü temel yanılsama nedir?", "cevap": "Kimliğin satın alınan nesnelerle tamamlanacağını sanması; oysa gerçek doyum insanın kendi özünü üretmesindedir."},
        {"no": 7, "soru": "Bir ağaca tırmanma yarışına maymunla balığı aynı anda sokan eğitim sistemi balığa ne hissettirir? Eleştirilen mantık nedir?", "cevap": "Balık hayatı boyunca aptal olduğuna inanır; tek tip standart sınav bireysel dehaları köreltir."},
        {"no": 8, "soru": "Popper'a göre bir teoriyi bilimsel kılan doğrulanabilir olması değil çürütülebilir (yanlışlanabilir) olmasıdır. Bu yaklaşım dogmatizmi nasıl önler?", "cevap": "Hiçbir bilgiyi mutlak tabulaştırmaz, sürekli şüphe ve test ile yeni doğrulara kapı aralar."},
        {"no": 9, "soru": "İnsanın kendini doğanın efendisi sayıp onu hammadde deposu görmesinin doğurduğu küresel kriz hangi felsefi yanılgıdan kaynaklanır?", "cevap": "İnsanın doğadan bağımsız olduğu zannı; oysa insan doğaya muhtaçtır, doğa insana değil."},
        {"no": 10, "soru": "'Geçmişini bilmeyen millet hafızasını kaybetmiş insana benzer' benzetmesinde kolektif hafızanın toplumsal gelecekteki rolü nedir?", "cevap": "Geçmişin krizlerinden ders çıkarılmadığında aynı felaketler kaçınılmaz olarak tekrar yaşanır."},
        {"no": 11, "soru": "Dijital bildirim bombardımanı altında kitap sayfalarında derinleşemeyen zihnin kaybettiği en büyük zihinsel yetenek nedir?", "cevap": "Düşünceleri sentezleme, uzun vadeli sabır ve alt metinleri kavrama derinliğidir."},
        {"no": 12, "soru": "Bireylerin sosyal medyada sadece kendi fikirlerini doğrulayan çevreleri takip etmesi eleştirel aklı nasıl zehirler?", "cevap": "Farklı argümanlarla temas kesilir, önyargılar kemikleşir ve dogmatik bir kutuplaşma doğar."},
        {"no": 13, "soru": "Yaşadığı her anı fotoğraflayıp onay (beğeni) arayan günümüz insanının 'yaşama eylemi' ile 'gösterme eylemi' arasındaki çelişki nedir?", "cevap": "Anın tadını çıkarmak yerine başkalarının gözündeki imajı kutsanmakta, gerçek deneyim yitirilmektedir."},
        {"no": 14, "soru": "Aşırı süslü ve sanatlı bir üslubun anlatımda duruluk ilkesini zedeleyerek okurla bağ kuramamasının sebebi nedir?", "cevap": "Biçim içeriğin önüne geçer, duygu süsün altında ezilerek yapaylaşır."},
        {"no": 15, "soru": "Düşüncenin kabalaşması ile dildeki nezaket kelimelerinin kaybolması arasındaki doğrusal bağı açıklayınız.", "cevap": "Kelimeler zihinsel tavrı şekillendirir; dildeki kabalık toplumsal hoşgörüsüzlüğü ve öfkeyi tetikler."}
    ],
    "Tarih": [
        {"no": 1, "soru": "'Milletin bağımsızlığını yine milletin azim ve kararı kurtaracaktır' maddesi Osmanlı monarşisine karşı neden örtülü bir ihtilal çağrısıdır?", "cevap": "Egemenliğin kaynağını saraydan alıp halkın iradesine bağlayarak cumhuriyetin meşruiyet temelini atmıştır."},
        {"no": 2, "soru": "Baltalimanı Antlaşması ile yabancı tüccarlara iç gümrük muafiyeti verilmesi Osmanlı yerli lonca esnafını nasıl çökertmiştir?", "cevap": "Fabrika üretimi ucuz İngiliz malları pazarı istila etmiş, yerli el tezgahları rekabet edemeyerek iflas etmiştir."},
        {"no": 3, "soru": "Ümit Burnu'nun keşfiyle ticaret yollarının okyanuslara kayması Osmanlı'nın jeopolitik ve mali gücünü nasıl sarsmıştır?", "cevap": "Akdeniz transit gümrük gelirleri buharlaşmış, devleti kapitülasyon tavizlerine mahkum etmiştir."},
        {"no": 4, "soru": "Milliyetçilik akımının çok uluslu Osmanlı'da özellikle Hristiyan Balkan tebaasında hızla isyana dönüşme gerekçesi nedir?", "cevap": "Büyük devletlerin kışkırtması ve her milletin kendi bağımsız devletini kurma ideali imparatorluğu parçalamıştır."},
        {"no": 5, "soru": "Padişahın 'Ben dahi bu kanunlara uyacağım' demesi Türk anayasal tarihinde neden mutlak bir kırılma noktasıdır?", "cevap": "Padişah keyfi otoritesini ilk kez yazılı bir yasanın altına bağlamış, hukuk devleti anlayışı doğmuştur."},
        {"no": 6, "soru": "Merkezi Roma otoritesinin çökmesiyle halkın yerel şato sahiplerine sığınması Avrupa'da hangi sosyo-ekonomik düzeni doğurdu?", "cevap": "Can güvenliği karşılığı toprağını teslim eden köylülerle toprağa dayalı feodalite (derebeylik) düzeni kuruldu."},
        {"no": 7, "soru": "Gediz Muharebesi sonrası gerilla Kuvayı Milliye birliklerinin kaldırılarak düzenli orduya geçilmesinin zorunlu askeri sebebi nedir?", "cevap": "Gerilla işgali oyalayabilirdi ancak düzenli Yunan ordusunu yurttan taarruzla atacak disipline sahip değildi."},
        {"no": 8, "soru": "Lozan'da Türkiye'nin kapitülasyonların koşulsuz kaldırılmasında diretmesinin tam bağımsızlık ilkesiyle bağı nedir?", "cevap": "Yabancılara yargı ve vergi muafiyeti tanıyan kapitülasyonlar bir devletin egemenliğini felç eden en ağır prangaydı."},
        {"no": 9, "soru": "Kut inancına sahip hakanın yetkilerinin Töre kuralları ve Kurultay ile sınırlandırılması yönetimde neyi engellemiştir?", "cevap": "Hakanın keyfi bir tiran olmasını engellemiş, halka ve adalete hesap verme zorunluluğu getirmiştir."},
        {"no": 10, "soru": "Medrese, mektep ve yabancı okulların tek çatı altında MEB'e bağlanması toplumdaki hangi tehlikeli yarılmayı önlemiştir?", "cevap": "Aynı millet içinde birbiriyle çatışan üç farklı dünya görüşünde nesil yetişmesini engelleyip kültür birliği kurmuştur."},
        {"no": 11, "soru": "II. Mahmut'un taşradaki güçlü ayanlarla Sened-i İttifak imzalamasının merkezi otorite açısından çelişkisi nedir?", "cevap": "Padişah kendi otoritesine rakip yerel güçleri hukuken tanımak zorunda kalmış, zayıflığını belgelemiştir."},
        {"no": 12, "soru": "İtilaf devletlerinin Mondros 7. maddesini (stratejik noktaları işgal hakkı) koydurma gayesi neydi?", "cevap": "Tüm Anadolu'yu uluslararası hukuka uygunmuş gibi göstererek istedikleri an işgal etme kılıfı hazırlamaktı."},
        {"no": 13, "soru": "TBMM açıldıktan hemen sonra çıkarılan Hıyanet-i Vataniye Kanunu ve İstiklal Mahkemeleri neyi amaçlamıştır?", "cevap": "Meclisin otoritesini tanımayan iç isyanları bastırmak ve asker kaçaklarını engelleyerek orduyu ayakta tutmaktır."},
        {"no": 14, "soru": "Kurtuluş Savaşı'nda tek bir mermi dahi atılmadan Doğu Trakya ve Boğazların kurtarılmasını sağlayan diplomatik zafer hangisidir?", "cevap": "Mudanya Ateşkes Antlaşması'dır; askeri başarı diplomasi masasında büyük bir kazanım getirmiştir."},
        {"no": 15, "soru": "Aşar vergisinin kaldırılması ve kadınlara seçme-seçilme hakkı verilmesi hangi temel ilkelerin birleşimidir?", "cevap": "Millet iradesini genele yayan Cumhuriyetçilik ile sınıfsız imtiyazsız adalet öngören Halkçılık ilkesidir."}
    ],
    "Matematik & Mantık": [
        {"no": 1, "soru": "4 şüpheliden sadece biri doğru söylüyor: Ahmet: 'Burak çaldı', Burak: 'Cemal yalan söylüyor', Cemal: 'Ahmet çalmadı', Deniz: 'Burak doğru söylüyor'. Hırsız kimdir?", "cevap": "Hırsız AHMET'tir. Burak doğruysa Cemal yalan söyler; Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir."},
        {"no": 2, "soru": "1000 şişeden 1'i zehirlidir ve 24 saatte öldürür. 10 fare ve 24 saatte zehirli şişe binary kodla nasıl kesin bulunur?", "cevap": "Şişeler 10 bitlik binary kodla numaralandırılır (2^10=1024). Ölen fareler 1, yaşayanlar 0 yazılarak şişe bulunur."},
        {"no": 3, "soru": "3 kapıdan birinde araba ikisinde keçi var. Birini seçtiniz, sunucu kalanlardan keçili olanı eledi. Kapı değiştirilmeli midir?", "cevap": "Kesinlikle değiştirilmelidir. İlk kapının ihtimali 1/3'tür; sunucunun elemesiyle kalan kapı 2/3 kazanma şansına çıkar."},
        {"no": 4, "soru": "A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dk köprüden en çok iki kişi tek meşaleyle en az kaç dakikada geçer?", "cevap": "17 dakikada. A-B geçer (2), A döner (1), en yavaşlar C-D geçer (10), B döner (2), A-B geçer (2). Toplam 17 dk."},
        {"no": 5, "soru": "Fiyat sabit tutulup paket gramajı %20 azaltıldığında birim fiyattaki reel zam yüzdesi kaçtır?", "cevap": "100 TL / 80 gr = 1.25 TL/gr olur; birim fiyattaki artış tam %25'tir."},
        {"no": 6, "soru": "Tamamen dolu sonsuz odalı otele yeni gelen 1 kişiye kimse atılmadan nasıl oda açılır?", "cevap": "Her misafir n numaralı odadan n+1 numaralı odaya kaydırılır, 1 numaralı oda yeni müşteriye boşaltılır."},
        {"no": 7, "soru": "2 mavi 3 kırmızı şapkadan ikisini gören ilk iki bilge rengini bilemezse 3. bilge kendi rengini nasıl kırmızı bulur?", "cevap": "Diğer ikisi mavi olsaydı 1. bilge anlardı; 2. de bilemediğine göre 3. bilge mavi olamaz, kırmızıdır."},
        {"no": 8, "soru": "[E], [K], [4], [7] kartlarında 'Seslinin arkası çift olmalı' kuralını doğrulamak için hangi iki kart çevrilmelidir?", "cevap": "[E] ve [7] kartları. Seslinin arkasında çift aranır, tek sayı olan 7'nin arkasında sesli çıkarsa kural çöker."},
        {"no": 9, "soru": "Biri hep doğrucu biri hep yalancı iki kardeşten doğru yolu bulmak için sorulacak tek soru nedir?", "cevap": "'Kardeşine sorsaydım doğru yol hangisi derdi?' sorusu. İkisi de yalan yolu gösterir, tersine gidilir."},
        {"no": 10, "soru": "Biri 7 biri 11 dakikalık iki kum saatiyle tam 15 dakika nasıl ölçülür?", "cevap": "İkisi başlar; 7 bittiğinde 11'likte 4 dk kalır (süre başlar). 11 bitince ters çevrilir: 4 + 11 = 15 dk."},
        {"no": 11, "soru": "Her gün alanını 2'ye katlayan nilüfer gölü 30 günde kaplıyorsa gölün yarısı kaçıncı günde kaplıdır?", "cevap": "29. günde. Her gün ikiye katlandığı için yarım göl bir günde tam göle ulaşır."},
        {"no": 12, "soru": "Bir sınıfta en az iki kişinin doğum gününün aynı olma olasılığının %50'yi aşması için kaç kişi yeterlidir?", "cevap": "Sadece 23 kişi yeterlidir; kombinasyonel ikili eşleşmeler olasılığı hızla katlar."},
        {"no": 13, "soru": "9 madeni paradan 1'i sahte ve hafiftir. İki kefeli teraziyle en az kaç tartımda kesin bulunur?", "cevap": "En az 2 tartımda. Paralar 3-3-3 ayrılır, ilk tartımda grup bulunur, ikinci tartımda tek para bulunur."},
        {"no": 14, "soru": "İki suçlu birbirini ele vermezse 1 yıl, biri satarsa 0'a 10 yıl, ikisi satarsa 5 yıl yatar. Neden 5 yılı seçerler?", "cevap": "Karşılıklı güvensizlik rasyonel bireyi en kötü senaryodan kaçmaya (itirafa) zorlar (Nash dengesi)."},
        {"no": 15, "soru": "20 metre kuyudaki salyangoz gündüz 5 m tırmanıp gece 4 m kayarsa kuyudan kaçıncı günde çıkar?", "cevap": "16. günde. 15. gün sonunda 15 metrededir; 16. gün gündüz 5 m tırmanarak 20. metreye (çıkışa) ulaşır."}
    ],
    "Felsefe": [
        {"no": 1, "soru": "[E], [K], [4], [7] kartlarında 'Seslinin arkası çift olmalı' kuralını doğrulamak için hangi iki kart çevrilmelidir?", "cevap": "[E] ve [7] kartları. Seslinin arkasında çift aranır, tek sayı olan 7'nin arkasında sesli çıkarsa kural çöker."},
        {"no": 2, "soru": "Mağaradaki zincirli insanların duvardaki gölgeleri tek hakikat sanması günümüz dijital dünyasında neye tekabül eder?", "cevap": "Sosyal medya algoritmalarının sunduğu filtrelenmiş yapay yankı odalarını mutlak gerçeklik zannetmeye tekabül eder."},
        {"no": 3, "soru": "Descartes'ın her şeyden şüphe ederken 'Düşünüyorum öyleyse varım' sonucuna ulaşmasının sarsılmaz mantığı nedir?", "cevap": "Şüphe etmek bir düşünme eylemidir; düşünce ise düşünen bir bilincin varlığını zorunlu kılar."},
        {"no": 4, "soru": "Bir esnafın müşteri kaybetmemek için dürüst tartması neden ahlaki değildir de vazife olduğu için tartması ahlakidir?", "cevap": "Menfaate dayalı eylem koşulludur; gerçek ahlak hiçbir dünyevi karşılık gözetmeyen saf iyi niyetli ödev bilincidir."},
        {"no": 5, "soru": "İnsanda varoluşun özden önce gelmesi ve fıtrat mazeretinin olmaması neden 'özgürlüğe mahkumiyet' olarak nitelenir?", "cevap": "İnsan seçim yapmaktan kaçamaz; tüm eylemlerinin ve kimliğinin mutlak sorumluluğu tek başına kendi omuzlarındadır."},
        {"no": 6, "soru": "Freni patlayan trenin 5 kişiyi kurtarmak için 1 kişiyi ezmesi faydacılık ile hak temelli ahlak arasında nasıl çatışır?", "cevap": "Faydacılık toplam can kaybını azaltmayı savunur; hak temelli etik masum bir insanı araç olarak feda etmeyi cinayet sayar."},
        {"no": 7, "soru": "Devletin olmadığı doğa durumunda 'insan insanın kurdudur' diyen Hobbes'a göre devletin varlık meşruiyeti nedir?", "cevap": "Herkesin herkesle savaşını bitiren, bireylere can ve mal güvenliği sağlayan tek meşru zor kullanma gücü olmasıdır."},
        {"no": 8, "soru": "İnsan zihninin doğuştan boş bir levha olduğunu savunan ampirizmin feodal soyluluk anlayışına vurduğu darbe nedir?", "cevap": "Kanda doğuştan gelen asalet iddiasını yıkmış; bilginin ve karakterin çevre ve eğitimle inşa edildiğini kanıtlamıştır."},
        {"no": 9, "soru": "Nietzsche'nin güçsüzlerin hınç duygusundan doğan tevazu ve boyun eğme ahlakını eleştirip Üstinsan'ı savunma sebebi nedir?", "cevap": "Köle ahlakı vasatlığı yüceltip yaşam enerjisini köreltir; Üstinsan dayatılan sürü ahlakını aşıp kendi değerini yaratandır."},
        {"no": 10, "soru": "Bostrom'un bir süper uygarlığın simülasyonunda yaşıyor olma ihtimalimizin gerçeğe göre katbekat yüksek olduğu tezi neye dayanır?", "cevap": "Sanal evrenler üretilebiliyorsa simülasyon sayısı fiziksel evren sayısını trilyonlarca katlar; duyular sinyalden ibarettir."},
        {"no": 11, "soru": "'Sorgulanmamış bir hayat yaşanmaya değmez' diyen Sokrates'in at sineği metaforuyla topluma yüklediği görev nedir?", "cevap": "Toplumun yerleşik dogmalarını ve rehavetini sorgulatıcı sorularla rahatsız ederek hakikate uyandırmaktır."},
        {"no": 12, "soru": "Stoacı felsefede mutluluğun 'kontrol edebildiğimiz şeyler' ile 'edemediğimiz şeyler' ayrımına dayanması ne demektir?", "cevap": "Dış olaylar elimizde değildir üzülmek anlamsızdır; elimizde olan tek şey olaylara karşı takındığımız zihinsel tavırdır."},
        {"no": 13, "soru": "İnsanın seçim yapma anında hissettiği baş dönmesini (kaygı) özgürlüğün bir bedeli olarak gören yaklaşımı açıklayınız.", "cevap": "Sonsuz olasılıklar karşısında karar vermek sorumluluk getirir; kaygı insanı bilinçli kılan varoluşsal bir uyanıştır."},
        {"no": 14, "soru": "Popüler kültür ve eğlence sektörünün kitleleri pasifleştirip eleştirel düşünceyi uyuşturan bir afyon olduğu eleştirisi nedir?", "cevap": "Standartlaştırılmış tüketim ürünleri bireye sahte mutluluk vererek kurulu adaletsiz düzeni sorgulamasını engeller."},
        {"no": 15, "soru": "Orta Çağ skolastiğine karşı doğanın gizemlerini deneyle çözüp tabiata hakim olmayı savunan pozitivist yaklaşım nedir?", "cevap": "Bilgi kuru bir teoloji tartışması değil, insanlığın doğayı dönüştürüp konforunu artıracağı pratik bir güç aracıdır."}
    ]
}

def _a4_tek_sayfa_baski_html(sorular, sinav, ders, ogrenci):
    """
    15 SORUYU TAM 1 TEK A4 SAYFASINA BASAN MİKRO DÜZEN:
    Yazıcıda kesinlikle Sayfa 1/1 çıkar. Hiçbir mavi renk yoktur, tamamen siyahtır.
    """
    soru_bloklari = ""
    cevap_bloklari = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', ' ')
        soru_bloklari += f"""
        <div class="p-kutu">
            <span class="p-no">{s['no']}.</span>
            <span class="p-metin">{f_soru}</span>
            <div class="p-cizgi">Cevap: ____________________________________________________________________</div>
        </div>
        """
        f_cvp = s['cevap'].replace('\n', ' ')
        cevap_bloklari += f"<span class='p-cvp'><b>{s['no']}:</b> {f_cvp} | </span>"

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>{sinav} {ders} - 1 Sayfalık A4 Föyü</title>
<style>
@page {{
    size: A4 portrait;
    margin: 5mm 6mm;
}}
body {{
    font-family: -apple-system, Arial, sans-serif;
    color: #000000 !important;
    background: #ffffff !important;
    margin: 0; padding: 0;
    font-size: 7.2pt;
    line-height: 1.15;
}}
.no-print {{
    text-align: right;
    padding: 6px;
    background: #f1f5f9;
    margin-bottom: 4px;
}}
.p-btn {{
    background: #000000;
    color: #ffffff;
    border: none;
    padding: 6px 14px;
    font-weight: 800;
    border-radius: 4px;
    cursor: pointer;
    font-size: 11px;
}}
.p-header {{
    border-bottom: 1.5px solid #000000;
    padding-bottom: 2px;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}}
.cift-sutun {{
    column-count: 2;
    column-gap: 5mm;
    column-rule: 0.5px solid #000000;
}}
.p-kutu {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin-bottom: 4px;
    padding-bottom: 2px;
    border-bottom: 0.5px dashed #666666;
}}
.p-no {{
    font-weight: 900;
    color: #000000;
    margin-right: 2px;
}}
.p-metin {{
    color: #000000;
    font-weight: 600;
}}
.p-cizgi {{
    color: #666666;
    font-size: 6.8pt;
    margin-top: 1px;
}}
.cevap-alani {{
    margin-top: 4px;
    padding-top: 2px;
    border-top: 1px solid #000000;
    font-size: 6.8pt;
    color: #000000;
}}
.p-cvp {{
    color: #000000;
}}
@media print {{
    .no-print {{ display: none !important; }}
}}
</style>
</head>
<body>
<div class="no-print">
    <button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Kaydet (TAM 1 SAYFA BASKI)</button>
</div>

<div class="p-header">
    <div>
        <span style="font-size: 9pt; font-weight: 900; color:#000;">T.C. ÖSYM & MEB AÇIK UÇLU DENEME FÖYÜ</span>
        <span style="font-size: 7.5pt; font-weight: 800; color:#000; margin-left: 6px;">{sinav} • {ders.upper()} (15 SORU)</span>
    </div>
    <div style="font-size: 7pt; color: #000; font-weight: 700;">
        Öğrenci: {ogrenci} | Tek Sayfa A4 Baskı
    </div>
</div>

<div class="cift-sutun">
    {soru_bloklari}
</div>

<div class="cevap-alani">
    <b>CEVAP ANAHTARI:</b> {cevap_bloklari}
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

    # 1. KONTROL ALANI: SINAV VE DERS
    c1, c2 = st.columns([1.5, 2], gap="medium")
    with c1:
        sinavlar = ["YKS-TYT", "YKS-AYT", "KPSS", "ALES & DGS"]
        secilen_sinav = st.selectbox("🎓 Sınav Seç:", sinavlar)
    with c2:
        dersler = list(BRANS_HAVUZLARI.keys())
        secilen_ders = st.selectbox("📚 Ders / Branş Seç:", dersler)

    aktif_sorular = BRANS_HAVUZLARI.get(secilen_ders, BRANS_HAVUZLARI["Türkçe & Paragraf"])
    ogrenci_adi = veri.get("isim", "Öğrenci")

    # YAZICI BUTONU (EN ÜSTTE)
    col_dl1, col_dl2 = st.columns([2.5, 1.5])
    with col_dl1:
        st.caption(f"📌 {secilen_ders} (Tam 15 Soru). Cevaplarını sorunun altındaki kutuya yaz ve puanlat; başarılarına anında işlensin!")
    with col_dl2:
        pdf_html = _a4_tek_sayfa_baski_html(aktif_sorular, secilen_sinav, secilen_ders, ogrenci_adi)
        st.download_button(
            label="🖨️ A4 Kitapçığı Yazdır (Tam 1 Sayfa)",
            data=pdf_html,
            file_name=f"A4_{secilen_sinav}_{secilen_ders}_15Soru_TekSayfa.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )

    # 2. BEYAZ A4 KAĞIDI (TAM ORTADA - SİMSİYAH YAZILI)
    st.markdown(f"""
    <div class='fiziksel-a4-kagit'>
        <div style='border-bottom: 3px solid #000000; padding-bottom: 10px; margin-bottom: 22px; display:flex; justify-content:space-between; align-items:flex-end;'>
            <div>
                <div style='font-size:18px; font-weight:900; color:#000000;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU DENEME KİTAPÇIĞI</div>
                <div style='font-size:13px; color:#000000; font-weight:900; margin-top:2px;'>{secilen_sinav} • {secilen_ders.upper()} (15 SORULUK AÇIK UÇLU TEST)</div>
            </div>
            <div style='text-align:right; font-size:12px; color:#000000; font-weight:800;'>
                Öğrenci: {ogrenci_adi} | Kitapçık: A
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 15 SORU TAMAMEN ALT ALTA SIRALI:
    for i, s in enumerate(aktif_sorular):
        f_soru = s['soru'].replace('\n', '<br>')

        # Soru Metni (Tamamen Siyah)
        st.markdown(f"""
            <div class='a4-soru-blogu'>
                <div>
                    <span class='a4-soru-no-rozet'>SORU {s['no']}</span>
                    <span style='font-size:14px; font-weight:900; color:#000000;'>[{s.get('baslik', secilen_ders)}]</span>
                </div>
                <div class='a4-soru-metni'>{f_soru}</div>
            </div>
        """, unsafe_allow_html=True)

        # HEMEN ALTINDAKİ CEVAP DEFTERİ ALANI
        ogrenci_cevap = st.text_area(
            f"Soru {s['no']} Analiz ve Çözümünüz:",
            key=f"cevap_15_net_{secilen_ders}_{i}",
            height=120,
            placeholder=f"Soru {s['no']} hakkındaki çözümünüzü, mantığınızı ve cevabınızı buraya yazın..."
        )

        # PUANLA BUTONU
        col_btn, col_exp = st.columns([1.8, 3])
        with col_btn:
            if st.button(f"🧠 Puanla & Başarılarıma Kaydet (#{s['no']})", key=f"btn_p_net_{secilen_ders}_{i}"):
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
                        st.success("🏆 Bu soru 'Haftalık Rapor' ve 'Başarılarım' karnene başarıyla kaydedildi! (+1 Soru)")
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