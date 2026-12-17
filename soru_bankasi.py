# -*- coding: utf-8 -*-
import os, json, re, random
import streamlit as st
import gemini

VARSAYILAN_YORUM_SORULARI = [
    {
        "no": 1,
        "konu": "Matematiksel Düşünme & Mantık",
        "soru": "Bir manav, elindeki meyvelerin fiyatını belirlerken maliyet artışını doğrudan etiket fiyatına yansıtmak yerine, paket gramajlarını %20 azaltıp etiket fiyatını sabit tutma kararı almıştır. Tüketici psikolojisi ve birim maliyet açısından bu stratejinin satıcıya ve alıcıya etkilerini matematiksel gerekçelerle yorumlayınız.",
        "model_cevap": "Gramajın %20 azalması durumunda ürünün birim fiyatı %25 oranında artmış olur (100 gram 100 TL iken, 80 gram 100 TL olduğunda 1 gram fiyatı 1 TL'den 1.25 TL'ye çıkar). Satıcı nominal fiyatı değiştirmediği için 'gizli zam' (shrinkflation) yaparak talebin sert düşmesini engeller. Ancak tüketici birim başına ödediği tutar arttığı için reel olarak kayıptadır.",
        "kriter": "Birim fiyat artış oranının (%25) matematiksel olarak gösterilmesi ve talep elastikiyeti yorumu."
    },
    {
        "no": 2,
        "konu": "Paragrafta Anlam & Eleştirel Bakış",
        "soru": "'Yapay zekanın ürettiği metinler kusursuz bir dilbilgisine sahip olabilir ancak bir insanın kırık dökük cümlelerindeki yaşanmışlık sızısını asla taklit edemez.' Yazarın bu görüşüne katılıyor musunuz? Edebi eser üretiminde 'kusursuz teknik' ile 'insani kusur' arasındaki ilişkiyi gerekçelendirerek tartışınız.",
        "model_cevap": "Edebiyat yalnızca kurallara uygun cümle dizimi değil, duyguların, travmaların ve öznel deneyimlerin aktarımıdır. Yapay zeka var olan kalıpları harmanlarken insan, kendi zaaflarından ve eksikliklerinden özgün bir üslup doğurur. Dolayısıyla edebiyatta kusur, samimiyetin ve hakikatin bir yansımasıdır.",
        "kriter": "Teknik mükemmellik ile duygusal derinlik arasındaki farkın felsefi ve edebi olarak temellendirilmesi."
    },
    {
        "no": 3,
        "konu": "Problemler & Optimizasyon",
        "soru": "Bir kargo şirketi teslimat araçlarının yakıt tüketimini en aza indirmek için şehir içi dağıtımlarda hız sınırını düşürmeyi planlamaktadır. Ancak hızın düşmesi teslimat sürelerini uzatmakta ve mesai ücretlerini artırmaktadır. Şirket yönetiminin bu iki değişken arasındaki optimum dengeyi kurabilmesi için hangi analiz yöntemini izlemesi gerektiğini açıklayınız.",
        "model_cevap": "Yakıt tasarrufundan elde edilen marjinal kazanç ile artan işçilik/mesai maliyeti fonksiyonel olarak eşitlendiği nokta (türev analizi/marjinal maliyet dengesi) minimum toplam maliyeti verir. Hızın karesiyle artan yakıt tüketimi eğrisi ile doğrusal artan mesai maliyeti eğrisinin kesişim noktası optimum hızdır.",
        "kriter": "Marjinal maliyet analizi veya iki zıt değişkenin optimizasyon mantığının kurulması."
    }
]

def _ai_yorum_sorulari_uret(sinav, ders, konu, hedef_adet=10):
    """A-B-C-D şıksız, derinlemesine yorum ve açık uçlu sınav soruları üretir."""
    prompt = (
        f"{sinav} sınavı standartlarında {ders} dersinin '{konu}' konusunda tam {hedef_adet} adet derinlemesine muhakeme, analiz ve açık uçlu YORUM SORUSU hazırla.\n"
        "KESİNLİKLE A, B, C, D gibi çoktan seçmeli şıklar KULLANMA!\n"
        "Her soruyu şu formatta alt alta yaz:\n"
        "[SORU]\n"
        "Soru metni (Öğrencinin yorumlamasını, tartışmasını veya mantık yürütmesini gerektiren soru)\n"
        "[MODEL CEVAP]\n"
        "İdeal analitik yanıt ve açıklama\n"
        "[KRİTER]\n"
        "Cevapta aranacak kilit kavramlar\n"
    )
    ham = gemini.gemini_sor(prompt, "Sen ÖSYM soru komisyonunda açık uçlu ve muhakeme soruları hazırlayan uzman bir başyazarsın.")
    ayrilan = _metinden_yorum_sorulari_cek(ham, konu)
    return ayrilan if len(ayrilan) >= 2 else VARSAYILAN_YORUM_SORULARI

