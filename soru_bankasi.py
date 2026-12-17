# -*- coding: utf-8 -*-
import re, datetime
import streamlit as st
import gemini
from kocluk import KONULAR

# --- KISA VE NET BAŞLANGIÇ SORULARI ---
ORNEK_SORULAR = [
    {"no": 1, "soru": "Dijital çağda her bilginin sunucularda depolanıp unutulmanın imkansızlaşması, insan psikolojisindeki arınma ve yenilenme sürecini nasıl etkiler? 'Unutulma hakkı' kavramı üzerinden yorumlayınız.", "cevap": "Unutmak geçmişin yükünü hafifletip bireye yenilenme şansı verir. Dijital kalıcılık ise insanı geçmiş hatalarıyla prangalayıp dönüşüm özgürlüğünü kısıtlar."},
    {"no": 2, "soru": "Kısa videolara alışan modern zihnin derin edebi metinleri okurken yaşadığı dikkat erozyonunun düşünce üretme kapasitesine etkisini açıklayınız.", "cevap": "Hız kültürü yüzeyselliği besler; sabır ve tefekkür gerektiren felsefi derinlik ile estetik kavrayışı köreltir."},
    {"no": 3, "soru": "Dildeki 'hüzün, keder, yeis, kahır' gibi nüanslı kelimelerin tek bir ağlayan emojiye indirgenmesinin düşünce zenginliğine zararını açıklayınız.", "cevap": "Kelimeler düşüncenin sınırlarını belirler; kavram yoksullaşması zihnin duygusal ve felsefi incelikleri ifade etmesini engeller."},
    {"no": 4, "soru": "Geleneksel mahalle mimarisinin insan dayanışmasını artırması ile modern gökdelenlerin bireyi yalnızlaştırması arasındaki bağı 'mekan ahlakı' açısından yorumlayınız.", "cevap": "Fiziki mekan tasarımı bireylerin karşılaşma ve empati kurma sıklığını belirler; dikey betonlaşma insanı cam kafeslere hapseder."},
    {"no": 5, "soru": "Bir şirkette 4 şüpheliden yalnız 1'i doğru söylüyor: Ahmet: 'Burak çaldı', Burak: 'Cemal yalan söylüyor', Cemal: 'Ahmet çalmadı', Deniz: 'Burak doğru söylüyor'. Hırsız kimdir? İspatlayınız.", "cevap": "Hırsız AHMET'tir. Burak doğruysa Cemal yalan söyler; Cemal'in 'Ahmet yapmadı' sözü yalansa hırsız Ahmet'tir. Diğer herkes yalan söylemiş olur."},
    {"no": 6, "soru": "1838 Baltalimanı Antlaşması ile yabancı tüccarlara iç gümrük muafiyeti tanınmasının Osmanlı yerli lonca esnafını çökertme mekanizmasını açıklayınız.", "cevap": "Ucuz seri üretim Avrupa fabrika malları iç pazarı istila etmiş; ağır vergi ödeyen yerli el tezgahları rekabet edemeyerek iflas etmiştir."},
    {"no": 7, "soru": "Depremde fay hattından uzaktaki alüvyal tarım ovalarında binaların temeliyle batmasının (zemin sıvılaşması) jeolojik sebebini açıklayınız.", "cevap": "Sarsıntı anında yeraltı suyu gevşek kum tanelerini birbirinden ayırır; zemin taşıma gücünü kaybedip sıvı gibi davranarak binaları yutar."},
    {"no": 8, "soru": "Platon'un mağara alegorisindeki duvara vuran gölgeleri tek gerçeklik sanan mahkumlar ile günümüz sosyal medya filtre balonları arasındaki benzerliği tahlil ediniz.", "cevap": "Algoritmaların kişiye özel sunduğu filtrelenmiş veriler mağaradaki gölgeler gibi yapay bir yanılsamadır; hakikat eleştirel sorgulamayla aranmalıdır."},
    {"no": 9, "soru": "1000 şurup şişesinden 1'i zehirlidir. 10 fare ve 24 saatlik tek bir test süresiyle ikili sayı sistemi (binary) mantığı kurularak zehirli şişe nasıl bulunur?", "cevap": "Şişeler 10 bitlik binary kodla numaralandırılır (2^10=1024). Her fare bir basamağı temsil eder. Ölen fareler 1, yaşayanlar 0 yazılarak şişe bulunur."},
    {"no": 10, "soru": "Kant'ın ödev ahlakında bir esnafın müşteri kaybetmemek için dürüst tartması neden ahlaki değildir de vazife olduğu için tartması ahlakidir?", "cevap": "Menfaate dayalı eylem koşulludur, çıkar bittiğinde dürüstlük de biter. Gerçek ahlak hiçbir dünyevi karşılık beklemeyen saf iyi niyetli ödev bilincidir."}
]

