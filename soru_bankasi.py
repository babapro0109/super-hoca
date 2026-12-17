# -*- coding: utf-8 -*-
import os, json, re, random
import streamlit as st
import gemini

# --- A4 KAĞIDINA SIĞAN GERÇEK 10 MANTIK VE AKIL YÜRÜTME SORUSU ---
VARSAYILAN_MANTIK_A4 = [
    {
        "no": 1,
        "soru": "9 adet birbirinin tamamen aynısı görünen altın paradan 1 tanesi sahtedir ve diğerlerinden daha hafiftir. İki kefeli bir denge terazisi kullanarak en az kaç tartımda sahte parayı KESİNLİKLE bulabilirsiniz? Mantığını açıklayınız.",
        "cevap": "2 tartımda. Paralar 3'erli üç gruba ayrılır (3-3-3). İlk tartımda iki grup tartılır; terazi dengedeyse sahte para kenardaki 3'lüdedir. İkinci tartımda o 3'lüden iki para tartılır ve sahte olan 1 hamlede kesin bulunur."
    },
    {
        "no": 2,
        "soru": "Bir salyangoz 20 metre derinliğindeki bir su kuyusunun dibindedir. Gündüzleri 5 metre yukarı tırmanıp, geceleri uyurken 4 metre aşağı kaymaktadır. Salyangoz kuyudan kaçıncı günde tamamen çıkar?",
        "cevap": "16. günde. Salyangoz günde net 1 metre ilerler. 15. günün sonunda 15. metreye ulaşır. 16. günün gündüzünde 5 metre tırmanarak 20. metreye (kuyunun ağzına) ulaşır ve kuyu bittiği için artık gece aşağı kaymaz."
    },
    {
        "no": 3,
        "soru": "Bir adada sadece iki grup insan yaşamaktadır: Her zaman doğru söyleyen 'Doğrular' ve her zaman yalan söyleyen 'Yalancılar'. Adada karşılaştığınız bir yerli size 'Ben bir yalancıyım' diyebilir mi? Nedenini mantıksal olarak açıklayınız.",
        "cevap": "Hayır, kesinlikle diyemez. Kişi 'Doğru' ise yalan söyleyemeyeceği için 'yalancıyım' diyemez. Kişi 'Yalancı' ise doğruyu söyleyemeyeceği için yine 'yalancıyım' diyemez. Bu ifade mantıksal bir imkansızlıktır (paradoks)."
    },
    {
        "no": 4,
        "soru": "Bir maraton koşusunda büyük bir atak yaparak 2. sıradaki koşucuyu geçtiniz. Şu an yarışta kaçıncı sıradasınız?",
        "cevap": "2. sıradasınız. 2. sıradakini geçtiğinizde onun yerini alırsınız; lideri (1. sıradakini) geçmediğiniz sürece 1. olamazsınız."
    },
    {
        "no": 5,
        "soru": "Bir odadaki lambayı yakan 3 anahtar odanın dışındadır ve odanın kapısı kapalıdır. Odaya yalnızca BİR KEZ girme hakkınız olduğuna göre, hangi anahtarın lambayı yaktığını kesin olarak nasıl anlarsınız?",
        "cevap": "1. anahtarı açıp 5 dakika bekleyin ve kapatın. Ardından 2. anahtarı açıp hemen odaya girin. Lamba yanıyorsa 2. anahtardır. Lamba sönük ama ampul sıcaksa 1. anahtardır. Lamba sönük ve soğuksa açılmayan 3. anahtardır."
    },
    {
        "no": 6,
        "soru": "Tamamen karanlık bir odada bir çekmecede 10 adet siyah ve 10 adet kahverengi çorap bulunmaktadır. Çekmeceden bakmadan en az kaç adet çorap alırsanız elinizde kesinlikle 'aynı renkten bir çift' çorap bulunur?",
        "cevap": "En az 3 çorap. İlk iki çorap farklı renk gelse bile (1 siyah, 1 kahverengi), çekilecek 3. çorap zorunlu olarak bu iki renkten birini çiftleyecektir (Güvercin Yuvası İlkesi)."
    },
    {
        "no": 7,
        "soru": "Bir sınıftaki her öğrenci sınıftaki diğer tüm öğrencilerle tam birer kez tokalaşmıştır. Toplam 45 tokalaşma gerçekleştiğine göre bu sınıfta toplam kaç öğrenci vardır?",
        "cevap": "10 öğrenci. n kişinin tokalaşma formülü n·(n - 1) / 2 = 45'tir. Buradan n·(n - 1) = 90 olur. Çarpımları 90 olan ardışık sayılar 10 ve 9 olduğundan sınıfta 10 kişi vardır."
    },
    {
        "no": 8,
        "soru": "'KİTAP' kelimesi belirli bir şifreleme kuralına göre 'LJUBS' olarak kodlanmıştır. Aynı mantık kuralı işletildiğinde 'KALEM' kelimesi nasıl şifrelenir?",
        "cevap": "'LBMFN'. Kural: Alfabedeki her harf kendisinden bir sonraki harfe ötelenmiştir (K->L, A->B, L->M, E->F, M->N)."
    },
    {
        "no": 9,
        "soru": "Bir baba ile oğlunun yaşları toplamı 66'dır. Babanın yaşı, oğlunun yaşının rakamlarının yer değiştirilmiş halidir. Babanın ve oğlunun yaşları neler olabilir? (Mantıklı kombinasyonları bulunuz).",
        "cevap": "Sayılar 10a + b ve 10b + a olsun. Toplamı 11(a + b) = 66 ==> a + b = 6 olur. Mantıklı yaş farkı için: Baba 51, Oğul 15 (veya Baba 42, Oğul 24; Baba 60, Oğul 6)."
    },
    {
        "no": 10,
        "soru": "Özdeş iki kum saatinden biri 7 dakikayı, diğeri 11 dakikayı ölçmektedir. Bu iki kum saatini kullanarak tam 15 dakikalık bir süreyi nasıl ölçebilirsiniz?",
        "cevap": "İki kum saatini aynı anda başlatın. 7 dakikalık bittiğinde (geriye 11'likte 4 dk kalır) fırına yemeği koyun. 11'lik bittiğinde 4 dakika geçmiş olur. Hemen 11'liği ters çevirip tam bitmesini bekleyin: 4 + 11 = 15 dakika ölçülmüş olur."
    }
]


