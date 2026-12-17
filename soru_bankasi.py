# -*- coding: utf-8 -*-
import os, json, re
import streamlit as st
import streamlit.components.v1 as components
import gemini

# --- ÖSYM / ALES SEVİYESİNDE 10 SENARYOLU GERÇEK MANTIK KİTAPÇIĞI ---
MANTIK_ARSIV = {
    "Akıl Yürütme & Mantık": [
        {
            "no": 1,
            "baslik": "Kasa Soygunu ve Çelişkili İfadeler",
            "soru": "Bir şirketin kasasından mesai bitiminde önemli evraklar çalınmıştır. Olay anında binada sadece Ahmet, Burak, Cemal ve Deniz bulunmaktadır. Şüphelilerin ifadeleri şöyledir:<br>"
                    "• <b>Ahmet:</b> 'Hırsızlığı Burak yaptı, onu kasanın yanında gördüm.'<br>"
                    "• <b>Burak:</b> 'Cemal yalan söylüyor, kasanın şifresini sadece Deniz biliyordu.'<br>"
                    "• <b>Cemal:</b> 'Hırsızlığı kesinlikle Ahmet yapmadı.'<br>"
                    "• <b>Deniz:</b> 'Burak doğru söylüyor, ben şifreyi biliyordum ama kasaya dokunmadım.'<br>"
                    "Dedektif bu 4 kişiden <u>SADECE BİRİNİN DOĞRU</u>, diğer üçünün ise tamamen yalan söylediğini tespit etmiştir. Buna göre evrakları çalan kimdir? Gerekçelendiriniz.",
            "cevap": "Hırsız AHMET'tir. Burak doğru söylüyorsa Cemal yalan söylüyor demektir. Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Diğer tüm ifadeler de yalan şartını sağlar."
        },
        {
            "no": 2,
            "baslik": "1000 İlaç Şişesi ve 10 Denek",
            "soru": "Laboratuvarda 1000 adet şurup şişesinden 1 tanesi zehirlidir. Zehirli damlayı tadan bir fare tam 24 saat sonra ölmektedir. Elinizde 10 adet denek faresi ve sadece 24 saatlik tek bir test süresi vardır. İkili sayı sistemi (binary) kullanarak zehirli şişeyi tek seferde nasıl kesin olarak bulursunuz?",
            "cevap": "1000 şişe 10 bitlik binary kodla (2^10=1024) numaralandırılır. Her fare bir biti temsil eder. Örneğin 5 numaralı şişeden (0000000101) 1. ve 3. fareye damlatılır. 24 saat sonra ölen farelerin oluşturduğu ikili kod doğrudan zehirli şişenin numarasını verir."
        },
        {
            "no": 3,
            "baslik": "Üç Bilge ve Renkli Şapkalar",
            "soru": "Birbirini gören ancak kendi şapkasını göremeyen 3 bilgeye 3 kırmızı ve 2 mavi şapka arasından 3 şapka takılır. Gardiyan sırayla sorar:<br>"
                    "1. Bilge: 'Rengimi bilmiyorum.'<br>"
                    "2. Bilge: 'Ben de bilmiyorum.'<br>"
                    "Sıra 3. Bilgeye geldiğinde ise 'Ben şapkamın rengini kesin biliyorum!' der. 3. Bilgenin şapkası ne renktir ve nasıl bilmiştir?",
            "cevap": "KIRMIZI renktir. Eğer diğer iki kişi mavi olsaydı 1. Bilge hemen bilirdi (mavi bittiği için). 1. bilmediğine göre ikisi birden mavi değildir. 2. Bilge de bilemediğine göre 3. Bilge mavi olamaz; dolayısıyla 3. Bilge kırmızı olduğunu anlar."
        },
        {
            "no": 4,
            "baslik": "Gece Köprü Geçişi ve Tek Meşale",
            "soru": "Dört kişi (A: 1 dk, B: 2 dk, C: 7 dk, D: 10 dk) karanlıkta en fazla 2 kişi taşıyan bir köprüden tek meşaleyle geçecektir. İki kişi birlikte geçerken yavaş olanın hızında yürünür ve meşalenin geri getirilmesi şarttır. Dördü en az kaç dakikada karşıya geçer?",
            "cevap": "17 dakikada. 1) A ve B geçer (2 dk). 2) A meşaleyi geri getirir (1 dk, top: 3 dk). 3) En yavaş ikili C ve D geçer (10 dk, top: 13 dk). 4) Karşıdaki B meşaleyi getirir (2 dk, top: 15 dk). 5) A ve B birlikte geçer (2 dk, top: 17 dk)."
        },
        {
            "no": 5,
            "baslik": "Üç Şalter ve Kapalı Oda",
            "soru": "Dışarıdaki 1, 2, 3 numaralı şalterlerden sadece biri kapalı odadaki klasik akkor ampulü yakmaktadır. Odaya yalnızca BİR KEZ girme hakkınız olduğuna göre doğru şalteri kesin olarak nasıl anlarsınız?",
            "cevap": "1. şalteri açıp 10 dakika bekleyin ve kapatın. Hemen 2. şalteri açıp odaya girin. Lamba yanıyorsa 2'dir. Lamba sönük ama ampul sıcaksa 1'dir. Lamba sönük ve soğuksa hiç açılmayan 3'tür."
        },
        {
            "no": 6,
            "baslik": "Yalancılar Adası ve Yol Ayrımı",
            "soru": "Biri hep doğru, diğeri hep yalan söyleyen iki kardeş bir yol ayrımında durmaktadır. Yollardan biri doğru hedefe, diğeri uçuruma gider. Kardeşlerden birine sorulacak TEK BİR SORU ile doğru yol nasıl bulunur?",
            "cevap": "'Diğer kardeşine doğru yolu sorsaydım bana nereyi gösterirdi?' sorusu sorulur. Her iki kardeş de kesinlikle YANLIŞ yolu gösterir. Gösterilen yolun tersine gidilerek doğru yol bulunur."
        },
        {
            "no": 7,
            "baslik": "Monty Hall Kapı Değiştirme Paradoksu",
            "soru": "3 kapıdan birinde araba, ikisinde keçi vardır. 1. kapıyı seçtiniz. Kapıların ardını bilen sunucu içinde keçi olan 3. kapıyı açıp eler ve 'Seçimini 2. kapıyla değiştirmek ister misin?' der. Kazanma şansını artırmak için kapı değiştirilmeli midir?",
            "cevap": "KESİNLİKLE değiştirilmelidir. İlk seçtiğiniz kapıda araba olma ihtimali 1/3'tür. Sunucu bilerek keçiyi elediği için kalan diğer kapının kazanma ihtimali 2/3'e (2 katına) çıkar."
        },
        {
            "no": 8,
            "baslik": "Wason Dört Kart Seçim Mantığı",
            "soru": "Masanın üzerinde 4 kart durmaktadır: [E], [K], [4], [7]. Kural: 'Bir kartın bir yüzünde sesli harf varsa diğer yüzünde çift sayı olmalıdır.' Bu kuralın doğruluğunu test etmek için en az hangi kartları çevirmek zorundasınız?",
            "cevap": "[E] ve [7] kartları çevrilmelidir. [E] seslidir, arkasında çift sayı olup olmadığına bakılmalıdır. [7] tek sayıdır, arkasında sesli harf varsa kural bozulur. [4] ve [K] kartları kuralı bozamaz."
        },
        {
            "no": 9,
            "baslik": "Sonsuz Otel ve Yeni Müşteri Paradoksu",
            "soru": "Sonsuz sayıda odası olan ve her odası tamamen dolu bir Hilbert Oteli'ne yeni bir müşteri gelir. Müdür kimseyi dışarı atmadan ve tek kişilik oda kuralını bozmadan yeni müşteriye nasıl yer açar?",
            "cevap": "Her müşteriye 'Oda numaranız n ise n+1 numaralı odaya geçin' anonsu yapılır. Herkes bir sonraki odaya kayar; böylece 1 numaralı oda tamamen boşalır ve yeni müşteri oraya yerleştirilir."
        },
        {
            "no": 10,
            "baslik": "İki Kum Saati ile 15 Dakika Ölçümü",
            "soru": "Biri 7 dakikalık, diğeri 11 dakikalık iki kum saatini kullanarak tam 15 dakikalık süreyi nasıl ölçersiniz?",
            "cevap": "İkisini aynı anda başlatın. 7 bittiğinde 11'likte 4 dk kalır (bu anda süreyi başlatın). 11'lik bittiğinde 4 dk geçmiştir. Hemen 11'liği ters çevirip tam bitmesini bekleyin: 4 + 11 = 15 dakika ölçülür."
        }
    ]
}

