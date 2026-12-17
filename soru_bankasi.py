# -*- coding: utf-8 -*-
import os, json, re, random
import streamlit as st
import gemini

# --- UZUN METİNLİ, SENARYOLU VE YENİ NESİL 10 MANTIK VE AKIL YÜRÜTME SORUSU ---
VARSAYILAN_UZUN_MANTIK_A4 = [
    {
        "no": 1,
        "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
        "soru": "Bir şirketin ana kasasından mesai bitiminde önemli miktarda evrak çalınmıştır. Olay anında binada sadece dört çalışan (Ahmet, Burak, Cemal ve Deniz) bulunmaktadır. Şirket dedektifi şüphelileri sorguladığında şu ifadeleri almıştır:\n\n"
                "• Ahmet: 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'\n"
                "• Burak: 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'\n"
                "• Cemal: 'Hırsızlığı kesinlikle Ahmet yapmadı.'\n"
                "• Deniz: 'Burak doğru söylüyor, ben kasanın şifresine sahiptim ama kasaya dokunmadım.'\n\n"
                "Dedektif, bu dört kişiden SADECE BİR TANESİNİN doğru söylediğini, diğer üçünün ise tamamen yalan söylediğini tespit etmiştir. Buna göre evrakları çalan kişi kimdir? İfadelerin doğruluk analizini adım adım yaparak gerekçelendiriniz.",
        "cevap": "Hırsızlığı yapan kişi AHMET'tir. Analiz: Eğer Ahmet doğru söylüyorsa Burak suçludur ve Cemal'in 'Ahmet yapmadı' ifadesi de doğru olurdu (iki doğru çıkardı, çelişki). Eğer Cemal doğru söylüyorsa Ahmet suçsuz olurdu fakat diğer üç ifade yalan olmalıdır. Burak yalan söylüyorsa Cemal doğru söylüyor olamaz. Tek tutarlı senaryo Burak'ın tek başına doğru söylediği durumdur: Burak doğruysa Cemal yalan söylemektedir (yani Cemal'in 'Ahmet yapmadı' sözü yalandır, dolayısıyla hırsız AHMET'tir). Ahmet ve Deniz'in ifadeleri de yalan çıktığından kural tam sağlanır."
    },
    {
        "no": 2,
        "baslik": "Gizemli Laboratuvar ve 1000 İlaç Şişesi",
        "soru": "Bir biyoteknoloji laboratuvarında 1000 adet şurup şişesi bulunmaktadır. Bu şişelerden bir tanesine yanlışlıkla ölümcül bir virüs damlatılmıştır. Virüslü şuruptan tek bir damla bile tadan bir denek faresi tam 24 saat sonra ölmektedir. Elinizde 10 adet özel denek faresi ve test sonuçlarını almak için sadece 24 saatlik tek bir deneme süreniz bulunmaktadır.\n\n"
                "Farelere istediğiniz şişelerden aldığınız damlaları karıştırıp aynı anda içirme hakkına sahipsiniz. Sadece 10 fareyi ve 24 saati kullanarak, 1000 şişe arasından zehirli olan şişeyi tek bir hamlede kesin olarak nasıl tespit edersiniz? İkili sayı sistemi (binary) mantığını kurarak açıklayınız.",
        "cevap": "1000 şişe 1'den 1000'e kadar numaralandırılır ve her sayı 10 basamaklı ikili sayı sistemiyle (binary) yazılır (2^10 = 1024 > 1000). 10 farenin her biri binary sistemdeki bir basamağı (1., 2., ..., 10. bit) temsil eder. Örneğin 5 numaralı şişe (binary 0000000101), 1. ve 3. fareye içirilir. 24 saat sonra ölen fareler '1', hayatta kalanlar '0' kabul edilerek 10 haneli binary kod okunur. Örneğin 1. ve 3. fare ölürse zehirli şişe kesinlikle 5 numaralı şişedir."
    },
    {
        "no": 3,
        "baslik": "Ada Kabileleri ve Renkli Şapkalar",
        "soru": "Bir adada birbirleriyle konuşması, işaretleşmesi veya aynaya bakması kesinlikle yasak olan mükemmel mantık yeteneğine sahip 3 bilge tutsaktır. Bir gardiyan bu üç bilgenin kafasına toplam 3 kırmızı ve 2 mavi şapka arasından rastgele birer şapka takmış, kalan 2 şapkayı saklamıştır. Her bilge diğer iki kişinin şapka rengini görebilmekte ancak kendi şapkasını görememektedir.\n\n"
                "Gardiyan sırasıyla:\n"
                "1. Bilgeye: 'Kendi şapkanın rengini biliyor musun?' diye sormuş, 1. Bilge 'Hayır' demiştir.\n"
                "2. Bilgeye sormuş, o da 'Hayır' demiştir.\n"
                "Sıra 3. Bilgeye geldiğinde ise 3. Bilge 'Evet, kendi şapkamın rengini kesinlikle biliyorum!' demiştir.\n\n"
                "3. Bilgenin şapkası ne renktir ve diğer iki bilgenin 'Hayır' cevaplarından yola çıkarak bu sonuca nasıl ulaşmıştır?",
        "cevap": "3. Bilgenin şapkası KIRMIZI renktir. Mantık: Eğer 2. ve 3. bilgelerin ikisi de mavi taksaydı (toplamda sadece 2 mavi şapka olduğu için) 1. Bilge kendi şapkasının hemen kırmızı olduğunu anlar ve 'Evet' derdi. 1. Bilge 'Hayır' dediğine göre 2. ve 3. bilgenin ikisi birden mavi değildir (en az biri kırmızıdır). 2. Bilge sırası geldiğinde 'Eğer 3. Bilge mavi olsaydı, 1. Bilgenin cevabından dolayı benim kırmızı olduğum kesinleşirdi' diye düşündü; ancak 2. Bilge de 'Hayır' dedi. Demek ki 3. Bilge mavi değildir. Bunu anlayan 3. Bilge kendi şapkasının kesinlikle KIRMIZI olduğunu ilan etmiştir."
    },
    {
        "no": 4,
        "baslik": "Otonom Araç Kazası ve Algoritmik Sorumluluk",
        "soru": "Gelişmiş bir yapay zeka tarafından yönetilen otonom bir yolcu aracı, fren sisteminin aniden kilitlendiği dik bir yokuşta aşağı doğru kontrolden çıkmıştır. Sistemin önünde anlık iki rota seçeneği bulunmaktadır:\n\n"
                "A Rotası: Aracı yol kenarındaki beton bariyere çarparak durdurmak. Bu senaryoda araç içindeki 2 yolcu %100 ihtimalle hayatını kaybedecek, yaya geçidindeki 5 yayaya hiçbir zarar gelmeyecektir.\n"
                "B Rotası: Aracı düz sürmeye devam etmek. Araç içindeki yolcular hava yastıkları sayesinde kurtulacak, ancak yaya geçidinde kurallara uygun şekilde geçmekte olan 5 yaya hayatını kaybedecektir.\n\n"
                "Bu etik ve algoritmik ikilemi faydacılık (utilitarianism) ve deontolojik etik (görev ahlakı) felsefeleri açısından kıyaslayarak, yapay zekanın hangi prensiple karar vermesi gerektiğini gerekçelendiriniz.",
        "cevap": "Faydacılık yaklaşımına göre en çok can kaybını önlemek esastır; 2 kaybı 5 kayba tercih ederek A rotasını (bariyere çarpmayı) seçer. Ancak deontolojik etikte (Kant felsefesi) masum insanları bir amaca araç olarak feda etmek kabul edilemez; yoldan geçen kurallara uyan yayaları aktif olarak ezmek doğrudan bir hak ihlalidir. Otonom sistemlerde genellikle aktif olarak yayaları hedef almaktan kaçınan 'zararı asgariye indirme ve kurallara uyan masum üçüncü şahısları koruma' protokolü tercih edilir."
    },
    {
        "no": 5,
        "baslik": "Üç Şalter ve Çatı Katındaki Gizli Işık",
        "soru": "Bir köşkün giriş katında üzerinde 1, 2 ve 3 numaraları yazan üç adet elektrik şalteri bulunmaktadır. Bu şalterlerden sadece biri çatı katındaki eski akkor telli ampulü yakmaktadır. Giriş katından çatı katı hiçbir şekilde görünmemektedir ve çatı katına sadece TEK BİR KEZ çıkma hakkınız bulunmaktadır.\n\n"
                "Çatı katına çıktığınızda hangi şalterin lambayı yaktığını kesin olarak nasıl belirlersiniz? Isı transferi ve elektriksel gecikme mantığını kullanarak adım adım anlatınız.",
        "cevap": "1. Şalter açılır ve yaklaşık 10 dakika beklenir (ampulün iyice ısınması sağlanır). 10 dakika sonra 1. Şalter kapatılır ve derhal 2. Şalter açılır. Hemen çatı katına çıkılır: Eğer lamba yanıyorsa doğru anahtar 2 numaradır. Eğer lamba sönükse ampule elle dokunulur: Ampul sıcaksa biraz önce yanıp söndürülmüştür, yani doğru anahtar 1 numaradır. Ampul sönük ve tamamen soğuksa hiç dokunulmayan 3 numaralı şalter doğrudur."
    },
    {
        "no": 6,
        "baslik": "Gece Köprü Geçişi ve Tek Meşale",
        "soru": "Dört dağcı (A, B, C, D) karanlık bir gecede tahta bir asma köprüden karşıya geçmek zorundadır. Köprü en fazla iki kişiyi taşıyabilmektedir ve zifiri karanlıkta geçiş yapabilmek için mutlaka ellerindeki tek meşaleyi kullanmaları gerekmektedir. İki kişi birlikte geçerken meşale paylaşıldığı için geçiş hızı yavaş olanın hızına göre belirlenmektedir.\n\n"
                "Dağcıların tek başlarına köprüyü geçiş süreleri sırasıyla: A: 1 dakika, B: 2 dakika, C: 7 dakika, D: 10 dakikadır.\n"
                "Köprüden geçenlerden birinin meşaleyi geri getirmesi şartıyla, dört dağcının tamamı en az kaç dakikada karşıya geçebilir? Dakika dakika geçiş planını kurunuz.",
        "cevap": "En kısa süre 17 dakikadır. Adımlar: 1) En hızlı ikili A ve B birlikte geçer (2 dk). 2) A meşaleyi alıp geri döner (1 dk, toplam 3 dk). 3) En yavaş ikili olan C ve D birlikte karşıya geçer (10 dk, toplam 13 dk). 4) Karşıda bekleyen B meşaleyi alıp geri getirir (2 dk, toplam 15 dk). 5) A ve B meşaleyle birlikte tekrar karşıya geçer (2 dk, toplam 17 dk). En kritik strateji, en yavaş iki kişinin (C ve D) birlikte geçirilerek zaman kaybının tek seferde eritilmesidir."
    },
    {
        "no": 7,
        "baslik": "Miras Kavgası ve Çöl Yolculuğu Develeri",
        "soru": "Yaşlı bir çöl tüccarı vefat etmeden önce sahip olduğu 17 deveyi üç oğluna vasiyet etmiştir. Vasiyete göre develerin 1/2'si en büyük oğula, 1/3'ü ortanca oğula ve 1/9'u en küçük oğula paylaştırılacaktır. Ancak 17 sayısı 2'ye, 3'e veya 9'a tam bölünememekte ve develerin canlı kalması şart koşulmaktadır.\n\n"
                "Kardeşler develeri kesmeden ve zarar vermeden bu vasiyeti nasıl eksiksiz yerine getirebilir? Matematiksel hileyi açıklayınız.",
        "cevap": "Köyün bilgesi kendi devesini geçici olarak mirasa ekler; toplam deve sayısı 18 olur. 1) Büyük oğul develerin 1/2'sini alır: 18 / 2 = 9 deve. 2) Ortanca oğul 1/3'ünü alır: 18 / 3 = 6 deve. 3) Küçük oğul 1/9'unu alır: 18 / 9 = 2 deve. Çocukların aldığı develerin toplamı: 9 + 6 + 2 = 17 deve eder. Geriye kalan 1 deve bilgenin kendi devesidir, bilge devesini geri alarak yola devam eder. Hilenin sebebi: 1/2 + 1/3 + 1/9 = 17/18 olmasıdır; mirasın toplamı tam bir bütünü (18/18) değil, 17 parçasını temsil etmektedir."
    },
    {
        "no": 8,
        "baslik": "Yalancılar Kasabası ve Çatallanan Yol",
        "soru": "Bir gezgin bilgelik tapınağına giden yol ayrımına gelir. Yol ikiye ayrılmaktadır: Yollardan biri cennete, diğeri uçuruma çıkmaktadır. Yol ayrımında yan yana duran iki ikiz kardeş vardır. Bu kardeşlerden birisi istisnasız her zaman yalan söylemekte, diğeri ise istisnasız her zaman doğru söylemektedir. Ancak hangisinin doğrucu, hangisinin yalancı olduğunu dışarıdan bilmek imkansızdır.\n\n"
                "Gezginin kardeşlerden birine SADECE TEK BİR SORU sorma hakkı vardır. Gezgin doğru yolu kesin olarak bulabilmek için o kardeşe tam olarak hangi soruyu sormalıdır?",
        "cevap": "Gezgin kardeşlerden herhangi birine şu soruyu sormalıdır: 'Diğer kardeşine doğru yolun hangisi olduğunu sorsaydım bana hangi yolu gösterirdi?' Her iki kardeş de kesinlikle YANLIŞ olan yolu gösterecektir. Eğer doğrucuya sorarsa, yalancının göstereceği yalan yolu dürüstçe söyler (yanlış yolu işaret eder). Eğer yalancıya sorarsa, doğrucunun göstereceği doğru yol hakkında yalan söyler (yine yanlış yolu işaret eder). Gezgin gösterilen yolun tersine (diğer yola) giderek tapınağa ulaşır."
    },
    {
        "no": 9,
        "baslik": "Sonsuz Otel ve Dolu Odalar Paradoksu",
        "soru": "Sonsuz sayıda odası bulunan ve her odası tamamen dolu olan bir 'Hilbert Sonsuz Oteli' düşünün. Kapıya aniden yeni bir tekil müşteri gelir ve kalacak bir oda ister. Otel müdürü hiçbir müşteriyi dışarı atmadan ve odalardaki tek kişilik konaklama kuralını bozmadan yeni gelen müşteriye nasıl bir oda açabilir?\n\n"
                "Sonsuzluk kümeleri ve matematiksel öteleme kurallarını açıklayınız.",
        "cevap": "Otel müdürü genel anons yaparak: 'Her müşteri bulunduğu oda numarasının bir fazlasına (n numaralı odadaki kişi n + 1 numaralı odaya) geçsin' der. 1. odadaki 2'ye, 2'deki 3'e, n'deki n+1'e kayar. Sonsuz küme açık uçlu olduğu için kimse açıkta kalmaz ve 1 numaralı oda tamamen boşalır. Yeni gelen misafir 1 numaralı odaya yerleştirilir. Bu, sayılabilir sonsuz kümelerin kendisinin bir alt kümesine birebir eşlenebilmesi ilkesidir."
    },
    {
        "no": 10,
        "baslik": "Monty Hall Problemi ve Değişen Kapılar",
        "soru": "Bir yarışma programında önünüzde 3 kapı bulunmaktadır. Kapılardan birinin arkasında sıfır kilometre lüks bir araba, diğer ikisinin arkasında ise keçiler vardır. Bir kapıyı seçtiniz (örneğin 1. kapı). Kapıların arkasını bilen sunucu, kalan iki kapıdan arkasında keçi olan birini açar (örneğin 3. kapıyı) ve size şunu sorar: '1. kapıda kalmak mı istersin, yoksa 2. kapıya geçmek mi?'\n\n"
                "Kazanma olasılığınızı artırmak için kapınızı değiştirmeli misiniz yoksa kalmalı mısınız? Koşullu olasılık ve başlangıç ihtimalleri açısından mantığını ispatlayınız.",
        "cevap": "KESİNLİKLE kapınızı değiştirmelisiniz! Kapıyı değiştirmek kazanma şansınızı %33.3'ten %66.6'ya (2 katına) çıkarır. Başlangıçta arabanın seçtiğiniz kapıda olma olasılığı 1/3, diğer iki kapıda olma olasılığı ise 2/3'tür. Sunucu rastgele değil, bilerek keçiyi elediği için o 2/3'lük devasa olasılık ağırlığı açılmayan diğer kapıya transfer olur. İlk seçiminizde arabayı tutturma ihtimaliniz 1/3 olduğu için kapıyı değiştirdiğinizde 2/3 oranında kazanırsınız."
    }
]


