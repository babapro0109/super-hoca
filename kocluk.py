# -*- coding: utf-8 -*-
import datetime
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

_K = {
    "YKS-TYT": {
        "Matematik": "Temel Kavramlar,Sayi Basamaklari,Bolme,EBOB EKOK,"
                     "Rasyonel,Esitsizlik,Mutlak Deger,Uslu Sayilar,"
                     "Koklu Sayilar,Carpanlara Ayirma,Oran Oranti,"
                     "Problemler,Kumeler,Fonksiyon,Permutasyon,"
                     "Olasilik,Ucgenler,Dortgenler,Cember,Kati Cisim",
        "Turkce": "Sozcukte Anlam,Cumlede Anlam,Paragraf,Ses Bilgisi,"
                  "Yazim,Noktalama,Sozcuk Turleri,Fiilimsi,"
                  "Cumle Ogeleri,Anlatim Bozuklugu",
        "Fizik": "Fizige Giris,Madde,Hareket,Kuvvet,Enerji,"
                 "Isi Sicaklik,Elektrostatik,Optik",
        "Kimya": "Kimya Bilimi,Atom,Periyodik Sistem,Bilesikler,"
                 "Asit Baz,Mol,Karisimlar",
        "Biyoloji": "Canli Ozellikleri,Hucre,Mitoz,Mayoz,Kalitim,"
                    "Ekosistem",
        "Tarih": "Tarih Bilimi,Ilk Uygarliklar,Islamiyet Oncesi,"
                 "Turk Islam,Osmanli Kurulus,Osmanli Yukselme,"
                 "Inkilap Tarihi,Ataturk Ilkeleri",
        "Cografya": "Doga ve Insan,Harita,Iklim,Yer Sekilleri,Nufus,"
                    "Yerlesme,Turkiye Cografyasi",
        "Felsefe": "Felsefeye Giris,Bilgi Felsefesi,Varlik,Ahlak,"
                   "Sanat,Psikoloji,Sosyoloji,Mantik"},
    "YKS-AYT": {
        "Matematik": "Fonksiyonlar,Polinomlar,2. Derece,Parabol,"
                     "Trigonometri,Logaritma,Diziler,Limit,Turev,"
                     "Integral,Analitik Geometri",
        "Fizik": "Vektorler,Bagil Hareket,Newton,Is Guc,Atislar,"
                 "Momentum,Tork,Elektrik Alan,Manyetizma,Modern Fizik",
        "Kimya": "Modern Atom,Gazlar,Cozeltiler,Tepkimeler,"
                 "Tepkime Hizi,Denge,Elektrokimya,Organik Kimya",
        "Biyoloji": "Sinir Sistemi,Endokrin,Duyu,Destek,Sindirim,"
                    "Dolasim,Solunum,Bosaltim,Ureme,Genetik,Ekoloji",
        "Edebiyat": "Siir Bilgisi,Soz Sanatlari,Halk Edebiyati,Divan,"
                    "Tanzimat,Servet-i Funun,Milli Edebiyat,"
                    "Cumhuriyet",
        "Tarih": "Osmanli Gerileme,Dagilma,1. Dunya Savasi,"
                 "Kurtulus Savasi,Cumhuriyet,2. Dunya Savasi",
        "Cografya": "Ekosistem,Nufus Politikalari,Sehirlesme,Ulasim,"
                    "Turizm,Dogal Afetler"},
    "KPSS": {
        "Matematik": "Temel Kavramlar,Sayilar,Bolunebilme,Rasyonel,"
                     "Uslu Koklu,Denklem,Esitsizlik,Oran Oranti,"
                     "Problemler,Kumeler,Mantik,Olasilik,Geometri",
        "Turkce": "Sozcukte Anlam,Cumlede Anlam,Paragraf,Ses Bilgisi,"
                  "Yazim,Noktalama,Sozcuk Turleri,Cumle Bilgisi,"
                  "Anlatim Bozuklugu,Sozel Mantik",
        "Tarih": "Islamiyet Oncesi,Ilk Turk Islam,Osmanli Kurulus,"
                 "Osmanli Yukselme,Dagilma,Kurtulus Savasi,"
                 "Inkilaplar,Ataturk Ilkeleri,Cagdas Turk",
        "Cografya": "Turkiye Konumu,Yer Sekilleri,Iklim,Topraklar,"
                    "Nufus,Yerlesme,Tarim,Madenler,Sanayi,Turizm",
        "Vatandaslik": "Hukuk Baslangici,Anayasa Tarihi,"
                       "1982 Anayasasi,Temel Haklar,Yasama,Yurutme,"
                       "Yargi,Idare Hukuku",
        "Guncel": "Turkiye Gundem,Dunya Gundem,Spor,Kultur Sanat"},
    "EYT": {
        "Ingilizce": "Tenses,Modals,Passive,Relative Clause,"
                     "Noun Clause,Conditionals,Prepositions,"
                     "Phrasal Verbs,Kelime,Okuma,Dinleme"},
    "UNIVERSITE": {
        "Genel": "Bolum Dersi 1,Bolum Dersi 2,Bolum Dersi 3,"
                 "Genel Kultur,Yabanci Dil"},
}