def _metinden_yorum_sorulari_cek(metin, konu):
    sorular = []
    bloklar = re.split(r'\[SORU\]|\n(?=SORU\s*\d+[:.]?)', metin, flags=re.I)
    no = 1
    for b in bloklar:
        if not b.strip() or len(b.strip()) < 35:
            continue
        cevap_m = re.search(r'\[MODEL\s*CEVAP\]|MODEL\s*CEVAP[\s:]*', b, re.I)
        kriter_m = re.search(r'\[KRİTER\]|KRİTER[\s:]*', b, re.I)

        if cevap_m:
            soru_metni = b[:cevap_m.start()].strip()
            kalan = b[cevap_m.end():].strip()
            if kriter_m:
                model_cevap = kalan[:kriter_m.start() - cevap_m.end()].strip() if kriter_m.start() > cevap_m.end() else kalan
                kriter = b[kriter_m.end():].strip()
            else:
                model_cevap = kalan
                kriter = "Analitik yaklaşım ve tutarlı gerekçelendirme."
        else:
            soru_metni = b.strip()
            model_cevap = "Model çözüm değerlendirme kriteri."
            kriter = "Mantıksal tutarlılık."

        soru_metni = re.sub(r'^(?:SORU\s*\d+[:.]?|\d+[\).\s]*)', '', soru_metni).strip()
        if len(soru_metni) > 20:
            sorular.append({
                "no": no,
                "konu": konu,
                "soru": soru_metni,
                "model_cevap": model_cevap,
                "kriter": kriter
            })
            no += 1
    return sorular

def _ogrenci_yorumunu_degerlendir(soru_metni, model_cevap, ogrenci_metni):
    """Yapay zeka öğrencinin yazdığı yorumu okur ve 10 üzerinden not verir."""
    prompt = (
        f"SORU: {soru_metni}\n\n"
        f"İDEAL MODEL CEVAP: {model_cevap}\n\n"
        f"ÖĞRENCİNİN YORUMU:\n'{ogrenci_metni}'\n\n"
        "Lütfen bir Süper Hoca olarak öğrencinin yorumunu değerlendir:\n"
        "1) 10 üzerinden bir puan ver (örn: 8/10).\n"
        "2) Hangi noktaları çok iyi yakalamış belirt.\n"
        "3) Hangi eksik veya kritik noktaları atlamış, samimi ve motive edici bir dille açıkla."
    )
    return gemini.gemini_sor(prompt, "Sen uzman bir sınav değerlendirme koçusun. Objektif ama çok motive edici değerlendir.")

