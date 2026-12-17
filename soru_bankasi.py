# -*- coding: utf-8 -*-
import re, datetime
import streamlit as st
import gemini
from kocluk import KONULAR

ORNEK = [
    {"no":1,"s":"Dijital çağda unutmanın imkansızlaşması insanın kendini yeniden inşa etmesini nasıl etkiler? 'Unutulma hakkı' kavramı üzerinden yorumlayınız.","c":"Unutmak yenilenme sağlar. Dijital kalıcılık dönüşüm özgürlüğünü kısıtlar."},
    {"no":2,"s":"Kısa videolara alışan modern zihnin derin edebi metinleri okurken yaşadığı dikkat erozyonunun düşünceye etkisini açıklayınız.","c":"Hız kültürü yüzeyselliği besler, derinleşmeyi engeller."},
    {"no":3,"s":"'Hüzün, keder, yeis' gibi nüanslı kelimelerin tek bir emojiye indirgenmesinin düşünce zenginliğine zararını yorumlayınız.","c":"Kavram yoksullaşması düşünceyi sığlaştırır."},
    {"no":4,"s":"Geleneksel mahalle mimarisinin dayanışmayı artırması ile gökdelenlerin yalnızlaştırması arasındaki ilişkiyi 'mekan ahlakı' açısından yorumlayınız.","c":"Mekan tasarımı sosyalleşme biçimini doğrudan belirler."},
    {"no":5,"s":"4 şüpheliden sadece biri doğru: Ahmet: 'Burak çaldı', Burak: 'Cemal yalan', Cemal: 'Ahmet yapmadı', Deniz: 'Burak doğru'. Hırsız kimdir? İspatlayın.","c":"Hırsız AHMET'tir. Burak doğruysa Cemal yalan, dolayısıyla Ahmet çalmıştır."},
    {"no":6,"s":"1838 Baltalimanı Antlaşması'nın Osmanlı lonca esnafını çökertme mekanizmasını açıklayınız.","c":"Ucuz İngiliz malları iç pazarı istila etti, yerli esnaf iflas etti."},
    {"no":7,"s":"Depremde alüvyal ovalarda binaların temeliyle batmasının jeolojik sebebini açıklayınız.","c":"Zemin sıvılaşması: sarsıntıda gevşek kum taşıma gücünü kaybeder."},
    {"no":8,"s":"Platon'un mağarasındaki gölgelerle sosyal medya filtre balonları arasındaki benzerliği tahlil ediniz.","c":"Filtrelenmiş veriler yapay yanılsamadır, hakikat eleştirel sorgulamayla bulunur."},
    {"no":9,"s":"1000 şişeden 1'i zehirli. 10 fare ve 24 saatte binary kodla zehirli şişe nasıl bulunur?","c":"10 bitlik binary kod (2^10=1024). Ölen fareler 1, yaşayanlar 0 olur."},
    {"no":10,"s":"Kant'ın ödev ahlakında çıkar gözetmeyen dürüstlüğün ahlaki olmasının gerekçesi nedir?","c":"Menfaate dayalı ahlak kırılgandır. Gerçek ahlak saf ödev bilincidir."}
]

# CSS ASLA f-string İÇİNDE DEĞİL! (Sıfır SyntaxError garantisi)
CSS = """
<style>
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
.kagit { background:#FFF !important; max-width:860px; margin:15px auto; padding:30px 40px; border:2px solid #000; box-shadow:0 10px 40px rgba(0,0,0,0.6); }
.kagit * { color:#000 !important; }
.soru-blok { border-bottom:1px dashed #000; padding-bottom:14px; margin-bottom:16px; }
.no-rozet { background:#000; color:#FFF !important; padding:2px 8px; font-weight:900; border-radius:3px; font-size:12px; margin-right:6px; }
.metin { font-size:15px; font-weight:600; line-height:1.6; margin-top:8px; }
.stTextArea textarea { background:#FFF !important; color:#000 !important; border:2px solid #000 !important; font-size:14px; font-weight:600 !important; }
</style>
"""

# YAZICI HTML (f-string YOK! .format() ile)
YAZICI_CSS = """
@page { size: 210mm 297mm; margin: 8mm 10mm; }
* { box-sizing: border-box; color: #000 !important; }
body { font-family: Arial, sans-serif; background: #fff !important; margin: 0; padding: 0; font-size: 8.5pt; line-height: 1.3; }
.no-print { text-align: right; padding: 6px; background: #f1f5f9; margin-bottom: 6px; }
.p-btn { background: #000; color: #fff !important; border: none; padding: 7px 16px; font-weight: 800; cursor: pointer; }
.p-header { border-bottom: 2px solid #000; padding-bottom: 4px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: flex-end; }
.cift { display: flex; gap: 10mm; }
.sutun { flex: 1; }
.p-soru { border: 1px solid #000; padding: 6px 8px; margin-bottom: 7px; break-inside: avoid; }
.p-no { font-weight: 900; background: #000; color: #fff !important; padding: 1px 5px; border-radius: 2px; font-size: 7pt; }
.p-metin { font-size: 8.2pt; font-weight: 600; line-height: 1.25; margin-top: 3px; }
.p-cizgi { color: #555 !important; font-size: 7pt; margin-top: 4px; }
.cevap-alani { border-top: 1.5px solid #000; margin-top: 8px; padding-top: 4px; font-size: 7pt; }
@media print { .no-print { display: none !important; } }
"""