KONULAR = {s: {d: k.split(",") for d, k in v.items()}
           for s, v in _K.items()}

ROZETLER = [
    ("r1", "Ilk Adim", "Ilk gorevini tamamladin", "gorev", 1),
    ("r2", "Caliskan", "5 gorev tamamladin", "gorev", 5),
    ("r3", "Azimli", "20 gorev tamamladin", "gorev", 20),
    ("r4", "Usta", "50 gorev tamamladin", "gorev", 50),
    ("r5", "3 Gun Seri", "3 gun ust uste", "seri", 3),
    ("r6", "Haftalik Seri", "7 gun ust uste", "seri", 7),
    ("r7", "Aylik Seri", "30 gun ust uste", "seri", 30),
    ("r8", "100 Soru", "Toplam 100 soru", "soru", 100),
    ("r9", "500 Soru", "Toplam 500 soru", "soru", 500),
    ("r10", "2000 Soru", "Toplam 2000 soru", "soru", 2000),
    ("r11", "10 Konu", "10 konu bitirdin", "konu", 10),
    ("r12", "50 Konu", "50 konu bitirdin", "konu", 50),
    ("r13", "Denemeci", "5 deneme cozdun", "deneme", 5),
    ("r14", "Deneme Ustasi", "20 deneme cozdun", "deneme", 20),
    ("r15", "Not Tutan", "10 not aldin", "not", 10),
    ("r16", "Odaklanan", "10 pomodoro", "pomo", 10),
]

DURUM = {0: "Baslamadi", 1: "Calisiyorum", 2: "Bitti"}


def hazirla(v):
    v.setdefault("konular", {})
    v.setdefault("seri", {"son": "", "gun": 0, "rekor": 0})
    v.setdefault("sinav_tarihi", "")
    v.setdefault("gunluk_soru", {})
    v.setdefault("rozetler", [])
    v.setdefault("gunluk_hedef", 50)
    return v


def seri_guncelle(v):
    b = datetime.date.today()
    bs = b.strftime("%d/%m/%Y")
    s = v["seri"]
    if s.get("son") == bs:
        return
    dun = (b - datetime.timedelta(days=1)).strftime("%d/%m/%Y")
    s["gun"] = s.get("gun", 0) + 1 if s.get("son") == dun else 1
    s["son"] = bs
    if s["gun"] > s.get("rekor", 0):
        s["rekor"] = s["gun"]


def sayilar(v):
    gorev = len([1 for g in v.get("plan", {}).values() if g.get("durum")])
    konu = sum(len([1 for x in d.values() if x == 2])
               for d in v.get("konular", {}).values())
    soru = sum(sum(g.values()) for g in v.get("gunluk_soru", {}).values())
    return {"gorev": gorev, "konu": konu, "soru": soru,
            "seri": v["seri"].get("rekor", 0),
            "deneme": len(v.get("denemeler", [])),
            "not": len(v.get("notlar", [])),
            "pomo": len(v.get("pomodoro", []))}


def rozet_kontrol(v):
    s = sayilar(v)
    yeni = []
    for kod, ad, ack, tur, esik in ROZETLER:
        if kod not in v["rozetler"] and s.get(tur, 0) >= esik:
            v["rozetler"].append(kod)
            yeni.append(ad)
    return yeni


def kalan_gun(v):
    if not v.get("sinav_tarihi"):
        return None
    try:
        h = datetime.datetime.strptime(v["sinav_tarihi"],
                                       "%Y-%m-%d").date()
        return (h - datetime.date.today()).days
    except Exception:
        return None


def konu_ozet(v):
    t = b = c = 0
    for d in v.get("konular", {}).values():
        for x in d.values():
            t += 1
            if x == 2:
                b += 1
            elif x == 1:
                c += 1
    return t, b, c


def hafta_grafik(v, renk):
    bugun = datetime.date.today()
    g, d = [], []
    for i in range(6, -1, -1):
        t = (bugun - datetime.timedelta(days=i)).strftime("%d/%m/%Y")
        g.append(t[:5])
        d.append(sum(v["gunluk_soru"].get(t, {}).values()))
    f = go.Figure(go.Bar(x=g, y=d, text=d, textposition="outside",
                         marker=dict(color=renk), width=0.55))
    f.update_layout(showlegend=False)
    return f