def _a4_yorum_kitapcik_html(sorular, sinav, ders, ogrenci):
    """Alt alta sıralı, altında çizgili cevap alanı olan gerçek A4 sınav kağıdı."""
    soru_bloklari = ""
    model_cevaplar = ""

    for s in sorular:
        f_soru = s['soru'].replace('\n', '<br>')
        soru_bloklari += f"""
        <div class="soru-kutusu">
            <div class="soru-baslik">
                <span class="no-rozet">SORU {s['no']}</span>
                <span class="konu-rozet">[{s.get('konu', 'Yorum')}]</span>
            </div>
            <div class="soru-govde">{f_soru}</div>
            <div class="cevap-cizgileri">
                <div style="font-size:10.5px; font-weight:700; color:#64748b; margin-bottom:4px;">ÖĞRENCİ ANALİZ VE CEVAP ALANI:</div>
                <div class="cizgi"></div>
                <div class="cizgi"></div>
                <div class="cizgi"></div>
                <div class="cizgi"></div>
            </div>
        </div>
        """
        f_cevap = s['model_cevap'].replace('\n', '<br>')
        model_cevaplar += f"""
        <div style="margin-bottom:12px; font-size:11px; line-height:1.45;">
            <b>SORU {s['no']} Model Analizi:</b> {f_cevap}<br>
            <span style="color:#2563eb; font-weight:700;">Kriter:</span> {s.get('kriter', '')}
        </div>
        """

    html = f"""<!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>{sinav} {ders} - Açık Uçlu Yorum Kitapçığı</title>
        <style>
            @page {{ size: A4; margin: 12mm 16mm; }}
            body {{ font-family: -apple-system, "Segoe UI", Arial, sans-serif; color: #0f172a; background: #fff; margin:0; padding:0; }}
            .no-print {{ text-align: right; padding: 10px 0; background: #f8fafc; margin-bottom: 15px; }}
            .print-btn {{ background: #2563eb; color: #fff; border: none; padding: 8px 18px; font-weight: 800; border-radius: 6px; cursor: pointer; }}
            .kitapcik-header {{ border-bottom: 2px solid #0f172a; padding-bottom: 8px; margin-bottom: 16px; display:flex; justify-content:space-between; align-items:flex-end; }}
            .soru-kutusu {{ page-break-inside: avoid; margin-bottom: 18px; padding-bottom: 14px; border-bottom: 1px dashed #cbd5e1; }}
            .soru-baslik {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }}
            .no-rozet {{ background: #0f172a; color: #fff; font-size: 11px; font-weight: 900; padding: 2px 7px; border-radius: 3px; }}
            .konu-rozet {{ font-size: 11px; color: #64748b; font-weight: 700; }}
            .soru-govde {{ font-size: 12.5px; font-weight: 600; line-height: 1.5; color: #0f172a; margin-bottom: 12px; }}
            .cevap-cizgileri {{ margin-top: 10px; }}
            .cizgi {{ border-bottom: 1px solid #cbd5e1; height: 18px; margin-bottom: 2px; }}
            .model-cevap-alani {{ page-break-before: always; margin-top: 25px; padding-top: 15px; border-top: 2px solid #0f172a; }}
            @media print {{ .no-print {{ display: none !important; }} }}
        </style>
    </head>
    <body>
        <div class="no-print">
            <button class="print-btn" onclick="window.print()">🖨️ Yazdır / PDF Olarak Kaydet</button>
        </div>
        <div class="kitapcik-header">
            <div>
                <div style="font-size: 15px; font-weight: 900;">📄 T.C. ÖSYM & MEB AÇIK UÇLU MUHAKEME TESTİ</div>
                <div style="font-size: 13px; font-weight: 800; color: #2563eb; margin-top: 2px;">{sinav} • {ders.upper()} YORUM KİTAPÇIĞI</div>
            </div>
            <div style="text-align: right; font-size: 12px; font-weight: 700; color: #475569;">
                <b>Öğrenci:</b> {ogrenci} | <b>Soru Sayısı:</b> {len(sorular)}
            </div>
        </div>

        <div>
            {soru_bloklari}
        </div>

        <div class="model-cevap-alani">
            <div style="font-size: 14px; font-weight: 900; margin-bottom: 12px; color: #0f172a;">📌 MODEL CEVAPLAR VE DEĞERLENDİRME KRİTERLERİ:</div>
            {model_cevaplar}
        </div>
    </body>
    </html>
    """
    return html