def _ai_10_uzun_mantik_uret(alan):
    prompt = (
        f"ÖSYM ALES, DGS ve yeni nesil TYT standartlarında, zeka ve akıl yürütme gerektiren '{alan}' konusunda tam 10 adet UZUN METİNLİ, SENARYOLU VE HİKAYELİ MANTIK SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D GİBİ ŞIKLAR KULLANMA!\n"
        "Her soru olay örgüsü, dedektiflik vakası, sıralama problemi veya zeka paradoksu içeren detaylı bir hikaye paragrafı olsun.\n"
        "Formatı kesinlikle şöyle yap:\n"
        "[SORU] [Başlık] Soru metni ve kurgusu buraya\n"
        "[CEVAP] Adım adım mantıksal ispat ve çözüm açıklaması\n"
    )
    ham = gemini.gemini_sor(prompt, "Sen dünyanın en iyi mantık olimpiyatı ve ÖSYM muhakeme başyazarısın.")
    sorular = []
    bloklar = re.split(r'\[SORU\]|\n(?=\d+[\).\s])', ham)
    no = 1
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 35:
            continue
        c_m = re.search(r'\[CEVAP\]|CEVAP[\s:]*', b, re.I)
        if c_m:
            s_metin = b[:c_m.start()].strip()
            c_metin = b[c_m.end():].strip()
        else:
            s_metin = b.strip()
            c_metin = "Mantıksal çıkarım ve analiz beklenmektedir."
        s_metin = re.sub(r'^\d+[\).\s]*', '', s_metin).strip()
        if len(s_metin) > 30:
            sorular.append({"no": no, "baslik": f"Akıl Yürütme Senaryosu #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 4 else VARSAYILAN_UZUN_MANTIK_A4


def _a4_yazdirilabilir_html(sorular, alan, ogrenci):
    soru_satirlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Senaryo {s['no']}")
        soru_satirlari += f"""
        <div class="a4-print-soru">
            <div class="soru-header-satir">
                <span class="no-kare">{s['no']}</span>
                <span class="baslik-metin">{b_ad}</span>
            </div>
            <div class="soru-metin">{f_soru}</div>
            <div class="analiz-cizgileri">
                <span style="font-size:10px; font-weight:800; color:#64748b;">MANTIKSAL ÇIKARIM VE ÇÖZÜMÜNÜZ:</span>
                <div class="satir-cizgi"></div>
                <div class="satir-cizgi"></div>
                <div class="satir-cizgi"></div>
            </div>
        </div>
        """

    cevap_satirlari = ""
    for s in sorular:
        f_cevap = s['cevap'].replace('\n', '<br>')
        cevap_satirlari += f"""
        <div style="margin-bottom:12px; font-size:11px; line-height:1.45;">
            <b>SORU {s['no']} ({s.get('baslik', '')}):</b><br>
            <span style="color:#0f172a;">{f_cevap}</span>
        </div>
        """

    return f"""<!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>Süper Hoca - Uzun Mantık Sınav Kitapçığı</title>
        <style>
            @page {{ size: A4; margin: 12mm 15mm; }}
            body {{ font-family: -apple-system, 'Segoe UI', Arial, sans-serif; color: #0f172a; background: #fff; margin:0; padding:0; }}
            .no-print {{ text-align: right; padding: 10px; background: #f8fafc; margin-bottom:15px; }}
            .p-btn {{ background: #2563eb; color: #fff; border:none; padding: 8px 18px; font-weight:800; border-radius:4px; cursor:pointer; }}
            .a4-print-soru {{ page-break-inside: avoid; margin-bottom: 18px; padding-bottom: 14px; border-bottom: 1px dashed #cbd5e1; }}
            .soru-header-satir {{ display:flex; align-items:center; gap:8px; margin-bottom:8px; }}
            .no-kare {{ background:#0f172a; color:#fff; font-size:12px; font-weight:900; padding:2px 8px; border-radius:3px; }}
            .baslik-metin {{ font-size:13px; font-weight:800; color:#2563eb; text-transform:uppercase; }}
            .soru-metin {{ font-size:12px; font-weight:600; line-height:1.55; color:#0f172a; }}
            .analiz-cizgileri {{ margin-top:10px; }}
            .satir-cizgi {{ border-bottom:1px solid #e2e8f0; height:18px; }}
            .cevap-anahtari-sayfasi {{ page-break-before: always; margin-top:25px; padding-top:15px; border-top:2px solid #0f172a; }}
            @media print {{ .no-print {{ display: none !important; }} }}
        </style>
    </head>
    <body>
        <div class="no-print"><button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Kaydet</button></div>
        <div style="border-bottom: 2px solid #0f172a; padding-bottom: 10px; margin-bottom: 18px; display:flex; justify-content:space-between; align-items:flex-end;">
            <div>
                <div style="font-size: 16px; font-weight: 900; letter-spacing:0.5px;">📄 T.C. ÖSYM & MEB YENİ NESİL AKIL YÜRÜTME KİTAPÇIĞI</div>
                <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">ALAN: {alan.upper()} • 10 SENARYOLU DERİNLEMESİNE MANTIK TESTİ</div>
            </div>
            <div style="font-size: 11px; color: #475569; font-weight: 700;">Öğrenci: {ogrenci} | Kitapçık: A</div>
        </div>
        <div>{soru_satirlari}</div>
        <div class="cevap-anahtari-sayfasi">
            <div style="font-size: 14px; font-weight: 900; margin-bottom: 12px; color: #0f172a;">📌 AYRINTILI MANTIKSAL ÇÖZÜMLER VE İSPATLAR:</div>
            {cevap_satirlari}
        </div>
    </body>
    </html>"""


def sayfa(veri, kaydet, kart, G):
    A4_GERCEK_KAGIT_CSS = """
    <style>
    [data-testid="stSidebar"] * { color: #F8FAFC !important; }

    /* FİZİKSEL BEYAZ A4 KAĞIDI GÖVDESİ */
    .fiziksel-a4-sayfa {
        background-color: #FFFFFF !important;
        width: 100% !important;
        max-width: 860px !important;
        margin: 15px auto 30px auto !important;
        padding: 42px 52px !important;
        border-radius: 6px !important;
        box-shadow: 0 15px 50px rgba(0, 0, 0, 0.75), 0 2px 10px rgba(0,0,0,0.3) !important;
        border: 1px solid #CBD5E1 !important;
        position: relative !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Georgia, serif !important;
    }
    .fiziksel-a4-sayfa * {
        color: #0F172A !important;
    }

    .a4-resmi-ust {
        border-bottom: 2px solid #0F172A;
        padding-bottom: 12px;
        margin-bottom: 22px;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
    }

    .a4-uzun-soru-blogu {
        margin-bottom: 22px;
        padding-bottom: 18px;
        border-bottom: 1px dashed #CBD5E1;
    }
    .a4-uzun-soru-no {
        display: inline-block;
        background: #0F172A;
        color: #FFFFFF !important;
        font-size: 12px;
        font-weight: 900;
        padding: 3px 9px;
        border-radius: 4px;
        margin-right: 8px;
    }
    .a4-senaryo-baslik {
        font-size: 14px;
        font-weight: 800;
        color: #2563EB !important;
        text-transform: uppercase;
    }
    .a4-uzun-metin {
        font-size: 15px;
        font-weight: 600;
        color: #0F172A !important;
        line-height: 1.65;
        margin-top: 10px;
    }
    </style>
    """
    st.markdown(A4_GERCEK_KAGIT_CSS, unsafe_allow_html=True)

    # 1. KONTROL ÇUBUĞU
    col1, col2, col3 = st.columns([1.5, 1.5, 1.2], gap="small")
    with col1:
        alan_secim = st.selectbox("🎯 Mantık Kurgusu Seç:", [
            "Genel Akıl Yürütme & Paradokslar",
            "Dedektiflik & Şüpheli Sorguları",
            "Sayısal Algoritma & İkili Mantık",
            "Felsefi ve Etik İkilemler"
        ])
    with col2:
        session_a4_key = f"a4_uzun_mantik_{alan_secim}"
        if session_a4_key not in st.session_state:
            st.session_state[session_a4_key] = VARSAYILAN_UZUN_MANTIK_A4

        if st.button("⚡ A4'ü Yenile (10 Yeni Senaryolu Soru)", use_container_width=True, type="primary"):
            with st.spinner("Yapay zeka 10 yeni uzun senaryolu akıl yürütme sorusunu A4 sayfasına basıyor..."):
                yeni_10 = _ai_10_uzun_mantik_uret(alan_secim)
                st.session_state[session_a4_key] = yeni_10
                st.rerun()
    with col3:
        aktif_sorular = st.session_state.get(session_a4_key, VARSAYILAN_UZUN_MANTIK_A4)
        pdf_cikti = _a4_yazdirilabilir_html(aktif_sorular, alan_secim, veri.get("isim", "Öğrenci"))
        st.download_button(
            label="🖨️ A4 Kitapçığı İndir / Yazdır",
            data=pdf_cikti,
            file_name=f"A4_Uzun_Mantik_Kitapcik.html",
            mime="text/html",
            use_container_width=True
        )

    # 2. BEYAZ A4 KAĞIDI ÜZERİNDE UZUN SENARYOLU SORULAR
    soru_html_listesi = ""
    for s in aktif_sorular[:10]:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Senaryo {s['no']}")
        soru_html_listesi += f"""
        <div class="a4-uzun-soru-blogu">
            <div>
                <span class="a4-uzun-soru-no">SORU {s['no']}</span>
                <span class="a4-senaryo-baslik">{b_ad}</span>
            </div>
            <div class="a4-uzun-metin">{f_soru}</div>
            <div style="color:#94A3B8; font-size:12px; margin-top:8px;">Öğrenci Not / Çıkarım Alanı: ________________________________________________________________________________</div>
        </div>
        """

    tam_a4_gorunumu = f"""
    <div class="fiziksel-a4-sayfa">
        <div class="a4-resmi-ust">
            <div>
                <div style="font-size:17px; font-weight:900; letter-spacing:0.5px;">📄 T.C. ÖSYM & MEB YENİ NESİL MANTIKSAL AKIL YÜRÜTME TESTİ</div>
                <div style="font-size:12px; color:#2563EB; font-weight:800; margin-top:3px;">ALAN: {alan_secim.upper()} • SÜRE: 45 DAKİKA</div>
            </div>
            <div style="text-align:right;">
                <div style="background:#0F172A; color:#FFF; font-size:11px; font-weight:800; padding:3px 9px; border-radius:4px; display:inline-block;">KİTAPÇIK: A</div>
                <div style="font-size:11px; color:#64748B; margin-top:3px;">Öğrenci: {veri.get('isim', 'Öğrenci')}</div>
            </div>
        </div>

        <div>
            {soru_html_listesi}
        </div>

        <div style="display:flex; justify-content:space-between; font-size:11px; color:#64748B; border-top:1.5px solid #CBD5E1; padding-top:10px; margin-top:15px;">
            <span>Süper Hoca AI İleri Zeka ve Muhakeme Enstitüsü</span>
            <span>Test Bitti. Çözümlerinizi kontrol ediniz.</span>
        </div>
    </div>
    """
    st.markdown(tam_a4_gorunumu, unsafe_allow_html=True)

    # 3. SAYFANIN ALTINDA CEVAP ANAHTARI VE ÇÖZÜMLER
    with st.expander("💡 10 Sorunun Ayrıntılı Mantıksal Çözümlerini ve İspatlarını Gör"):
        for s in aktif_sorular[:10]:
            st.markdown(f"**Soru {s['no']} ({s.get('baslik', '')}):**")
            st.info(s['cevap'])
            st.write("")