def _ai_soru_uret(sinav, ders, konu):
    prompt = (
        f"ÖSYM {sinav} sınavı standartlarında {ders} dersinin '{konu}' konusunda tam 10 adet AÇIK UÇLU UZUN YORUM/MUHAKEME SORUSU yaz.\n"
        "KESİNLİKLE ŞIK (A, B, C, D) KULLANMA!\n"
        "Formatı AYNEN şöyle yap:\n"
        "1. [Soru metni]\nCEVAP: [Kısa model çözüm]\n"
        "2. [Soru metni]\nCEVAP: [Kısa model çözüm]\n"
    )
    ham = gemini.gemini_sor(prompt, f"Sen {sinav} {ders} başyazarısın.")
    sorular = []
    bloklar = re.split(r'\n(?=\d+[\.\)])', ham)
    no = 1
    for b in bloklar:
        if len(b.strip()) < 30: continue
        parts = re.split(r'CEVAP[\s:]*', b, flags=re.I)
        s_m = re.sub(r'^\d+[\.\)]\s*', '', parts[0]).strip()
        c_m = parts[1].strip() if len(parts) > 1 else "Analitik model çözüm."
        if len(s_m) > 20:
            sorular.append({"no": no, "soru": s_m, "cevap": c_m})
            no += 1
            if len(sorular) >= 10: break
    while len(sorular) < 10:
        k = dict(ORNEK_SORULAR[len(sorular) % len(ORNEK_SORULAR)])
        k["no"] = len(sorular) + 1
        sorular.append(k)
    return sorular[:10]