def sayfa(veri, kaydet, kart, G):
    A4_KONTRAST_CSS = """
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
.a4-kagit-govde {
    background-color: #FFFFFF !important;
    border: 2px solid #CBD5E1 !important;
    border-radius: 8px !important;
    padding: 24px 30px !important;
    margin: 15px auto 20px auto !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3) !important;
}
.a4-kagit-govde * { color: #0F172A !important; }
.a4-yorum-kart {
    background-color: #FFFFFF !important;
    border: 2px solid #E2E8F0 !important;
    border-left: 6px solid #F59E0B !important;
    border-radius: 8px !important;
    padding: 20px 24px !important;
    margin-bottom: 16px !important;
}
.a4-yorum-kart * { color: #0F172A !important; }
</style>
"""
    st.markdown(A4_KONTRAST_CSS, unsafe_allow_html=True)

    # 1. SINAV, DERS VE SORU SAYISI SEÇİMİ
    c1, c2, c3, c4 = st.columns([1.5, 1.5, 1.5, 1.2], gap="small")
    with c1:
        sinav_kategori = st.selectbox("Sınav:", ["YKS-TYT", "YKS-AYT", "KPSS"])
    with c2:
        dersler = ["Matematik & Mantık", "Türkçe & Paragraf", "Tarih & Felsefe", "Fizik & Doğa", "Genel Kültür"]
        secilen_ders = st.selectbox("Ders / Alan:", dersler)
    with c3:
        konular = ["Eleştirel Düşünme", "Sebep-Sonuç Analizi", "Sayısal Mantık", "Metin Yorumlama", "Optimizasyon"]
        secilen_konu = st.selectbox("Konu / Beceri:", konular)
    with c4:
        hedef_adet = st.selectbox("Soru Sayısı:", [5, 10, 20], index=1)

    session_key = f"yorum_sb_{sinav_kategori}_{secilen_ders}"
    if session_key not in st.session_state:
        st.session_state[session_key] = VARSAYILAN_YORUM_SORULARI

    sorular = st.session_state.get(session_key, VARSAYILAN_YORUM_SORULARI)

    # 2. ÜST BUTONLAR: PDF İNDİR VE YENİ YORUM SORULARI ÜRET
    b1, b2 = st.columns([1.2, 1])
    with b1:
        pdf_html = _a4_yorum_kitapcik_html(sorular, sinav_kategori, secilen_ders, veri.get("isim", "Öğrenci"))
        st.download_button(
            label=f"📄 {len(sorular)} Soruluk Açık Uçlu A4 Kitapçığı İndir",
            data=pdf_html,
            file_name=f"Yorum_Kitapcik_{sinav_kategori}_{len(sorular)}Soru.html",
            mime="text/html",
            use_container_width=True,
            type="primary"
        )
    with b2:
        if st.button(f"⚡ {hedef_adet} Yeni Yorum Sorusu Üret", use_container_width=True):
            with st.spinner(f"Süper Hoca tam {hedef_adet} adet açık uçlu yorum ve muhakeme sorusu hazırlıyor..."):
                yeni = _ai_yorum_sorulari_uret(sinav_kategori, secilen_ders, secilen_konu, hedef_adet)
                if yeni:
                    st.session_state[session_key] = yeni
                    st.session_state[f"vy_{session_key}"] = st.session_state.get(f"vy_{session_key}", 0) + 1
                    st.success(f"{len(yeni)} açık uçlu yorum sorusu hazırlandı!")
                    st.rerun()

    # 3. KİTAPÇIK BAŞLIĞI
    st.markdown(f"""
        <div class='a4-kagit-govde'>
            <div style='display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid #0f172a; padding-bottom:8px;'>
                <span style='font-size:16px; font-weight:900;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU MUHAKEME TESTİ</span>
                <span style='background:#F59E0B; color:#000 !important; font-size:11px; font-weight:900; padding:3px 10px; border-radius:4px;'>ŞIKSIZ / YORUM</span>
            </div>
            <div style='text-align:center; font-size:18px; font-weight:900; margin-top:10px;'>
                {sinav_kategori} • {secilen_ders.upper()} YORUM VE ANALİZ TESTİ ({len(sorular)} SORU)
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 4. SORULAR VE ÖĞRENCİ CEVAP ALANI (TAMAMEN ALT ALTA)
    versiyon = st.session_state.get(f"vy_{session_key}", 0)
    for i, s in enumerate(sorular):
        f_soru = s['soru'].replace('\n', '<br>')
        st.markdown(f"""
            <div class='a4-yorum-kart'>
                <div style='display:flex; align-items:center; gap:8px;'>
                    <span style='background:#0F172A; color:#FFF !important; font-size:12px; font-weight:900; padding:2px 8px; border-radius:4px;'>SORU {s.get('no', i+1)}</span>
                    <span style='color:#64748B !important; font-size:12px; font-weight:700;'>[{s.get('konu', 'Yorum & Muhakeme')}]</span>
                </div>
                <div style='font-size:15.5px; font-weight:700; color:#0F172A !important; margin:10px 0; line-height:1.6;'>
                    {f_soru}
                </div>
            </div>
        """, unsafe_allow_html=True)

        ogrenci_yorumu = st.text_area(
            f"Soru {s.get('no', i+1)} Analiz ve Çözüm Yorumunu Buraya Yaz:",
            key=f"yorum_cevap_{session_key}_{versiyon}_{i}",
            height=90,
            placeholder="Cevabını ve mantığını buraya yaz, ardından yapay zekaya puanlat..."
        )

        col_aks1, col_aks2 = st.columns([1.5, 2])
        with col_aks1:
            if st.button(f"🧠 Yorumumu Puanla (Soru {s.get('no', i+1)})", key=f"btn_puanla_{session_key}_{versiyon}_{i}"):
                if ogrenci_yorumu.strip():
                    with st.spinner("Süper Hoca analizinizi inceliyor..."):
                        degerlendirme = _ogrenci_yorumunu_degerlendir(s['soru'], s['model_cevap'], ogrenci_yorumu)
                        st.info(degerlendirme)
                else:
                    st.warning("Lütfen önce kutuya kendi çözümünü veya yorumunu yaz.")

        with st.expander("💡 Süper Hoca Model Analizini ve Kriterini Gör"):
            st.markdown(f"**Örnek İdeal Cevap:**\n{s['model_cevap']}")
            st.markdown(f"**Değerlendirme Kriteri:** {s.get('kriter', '')}")

        st.write("")