def _ai_10_mantik_sorusu_uret(alan):
    prompt = (
        f"ÖSYM ALES, DGS ve TYT standartlarında, zeka ve akıl yürütme gerektiren '{alan}' konusunda tam 10 adet MANTIK VE DÜŞÜNME SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D ŞIKLARI KULLANMA! Sorular açık uçlu akıl yürütme sorusu olsun.\n"
        "Bir A4 kağıdına 10 sorunun rahat sığması için sorular 1-2 cümlelik net ve zekice olsun.\n"
        "Format tam olarak şöyle olsun (kesinlikle bozma):\n"
        "1. [Soru metni]\nCEVAP: [Kısa ve net mantıksal çözüm]\n"
        "2. [Soru metni]\nCEVAP: [Kısa ve net mantıksal çözüm]\n"
        "... 10'a kadar devam et."
    )
    ham = gemini.gemini_sor(prompt, "Sen dünyanın en iyi akıl oyunları ve mantıksal muhakeme soru yazarısın.")
    sorular = []
    bloklar = re.split(r'\n(?=\d+[\).\s])', ham)
    no = 1
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 20:
            continue
        c_m = re.search(r'CEVAP[\s:]*(.*)', b, re.DOTALL | re.I)
        if c_m:
            s_metin = b[:c_m.start()].strip()
            c_metin = c_m.group(1).strip()
        else:
            s_metin = b.strip()
            c_metin = "Mantıksal gerekçelendirme analizi."
        s_metin = re.sub(r'^\d+[\).\s]*', '', s_metin).strip()
        if len(s_metin) > 15:
            sorular.append({"no": no, "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 5 else VARSAYILAN_MANTIK_A4


def _a4_yazdirilabilir_html(sorular, alan, ogrenci):
    soru_satirlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', ' ')
        soru_satirlari += f"""
        <div style="margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px dashed #cbd5e1; page-break-inside: avoid;">
            <div style="font-size: 13.5px; font-weight: 700; color: #0f172a; line-height: 1.45;">
                <b style="background:#0f172a; color:#fff; padding:1px 6px; border-radius:3px; margin-right:4px;">{s['no']}</b> {f_soru}
            </div>
            <div style="font-size: 10.5px; color: #94a3b8; margin-top: 4px;">Mantıksal Çözüm / Yorum: ________________________________________________________________________________</div>
        </div>
        """
    cevap_satirlari = "".join(
        [f"<div style='margin-bottom:4px; font-size:11px;'><b>{s['no']}:</b> {s['cevap']}</div>" for s in sorular])

    return f"""<!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>Süper Hoca - Mantık Sınav Kağıdı</title>
        <style>
            @page {{ size: A4; margin: 12mm 15mm; }}
            body {{ font-family: -apple-system, 'Segoe UI', Arial, sans-serif; color: #0f172a; background: #fff; margin:0; padding:0; }}
            .no-print {{ text-align: right; padding: 10px; background: #f8fafc; }}
            .p-btn {{ background: #2563eb; color: #fff; border:none; padding: 8px 16px; font-weight:800; border-radius:4px; cursor:pointer; }}
            @media print {{ .no-print {{ display: none !important; }} }}
        </style>
    </head>
    <body>
        <div class="no-print"><button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Kaydet</button></div>
        <div style="border-bottom: 2px solid #0f172a; padding-bottom: 8px; margin-bottom: 15px; display:flex; justify-content:space-between; align-items:flex-end;">
            <div>
                <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB MANTIKSAL AKIL YÜRÜTME TESTİ</div>
                <div style="font-size: 12px; color: #2563eb; font-weight: 800;">ALAN: {alan.upper()} (10 SORULUK A4 FÖYÜ)</div>
            </div>
            <div style="font-size: 11px; color: #475569; font-weight: 700;">Öğrenci: {ogrenci} | Kitapçık: A</div>
        </div>
        <div>{soru_satirlari}</div>
        <div style="margin-top: 15px; padding-top: 10px; border-top: 2px solid #0f172a; page-break-inside: avoid;">
            <div style="font-size: 12px; font-weight: 900; margin-bottom: 6px;">📌 CEVAP ANAHTARI & ÇÖZÜMLER:</div>
            {cevap_satirlari}
        </div>
    </body>
    </html>"""


def sayfa(veri, kaydet, kart, G):
    # --- GERÇEK FİZİKSEL BEYAZ A4 KAĞIDI CSS ---
    A4_GERCEK_KAGIT_CSS = """
    <style>
    /* Masa ve zemin kontrolü */
    [data-testid="stSidebar"] * { color: #F8FAFC !important; }

    /* FİZİKSEL BEYAZ A4 SAYFASI */
    .fiziksel-a4-sayfa {
        background-color: #FFFFFF !important;
        width: 100% !important;
        max-width: 820px !important;
        margin: 15px auto 30px auto !important;
        padding: 40px 48px !important;
        border-radius: 4px !important;
        box-shadow: 0 15px 50px rgba(0, 0, 0, 0.7), 0 2px 10px rgba(0,0,0,0.3) !important;
        border: 1px solid #CBD5E1 !important;
        position: relative !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Georgia, serif !important;
    }
    .fiziksel-a4-sayfa * {
        color: #0F172A !important;
    }

    /* A4 ÜST RESMİ ÇERÇEVE */
    .a4-resmi-ust {
        border-bottom: 2px solid #0F172A;
        padding-bottom: 12px;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
    }

    /* 10 SORUNUN ALT ALTA DÜZENİ */
    .a4-soru-satiri {
        margin-bottom: 15px;
        padding-bottom: 12px;
        border-bottom: 1px dashed #E2E8F0;
    }
    .a4-soru-no-kutusu {
        display: inline-block;
        background: #0F172A;
        color: #FFFFFF !important;
        font-size: 12px;
        font-weight: 900;
        padding: 2px 7px;
        border-radius: 3px;
        margin-right: 8px;
    }
    .a4-soru-yazisi {
        font-size: 14.5px;
        font-weight: 600;
        color: #0F172A !important;
        line-height: 1.5;
        margin-top: 4px;
    }
    .a4-cevap-alani-cizgi {
        color: #94A3B8 !important;
        font-size: 12px;
        margin-top: 6px;
        font-weight: 500;
    }
    </style>
    """
    st.markdown(A4_GERCEK_KAGIT_CSS, unsafe_allow_html=True)

    # 1. KONTROL ÇUBUĞU (KAĞIDIN DIŞINDAKİ ARAÇLAR)
    col1, col2, col3 = st.columns([1.5, 1.5, 1.2], gap="small")
    with col1:
        alan_secim = st.selectbox("🎯 Mantık Alanı Seç:",
                                  ["Genel Akıl Yürütme", "Sayısal Mantık & Denge", "Sözel & Felsefi Çıkarım",
                                   "Şifreleme & Algoritma"])
    with col2:
        session_a4_key = f"a4_mantik_db_{alan_secim}"
        if session_a4_key not in st.session_state:
            st.session_state[session_a4_key] = VARSAYILAN_MANTIK_A4

        if st.button("⚡ A4'ü Yenile (10 Yeni Soru Yazdır)", use_container_width=True, type="primary"):
            with st.spinner("Yapay zeka 10 yeni akıl yürütme sorusunu A4 sayfasına basıyor..."):
                yeni_10 = _ai_10_mantik_sorusu_uret(alan_secim)
                st.session_state[session_a4_key] = yeni_10
                st.rerun()
    with col3:
        aktif_sorular = st.session_state.get(session_a4_key, VARSAYILAN_MANTIK_A4)
        pdf_cikti = _a4_yazdirilabilir_html(aktif_sorular, alan_secim, veri.get("isim", "Öğrenci"))
        st.download_button(
            label="🖨️ A4 Kağıdını Yazdır / İndir",
            data=pdf_cikti,
            file_name=f"A4_Mantik_Foyu_10Soru.html",
            mime="text/html",
            use_container_width=True
        )

    # 2. İŞTE O GERÇEK BEYAZ A4 KAĞIDI! (TAM ORTADA VE İÇİNDE 10 SORU)
    soru_html_listesi = ""
    for s in aktif_sorular[:10]:
        soru_html_listesi += f"""
        <div class="a4-soru-satiri">
            <div>
                <span class="a4-soru-no-kutusu">{s['no']}</span>
                <span style="font-size:12px; font-weight:700; color:#64748B;">[Akıl Yürütme Sınavı]</span>
            </div>
            <div class="a4-soru-yazisi">{s['soru']}</div>
            <div class="a4-cevap-alani-cizgi">Çözümünüz / Notunuz: ___________________________________________________________________________</div>
        </div>
        """

    tam_a4_gorunumu = f"""
    <div class="fiziksel-a4-sayfa">
        <div class="a4-resmi-ust">
            <div>
                <div style="font-size:17px; font-weight:900; letter-spacing:0.5px;">📄 T.C. ÖSYM & MEB MANTIKSAL AKIL YÜRÜTME VE MUHAKEME TESTİ</div>
                <div style="font-size:12px; color:#2563EB; font-weight:800; margin-top:2px;">ALAN: {alan_secim.upper()} • SÜRE: 30 DAKİKA</div>
            </div>
            <div style="text-align:right;">
                <div style="background:#0F172A; color:#FFF; font-size:11px; font-weight:800; padding:2px 8px; border-radius:3px; display:inline-block;">KİTAPÇIK: A</div>
                <div style="font-size:11px; color:#64748B; margin-top:3px;">Öğrenci: {veri.get('isim', 'Öğrenci')}</div>
            </div>
        </div>

        <div>
            {soru_html_listesi}
        </div>

        <div style="display:flex; justify-content:space-between; font-size:11px; color:#64748B; border-top:1px solid #CBD5E1; padding-top:8px; margin-top:10px;">
            <span>Süper Hoca AI Akıl Oyunları Enstitüsü</span>
            <span>Sayfa 1 / 1</span>
        </div>
    </div>
    """
    st.markdown(tam_a4_gorunumu, unsafe_allow_html=True)

    # 3. KAĞIDIN ALTINDA CEVAP ANAHTARI & ÇÖZÜMLER
    with st.expander("💡 10 Sorunun Ayrıntılı Mantıksal Çözümlerini Gör"):
        for s in aktif_sorular[:10]:
            st.markdown(f"**Soru {s['no']} Çözümü:** {s['cevap']}")
            st.write("")