def _a4_yazici_html(sorular, sinav, ders, konu, ogrenci):
    sol_html = "".join([f"<div class='p-soru'><span class='p-no'>{s['no']}.</span> {s['soru']}<div class='p-cizgi'>Cevap: __________________________________________________</div></div>" for s in sorular[:5]])
    sag_html = "".join([f"<div class='p-soru'><span class='p-no'>{s['no']}.</span> {s['soru']}<div class='p-cizgi'>Cevap: __________________________________________________</div></div>" for s in sorular[5:10]])
    cvp_html = "".join([f"<span><b>{s['no']}:</b> {s['cevap']} | </span>" for s in sorular[:10]])

    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>{sinav} {ders}</title><style>
    @page {{ size: 210mm 297mm; margin: 8mm 10mm; }}
    * {{ box-sizing: border-box; color: #000000 !important; }}
    body {{ font-family: -apple-system, Arial, sans-serif; background: #fff !important; margin: 0; padding: 0; font-size: 8.4pt; line-height: 1.25; }}
    .no-print {{ text-align: right; padding: 6px; background: #f1f5f9; margin-bottom: 6px; }}
    .p-btn {{ background: #000; color: #fff !important; border: none; padding: 6px 14px; font-weight: 800; cursor: pointer; }}
    .p-header {{ border-bottom: 2px solid #000; padding-bottom: 4px; margin-bottom: 8px; display: flex; justify-content: space-between; }}
    .cift-sutun {{ display: flex; gap: 12mm; }}
    .sutun {{ flex: 1; }}
    .p-soru {{ border: 1px solid #000; padding: 6px 8px; margin-bottom: 6px; break-inside: avoid; }}
    .p-no {{ font-weight: 900; }}
    .p-cizgi {{ color: #555 !important; font-size: 7.2pt; margin-top: 5px; }}
    .cevap-alani {{ border-top: 1.5px solid #000; margin-top: 8px; padding-top: 4px; font-size: 7.2pt; }}
    @media print {{ .no-print {{ display: none !important; }} }}
    </style></head><body>
    <div class="no-print"><button class="p-btn" onclick="window.print()">🖨️ Sayfayı Yazdır / PDF Kaydet (1 SAYFA)</button></div>
    <div class="p-header"><div><b>T.C. ÖSYM & MEB AÇIK UÇLU DENEME FÖYÜ</b><br><small>{sinav} • {ders.upper()} — {konu.upper()} (10 SORU)</small></div><div><small>Öğrenci: {ogrenci} | Tek Sayfa</small></div></div>
    <div class="cift-sutun"><div class="sutun">{sol_html}</div><div class="sutun">{sag_html}</div></div>
    <div class="cevap-alani"><b>CEVAP ANAHTARI:</b> {cvp_html}</div>
    </body></html>"""

def sayfa(veri, kaydet, kart, G):
    st.markdown("""<style>
    [data-testid="stSidebar"] * { color: #F8FAFC !important; }
    .a4-kagit { background: #FFFFFF !important; max-width: 860px; margin: 15px auto; padding: 35px 45px; border: 2px solid #000000; box-shadow: 0 10px 40px rgba(0,0,0,0.6); }
    .a4-kagit * { color: #000000 !important; }
    .a4-soru { border-bottom: 1.5px dashed #000000; padding-bottom: 16px; margin-bottom: 18px; }
    .a4-no { background: #000000; color: #FFFFFF !important; padding: 2px 8px; font-weight: 900; border-radius: 3px; font-size: 12px; margin-right: 6px; }
    .stTextArea textarea { background: #FFFFFF !important; color: #000000 !important; border: 2px solid #000000 !important; font-size: 14.5px; font-weight: 600; }
    </style>""", unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.2, 1.5, 1.8], gap="small")
    with c1:
        sinav_list = list(KONULAR.keys())
        sinav = st.selectbox("🎓 1. Sınav:", sinav_list)
    with c2:
        ders_list = list(KONULAR.get(sinav, {}).keys())
        ders = st.selectbox("📚 2. Ders:", ders_list if ders_list else ["Genel"])
    with c3:
        konu_list = KONULAR.get(sinav, {}).get(ders, ["Genel"])
        konu = st.selectbox("🎯 3. Konu:", konu_list)

    s_key = f"sb_v_{sinav}_{ders}_{konu}"
    if s_key not in st.session_state:
        st.session_state[s_key] = ORNEK_SORULAR

    c_b1, c_b2 = st.columns([2.5, 1.5])
    with c_b1:
        if st.button("⚡ Soruları Yenile (10 Yeni Soru Üret)", type="primary", use_container_width=True):
            with st.spinner(f"{ders} - {konu} için 10 yeni soru hazırlanıyor..."):
                st.session_state[s_key] = _ai_soru_uret(sinav, ders, konu)
                st.rerun()
    with c_b2:
        pdf_html = _a4_yazici_html(st.session_state[s_key], sinav, ders, konu, veri.get("isim", "Öğrenci"))
        st.download_button("🖨️ A4 Kitapçığı Yazdır (Tam 1 Sayfa)", data=pdf_html, file_name=f"A4_{sinav}_{ders}.html", mime="text/html", use_container_width=True)

    sorular = st.session_state[s_key][:10]

    st.markdown(f"""<div class='a4-kagit'>
    <div style='border-bottom: 3px solid #000; padding-bottom: 8px; margin-bottom: 18px; display:flex; justify-content:space-between;'>
        <div><b style='font-size:16px;'>📄 T.C. ÖSYM & MEB AÇIK UÇLU DENEME FÖYÜ</b><br><small>{sinav} • {ders.upper()} — {konu.upper()} (10 SORU)</small></div>
        <div><small>Öğrenci: {veri.get('isim', 'Öğrenci')} | Kitapçık: A</small></div>
    </div>""", unsafe_allow_html=True)

    for i, s in enumerate(sorular):
        f_s = s['soru'].replace('\n', '<br>')
        st.markdown(f"""<div class='a4-soru'><div><span class='a4-no'>SORU {s['no']}</span> <b>[{ders} - {konu}]</b></div><div style='font-size:15px; font-weight:600; margin-top:8px; line-height:1.6;'>{f_s}</div></div>""", unsafe_allow_html=True)
        cevap = st.text_area(f"Soru {s['no']} Çözümünüz:", key=f"ans_{s_key}_{i}", height=110, placeholder="Cevabınızı buraya yazın...")

        col_p, col_c = st.columns([1.8, 3])
        with col_p:
            if st.button(f"🧠 Puanla & Kaydet (#{s['no']})", key=f"btn_{s_key}_{i}"):
                if cevap.strip():
                    with st.spinner("Puanlanıyor..."):
                        p = f"SORU: {s['soru']}\nİDEAL: {s['cevap']}\nÖĞRENCİ: {cevap}\n10 üzerinden puan ver (örn: PUAN: 8/10) ve açıkla."
                        deg = gemini.gemini_sor(p, f"Sen {ders} koçusun.")
                        st.info(deg)
                        bg = datetime.date.today().strftime("%d/%m/%Y")
                        veri.setdefault("gunluk_soru", {}).setdefault(bg, {})
                        veri["gunluk_soru"][bg][ders] = veri["gunluk_soru"][bg].get(ders, 0) + 1
                        veri.setdefault("log", []).append({"tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), "islem": f"{ders} Soru {s['no']} çözüldü."})
                        kaydet(veri, True)
                        st.success("🏆 Başarılarıma ve Haftalık Rapor'a kaydedildi!")
                else:
                    st.warning("Önce cevabınızı yazın.")
        with col_c:
            with st.expander("💡 İdeal Çözümü Gör"):
                st.write(s['cevap'])
        st.write("")

    st.markdown("""<div style='border-top:2px solid #000; padding-top:8px; margin-top:15px; display:flex; justify-content:space-between; font-size:11px;'><span>Süper Hoca AI</span><span>Test Bitti.</span></div></div>""", unsafe_allow_html=True)