def sayfa_konular(v, kaydet, kart, G):
    sinav = v["sinav"]
    liste = KONULAR.get(sinav, KONULAR["YKS-TYT"])
    v["konular"].setdefault(sinav, {})
    kayit = v["konular"][sinav]

    top = sum(len(x) for x in liste.values())
    bit = len([1 for k, x in kayit.items() if x == 2])
    cal = len([1 for x in kayit.values() if x == 1])
    oran = int(bit * 100 / top) if top else 0

    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Toplam Konu", top, sinav)
    with b:
        kart("Bitirilen", str(bit), "%" + str(oran))
    with c:
        kart("Kalan", top - bit, str(cal) + " devam ediyor")
    st.progress(oran / 100)
    st.divider()

    ders = st.selectbox("Ders sec", list(liste.keys()))
    kl = liste[ders]
    st.caption(str(len([1 for k in kl if kayit.get(k) == 2])) +
               " / " + str(len(kl)) + " konu bitti")

    tablo = pd.DataFrame({"Konu": kl,
                          "Durum": [DURUM[kayit.get(k, 0)] for k in kl]})
    yeni = st.data_editor(
        tablo, hide_index=True, key="ke_" + sinav + ders,
        column_config={
            "Konu": st.column_config.TextColumn(disabled=True),
            "Durum": st.column_config.SelectboxColumn(
                options=list(DURUM.values()), required=True)}, **G)

    if st.button("Degisiklikleri Kaydet", type="primary", **G):
        ters = {x: i for i, x in DURUM.items()}
        for i, k in enumerate(kl):
            kayit[k] = ters.get(yeni.iloc[i]["Durum"], 0)
        kaydet(v, True)
        st.success("Kaydedildi.")
        st.rerun()

    st.divider()
    h1, h2 = st.columns(2, gap="medium")
    if h1.button("Bu dersin tumunu bitti yap", **G):
        for k in kl:
            kayit[k] = 2
        kaydet(v, True)
        st.rerun()
    if h2.button("Bu dersi sifirla", **G):
        for k in kl:
            kayit[k] = 0
        kaydet(v, True)
        st.rerun()


def sayfa_soru(v, kaydet, kart, G, renk, ciz):
    bugun = datetime.date.today().strftime("%d/%m/%Y")
    v["gunluk_soru"].setdefault(bugun, {})
    kayit = v["gunluk_soru"][bugun]
    dersler = list(KONULAR.get(v["sinav"], KONULAR["YKS-TYT"]).keys())

    st.subheader("Bugun Cozdugun Sorular")
    yeni = {}
    s1, s2 = st.columns(2, gap="medium")
    for i, d in enumerate(dersler):
        hedef = s1 if i % 2 == 0 else s2
        yeni[d] = hedef.number_input(d, 0, 500, kayit.get(d, 0),
                                     step=5, key="gs_" + d)

    toplam = sum(yeni.values())
    hedef = v.get("gunluk_hedef", 50)
    kart("Bugunku Toplam", str(toplam) + " soru", "Hedef " + str(hedef))
    st.progress(min(toplam / hedef, 1.0) if hedef else 0)

    if st.button("Kaydet", type="primary", **G):
        v["gunluk_soru"][bugun] = yeni
        kaydet(v, True)
        st.success("Kaydedildi.")
        st.rerun()

    st.divider()
    st.subheader("Son 7 Gun")
    st.plotly_chart(ciz(hafta_grafik(v, renk), 330), **G)

    tum = sum(sum(g.values()) for g in v["gunluk_soru"].values())
    gs = len(v["gunluk_soru"]) or 1
    a, b = st.columns(2, gap="medium")
    with a:
        kart("Toplam Soru", tum)
    with b:
        kart("Gunluk Ortalama", round(tum / gs))

    st.divider()
    yh = st.number_input("Gunluk soru hedefin", 10, 500, hedef, step=10)
    if st.button("Hedefi Kaydet", **G):
        v["gunluk_hedef"] = yh
        kaydet(v, True)
        st.rerun()


def sayfa_basari(v, kart, G):
    s = sayilar(v)
    seri = v["seri"]
    a, b, c, d = st.columns(4, gap="medium")
    with a:
        kart("Seri", str(seri.get("gun", 0)) + " gun",
             "Rekor " + str(seri.get("rekor", 0)))
    with b:
        kart("Gorev", s["gorev"])
    with c:
        kart("Soru", s["soru"])
    with d:
        kart("Konu", s["konu"])

    st.divider()
    kart("Kazanilan Rozet", str(len(v["rozetler"])) + " / " +
         str(len(ROZETLER)))
    st.write("")
    for kod, ad, ack, tur, esik in ROZETLER:
        mev = s.get(tur, 0)
        if kod in v["rozetler"]:
            st.success(ad + "  -  " + ack)
        else:
            st.caption(ad + "  -  " + ack + "   (" + str(mev) + "/" +
                       str(esik) + ")")
            st.progress(min(mev / esik, 1.0) if esik else 0)