def _ai_yeni_sorular_uret(kategori):
    prompt = (
        f"ÖSYM ALES ve mantık olimpiyatı standartlarında '{kategori}' konusunda 10 adet zihin zorlayıcı, hikayeli MANTIK SORUSU yaz.\n"
        "KESİNLİKLE A, B, C, D ŞIKLARI KULLANMA!\n"
        "Formatı kesinlikle şöyle yap:\n"
        "[SORU] [Başlık] Soru metni buraya\n"
        "[CEVAP] Kısa ve net mantıksal çözüm açıklaması\n"
    )
    ham = gemini.gemini_sor(prompt, "Sen dünyanın en iyi mantık olimpiyatı başyazarısın.")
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
            c_metin = "Mantıksal gerekçelendirme beklenmektedir."
        s_metin = re.sub(r'^(?:\[.*?\]|\d+[\).\s]*)', '', s_metin).strip()
        if len(s_metin) > 20:
            sorular.append({"no": no, "baslik": f"Akıl Yürütme #{no}", "soru": s_metin, "cevap": c_metin})
            no += 1
    return sorular if len(sorular) >= 5 else MANTIK_ARSIV["Akıl Yürütme & Mantık"]

def _a4_html_uret(sorular, kategori, ogrenci, yazdir_butonu=False):
    soru_kartlari = ""
    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        b_ad = s.get('baslik', f"Senaryo {s['no']}")
        soru_kartlari += (
            "<div style='margin-bottom:14px; padding-bottom:10px; border-bottom:1px dashed #cbd5e1; page-break-inside:avoid;'>"
            "<div style='display:flex; align-items:center; gap:8px; margin-bottom:5px;'>"
            f"<span style='background:#0f172a; color:#ffffff; font-size:11px; font-weight:900; padding:2px 7px; border-radius:3px;'>SORU {s['no']}</span>"
            f"<span style='font-size:12px; font-weight:800; color:#2563eb;'>{b_ad}</span>"
            "</div>"
            f"<div style='font-size:12.5px; font-weight:600; line-height:1.55; color:#0f172a; margin-top:4px;'>{f_soru}</div>"
            "<div style='color:#94a3b8; font-size:11px; margin-top:6px;'>Çözüm / Muhakeme Notunuz: ____________________________________________________________________________________</div>"
            "</div>"
        )

    cevaplar_html = ""
    for s in sorular:
        f_cvp = s['cevap'].replace('\n', '<br>')
        cevaplar_html += (
            f"<div style='font-size:11px; margin-bottom:6px; line-height:1.4;'><b>Soru {s['no']}:</b> {f_cvp}</div>"
        )

    ust_buton = ""
    if yazdir_butonu:
        ust_buton = (
            "<div style='text-align:right; padding:10px; background:#f8fafc; margin-bottom:12px;' class='no-print'>"
            "<button onclick='window.print()' style='background:#2563eb; color:#fff; border:none; padding:8px 18px; font-weight:800; border-radius:4px; cursor:pointer; font-size:13px;'>🖨️ Sayfayı Yazdır / PDF Kaydet</button>"
            "</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<style>
@page {{ size: A4; margin: 12mm 15mm; }}
body {{
    font-family: -apple-system, 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 24px;
}}
@media print {{
    .no-print {{ display: none !important; }}
    body {{ padding: 0 !important; }}
}}
</style>
</head>
<body>
{ust_buton}
<div style="border-bottom: 2px solid #0f172a; padding-bottom: 8px; margin-bottom: 16px; display:flex; justify-content:space-between; align-items:flex-end;">
    <div>
        <div style="font-size: 15px; font-weight: 900; letter-spacing:0.5px;">T.C. ÖSYM & MEB MANTIKSAL AKIL YÜRÜTME VE MUHAKEME TESTİ</div>
        <div style="font-size: 12px; color: #2563eb; font-weight: 800; margin-top:2px;">ALAN: {kategori.upper()} • 10 SORULUK A4 ÇALIŞMA FÖYÜ</div>
    </div>
    <div style="text-align:right; font-size: 11px; color: #475569; font-weight: 700;">
        Öğrenci: {ogrenci} | Kitapçık: A
    </div>
</div>

<div>
    {soru_kartlari}
</div>

<div style="margin-top: 20px; padding-top: 10px; border-top: 2px solid #0f172a; page-break-before: always;">
    <div style="font-size: 13px; font-weight: 900; margin-bottom: 10px; color: #0f172a;">📌 AYRINTILI MANTIKSAL ÇÖZÜMLER VE İSPATLAR:</div>
    {cevaplar_html}
</div>
</body>
</html>"""

def sayfa(veri, kaydet, kart, G):
    # Kontrol Araçları
    c1, c2, c3 = st.columns([1.5, 1.5, 1.2], gap="small")
    with c1:
        alan = st.selectbox("🎯 Mantık Alanı:", ["Akıl Yürütme & Mantık", "Algoritma & Şifreleme", "Dedektiflik & Vaka Analizi", "Felsefe & Etik Paradokslar"])
    with c2:
        session_key = f"a4_temiz_{alan}"
        if session_key not in st.session_state:
            st.session_state[session_key] = MANTIK_ARSIV.get(alan, MANTIK_ARSIV["Akıl Yürütme & Mantık"])

        if st.button("⚡ A4'ü Yenile (10 Yeni Soru Bas)", use_container_width=True, type="primary"):
            with st.spinner("Yapay zeka 10 yeni senaryolu soruyu A4 sayfasına basıyor..."):
                yeni = _ai_yeni_sorular_uret(alan)
                st.session_state[session_key] = yeni
                st.rerun()
    with c3:
        aktif_sorular = st.session_state.get(session_key, MANTIK_ARSIV["Akıl Yürütme & Mantık"])
        ogrenci_adi = veri.get("isim", "Öğrenci")
        pdf_html = _a4_html_uret(aktif_sorular, alan, ogrenci_adi, yazdir_butonu=True)
        st.download_button(
            label="🖨️ A4 Kitapçığı İndir / Yazdır",
            data=pdf_html,
            file_name=f"A4_Mantik_Kitapcik_{alan}.html",
            mime="text/html",
            use_container_width=True
        )

    # İZOLE GERÇEK A4 KAĞIDI GÖSTERİMİ (SIFIR SIZINTI - KESİN GÖRSEL KALİTE)
    a4_ic_html = _a4_html_uret(aktif_sorular, alan, ogrenci_adi, yazdir_butonu=False)
    components.html(a4_ic_html, height=1380, scrolling=True)

    # CEVAP ANAHTARI
    with st.expander("💡 10 Sorunun Ayrıntılı Mantıksal Çözümlerini Gör"):
        for s in aktif_sorular[:10]:
            st.markdown(f"**Soru {s['no']} ({s.get('baslik','')}):**")
            st.info(s['cevap'])
            st.write("")