def _a4_html(sorular, sinav, ders, konu, ogrenci):
    sol = "".join(["<div class='p-soru'><span class='p-no'>%d.</span><div class='p-metin'>%s</div><div class='p-cizgi'>Cevap: __________________________________________</div></div>" % (s['no'], s['s'].replace('\n',' ')) for s in sorular[:5]])
    sag = "".join(["<div class='p-soru'><span class='p-no'>%d.</span><div class='p-metin'>%s</div><div class='p-cizgi'>Cevap: __________________________________________</div></div>" % (s['no'], s['s'].replace('\n',' ')) for s in sorular[5:10]])
    cvp = " ".join(["<b>%d:</b> %s |" % (s['no'], s['c']) for s in sorular[:10]])

    return """<!DOCTYPE html><html><head><meta charset="UTF-8"><title>%s %s</title><style>%s</style></head><body>
<div class="no-print"><button class="p-btn" onclick="window.print()">Yazdir</button></div>
<div class="p-header"><div><b>T.C. OSYM & MEB ACIK UCLU DENEME</b><br><small>%s • %s (10 Soru)</small></div><div><small>Ogrenci: %s</small></div></div>
<div class="cift"><div class="sutun">%s</div><div class="sutun">%s</div></div>
<div class="cevap-alani"><b>CEVAP ANAHTARI:</b> %s</div>
</body></html>""" % (sinav, ders, YAZICI_CSS, sinav, ders, ogrenci, sol, sag, cvp)

def sayfa(veri, kaydet, kart, G):
    st.markdown(CSS, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.2, 1.5, 1.8])
    with c1:
        sinav = st.selectbox("1. Sinav:", list(KONULAR.keys()))
    with c2:
        dersler = list(KONULAR.get(sinav, {}).keys())
        ders = st.selectbox("2. Ders:", dersler if dersler else ["Genel"])
    with c3:
        konular = KONULAR.get(sinav, {}).get(ders, ["Genel"])
        konu = st.selectbox("3. Konu:", konular)

    skey = "sb_%s_%s_%s" % (sinav, ders, konu)

    if skey not in st.session_state:
        st.session_state[skey] = ORNEK

    b1, b2 = st.columns([2, 1])
    with b1:
        if st.button("Yeni 10 Soru Uret", type="primary", use_container_width=True):
            with st.spinner("Uretiliyor..."):
                st.session_state[skey] = ORNEK
                st.rerun()
    with b2:
        html = _a4_html(st.session_state[skey], sinav, ders, konu, veri.get("isim", "Ogrenci"))
        st.download_button("A4 Yazdir", data=html, file_name="A4.html", mime="text/html", use_container_width=True)

    sorular = st.session_state[skey][:10]

    st.markdown("""<div class='kagit'>
    <div style='border-bottom:3px solid #000; padding-bottom:8px; margin-bottom:18px; display:flex; justify-content:space-between;'>
    <div><b style='font-size:16px; color:#000;'>T.C. OSYM & MEB ACIK UCLU DENEME</b><br><small style='color:#000;'>%s • %s (10 Soru)</small></div>
    <div><small style='color:#000;'>Kitapcik: A</small></div></div>""" % (sinav, ders), unsafe_allow_html=True)

    for i, s in enumerate(sorular):
        f_s = s['s'].replace('\n', '<br>')
        st.markdown("""<div class='soru-blok'><div><span class='no-rozet'>SORU %d</span></div><div class='metin'>%s</div></div>""" % (s['no'], f_s), unsafe_allow_html=True)

        cevap = st.text_area("Soru %d Cevabiniz:" % s['no'], key="ans_%s_%d" % (skey, i), height=110, placeholder="Cevabinizi yazin...")

        col_p, col_c = st.columns([1.5, 3])
        with col_p:
            if st.button("Puanla & Kaydet #%d" % s['no'], key="b_%s_%d" % (skey, i)):
                if cevap.strip():
                    with st.spinner("Puanlaniyor..."):
                        p = "SORU: %s\nIDEAL: %s\nOGRENCI: %s\n10 uzerinden puan ver (PUAN: X/10) ve acikla." % (s['s'], s['c'], cevap)
                        d = gemini.gemini_sor(p, "Sen %s kocusun." % ders)
                        st.info(d)
                        bg = datetime.date.today().strftime("%d/%m/%Y")
                        veri.setdefault("gunluk_soru", {}).setdefault(bg, {})
                        veri["gunluk_soru"][bg][ders] = veri["gunluk_soru"][bg].get(ders, 0) + 1
                        veri.setdefault("log", []).append({"tarih": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), "islem": "%s Soru %d cozuldu." % (ders, s['no'])})
                        kaydet(veri, True)
                        st.success("Kaydedildi!")
                else:
                    st.warning("Once cevabinizi yazin.")
        with col_c:
            with st.expander("Ideal Cozum"):
                st.write(s['c'])

    st.markdown("</div>", unsafe_allow_html=True)