# -*- coding: utf-8 -*-
import datetime, time
import plotly.graph_objects as go
import streamlit as st
import gemini

TYT_K = {"Turkce": (40, 3.3), "Sosyal": (20, 3.4),
         "Matematik": (40, 3.3), "Fen": (20, 3.4)}

AYT_K = {
    "Sayisal": {"Matematik": (40, 3.0), "Fizik": (14, 2.85),
                "Kimya": (13, 3.07), "Biyoloji": (13, 3.07)},
    "Esit Agirlik": {"Matematik": (40, 3.0), "Edebiyat": (24, 3.0),
                     "Tarih-1": (10, 2.8), "Cografya-1": (6, 3.33)},
    "Sozel": {"Edebiyat": (24, 3.0), "Tarih-1": (10, 2.8),
              "Cografya-1": (6, 3.33), "Tarih-2": (11, 2.91),
              "Cografya-2": (11, 2.91), "Felsefe": (12, 3.0)}}

SIRA = [(520, 100), (500, 600), (480, 2500), (460, 7000),
        (440, 16000), (420, 32000), (400, 55000), (380, 90000),
        (350, 160000), (320, 280000), (300, 400000),
        (250, 750000), (200, 1300000)]

SURE = {"TYT": 165, "AYT": 180, "YDT": 120, "KPSS": 130}
MOD = {5: "Cok iyi", 4: "Iyi", 3: "Normal", 2: "Kotu", 1: "Cok kotu"}
LISTE = ["Kimlik belgesi", "Sinav giris belgesi", "Seffaf siselik su",
         "Kursun kalem ve silgi", "Kalemtiras", "Analog saat",
         "Hafif atistirmalik", "Erken yatmak", "Sinav yerini gormek",
         "Alarm kurmak"]


def hazirla(v):
    v.setdefault("gunluk_durum", {})
    v.setdefault("obp", 350)
    v.setdefault("alan", "Sayisal")
    v.setdefault("sinav_listesi", [])
    return v


def _bg():
    return datetime.date.today().strftime("%d/%m/%Y")


def _yazi_akisi(metin):
    """Metni ekrana daktilo efektiyle akıtır."""
    for kelime in metin.split(" "):
        yield kelime + " "
        time.sleep(0.015)


def _ai_cevap(beyin, prompt, rol="analist", uzunluk=380):
    """Ollama varsa Ollama'yı, yoksa Gemini Flash'ı kullanarak yanıt döndürür."""
    try:
        if hasattr(beyin, "ozet_bilgi"):
            b_info = beyin.ozet_bilgi()
            if b_info.get("calisiyor") and b_info.get("hazir"):
                return beyin.akan(prompt, rol, uzunluk)
    except Exception:
        pass

    if gemini.gemini_hazir_mi():
        sistem = f"Sen Süper Hoca'sın. Uzman bir sınav koçu ve rehberlik danışmanısın. Rolün: {rol}. Öğrenciye samimi, motive edici ve yapıcı tavsiyeler ver."
        yanit = gemini.gemini_sor(prompt, sistem)
        return _yazi_akisi(yanit)

    def _bos():
        yield "Yapay zeka servisine ulaşılamadı."
    return _bos()


def tyt_puan(n):
    h = sum(min(n.get(d, 0), s) * k for d, (s, k) in TYT_K.items())
    return round(100 + h, 1), round(h, 1)


def ayt_ham(n, alan):
    t = AYT_K.get(alan, AYT_K["Sayisal"])
    return round(sum(min(n.get(d, 0), s) * k
                     for d, (s, k) in t.items()), 1)


def yks_puan(th, ah, obp):
    return round(100 + (th * 0.4 + ah * 0.6) * 1.32 + obp * 0.12, 1)


def siralama(p):
    if p >= SIRA[0][0]:
        return SIRA[0][1]
    for i in range(len(SIRA) - 1):
        u, us = SIRA[i]
        a, als = SIRA[i + 1]
        if a <= p <= u:
            o = (p - a) / (u - a)
            return int(als - o * (als - us))
    return SIRA[-1][1]


def sayfa_puan(v, kaydet, kart, G, beyin):
    dn = v.get("denemeler", [])
    if dn and st.button("Son denememden doldur", **G):
        st.session_state.pn = dn[-1]["netler"]
        st.rerun()
    onceki = st.session_state.get("pn", {})

    st.subheader("TYT Netleri")
    tyt = {}
    s1, s2 = st.columns(2, gap="medium")
    for i, (d, (mx, k)) in enumerate(TYT_K.items()):
        h = s1 if i % 2 == 0 else s2
        tyt[d] = h.number_input(d + " (max " + str(mx) + ")", 0.0,
                                float(mx), float(onceki.get(d, 0)),
                                step=0.5, key="tp_" + d)
    tp, th = tyt_puan(tyt)
    tn = round(sum(tyt.values()), 2)

    st.divider()
    al = list(AYT_K.keys())
    alan = st.selectbox("Alan", al,
                        index=al.index(v["alan"])
                        if v["alan"] in al else 0)
    st.subheader("AYT Netleri")
    ayt = {}
    s1, s2 = st.columns(2, gap="medium")
    for i, (d, (mx, k)) in enumerate(AYT_K[alan].items()):
        h = s1 if i % 2 == 0 else s2
        ayt[d] = h.number_input(d + " (max " + str(mx) + ")", 0.0,
                                float(mx), 0.0, step=0.5,
                                key="ap_" + d)
    ah = ayt_ham(ayt, alan)
    an = round(sum(ayt.values()), 2)

    st.divider()
    obp = st.slider("Okul basari puani", 150, 500, v["obp"], step=5)
    if obp != v["obp"] or alan != v["alan"]:
        v["obp"] = obp
        v["alan"] = alan
        kaydet(v, True)

    yp = yks_puan(th, ah, obp)
    sr = siralama(yp)

    st.divider()
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("TYT Net", tn)
        kart("TYT Puan", tp)
    with b:
        kart("AYT Net", an)
        kart("AYT Ham", ah, alan)
    with c:
        kart("Yerlestirme Puani", yp)
        kart("Tahmini Siralama", format(sr, ",").replace(",", "."))

    st.caption("Bu hesaplama yaklasiktir.")

    hp = v.get("hedef_puan", 0)
    if hp:
        st.progress(min(yp / hp, 1.0))
        f = round(hp - yp, 1)
        if f > 0:
            st.info("Hedef puanina " + str(f) + " puan kaldi.")
        else:
            st.success("Hedef puanini gectin.")

    st.divider()
    if st.button("AI puanimi yorumlasin", type="primary", **G):
        with st.spinner("Puan ve sıralama analizi yapılıyor..."):
            m = (v["sinav"] + " ogrencisi. TYT net " + str(tn) +
                 ", AYT net " + str(an) + ", alan " + alan + ", puan " +
                 str(yp) + ", siralama " + str(sr) +
                 ". Bu netlere ve siralamaya gore hangi derse yuklenmeli? 4 maddede strateji yaz.")
            st.write_stream(_ai_cevap(beyin, m, "analist", 380))


def sayfa_durum(v, kaydet, kart, G, beyin, ciz, renk):
    bugun = _bg()
    mv = v["gunluk_durum"].get(bugun, {})

    st.subheader("Bugun Nasilsin")
    a, b = st.columns(2, gap="medium")
    mod = a.select_slider("Ruh hali", [1, 2, 3, 4, 5],
                          mv.get("mod", 3),
                          format_func=lambda x: MOD[x])
    enerji = b.select_slider("Enerji", [1, 2, 3, 4, 5],
                             mv.get("enerji", 3),
                             format_func=lambda x: MOD[x])
    uyku = st.slider("Kac saat uyudun", 0.0, 12.0,
                     float(mv.get("uyku", 7)), step=0.5)
    nt = st.text_input("Kisa not", mv.get("not", ""))

    if st.button("Kaydet", type="primary", **G):
        v["gunluk_durum"][bugun] = {"mod": mod, "enerji": enerji,
                                    "uyku": uyku, "not": nt.strip()}
        kaydet(v, True)
        st.success("Kaydedildi.")
        st.rerun()

    gd = v["gunluk_durum"]
    if not gd:
        st.info("Henuz kayit yok.")
        return

    st.divider()
    bg = datetime.date.today()
    gun, md, en, uy = [], [], [], []
    for i in range(13, -1, -1):
        t = (bg - datetime.timedelta(days=i)).strftime("%d/%m/%Y")
        if t in gd:
            gun.append(t[:5])
            md.append(gd[t].get("mod", 3))
            en.append(gd[t].get("enerji", 3))
            uy.append(gd[t].get("uyku", 0))

    om = round(sum(md) / len(md), 1) if md else 0
    ou = round(sum(uy) / len(uy), 1) if uy else 0
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Kayit Sayisi", len(gd))
    with b:
        kart("Ortalama Mod", om, MOD.get(round(om), ""))
    with c:
        kart("Ortalama Uyku", str(ou) + " saat")

    if len(gun) >= 2:
        st.subheader("Mod ve Enerji")
        f = go.Figure()
        f.add_trace(go.Scatter(x=gun, y=md, name="Mod",
                               mode="lines+markers",
                               line=dict(color=renk, width=3,
                                         shape="spline")))
        f.add_trace(go.Scatter(x=gun, y=en, name="Enerji",
                               mode="lines+markers",
                               line=dict(color="#FFD166", width=3,
                                         shape="spline")))
        st.plotly_chart(ciz(f, 310), **G)

        st.subheader("Uyku Saatleri")
        f2 = go.Figure(go.Bar(x=gun, y=uy, text=uy,
                              textposition="outside",
                              marker=dict(color=renk), width=0.55))
        f2.add_hline(y=7, line_dash="dash", line_color="#4ADE80")
        f2.update_layout(showlegend=False)
        st.plotly_chart(ciz(f2, 310), **G)

    st.divider()
    if st.button("AI durumumu yorumlasin", type="primary", **G):
        with st.spinner("Süper Hoca gününü ve enerjini değerlendiriyor..."):
            bs = sum(v.get("gunluk_soru", {}).get(bugun, {}).values())
            m = ("Ogrencinin ortalama ruh hali " + str(om) + "/5, "
                 "ortalama uykusu " + str(ou) + " saat. Bugun " +
                 str(bs) + " soru cozdu. Bu ogrenciye sicak, icten bir koctuk tavsiyesi ver ve 3 pratik oneri sun.")
            st.write_stream(_ai_cevap(beyin, m, "motivator", 300))

    with st.expander("Gecmis Kayitlar"):
        sat = []
        for t in sorted(gd.keys(), reverse=True)[:20]:
            x = gd[t]
            sat.append({"Tarih": t, "Mod": MOD.get(x.get("mod", 3), ""),
                        "Enerji": MOD.get(x.get("enerji", 3), ""),
                        "Uyku": x.get("uyku", 0),
                        "Not": x.get("not", "")})
        st.dataframe(sat, hide_index=True, **G)


def sayfa_sinav_modu(v, kaydet, kart, G, efekt=None,
                     panel="#171C28", renk="#A8BCFF"):
    if "sm_bitis" not in st.session_state:
        st.session_state.sm_bitis = None
        st.session_state.sm_tur = ""

    if st.session_state.sm_bitis is None:
        tur = st.selectbox("Sinav turu", list(SURE.keys()))
        st.caption("Sure: " + str(SURE[tur]) + " dakika")
        if st.button("Sinavi Baslat", type="primary", **G):
            st.session_state.sm_bitis = (
                datetime.datetime.now() +
                datetime.timedelta(minutes=SURE[tur]))
            st.session_state.sm_tur = tur
            st.rerun()
        if efekt:
            efekt.sayac(0, panel, renk, "Baslatilmadi")
    else:
        kl = int((st.session_state.sm_bitis -
                  datetime.datetime.now()).total_seconds())
        if efekt:
            efekt.sayac(max(kl, 0), panel, renk,
                        st.session_state.sm_tur + " sinavi")
        if kl <= 0:
            st.error("Sure doldu. Kalemleri birak.")
        elif kl <= 900:
            st.warning("Son 15 dakika. Optik formu kontrol et.")
        if st.button("Sinavi Bitir", **G):
            st.session_state.sm_bitis = None
            st.rerun()

    st.divider()
    st.subheader("Sinav Gunu Listesi")
    for i, x in enumerate(LISTE):
        isaretli = x in v["sinav_listesi"]
        yeni = st.checkbox(x, isaretli, key="sl" + str(i))
        if yeni != isaretli:
            if yeni:
                v["sinav_listesi"].append(x)
            else:
                v["sinav_listesi"] = [y for y in v["sinav_listesi"]
                                      if y != x]
            kaydet(v, True)
            st.rerun()

    tamam = len(v["sinav_listesi"])
    kart("Hazirlik", str(tamam) + " / " + str(len(LISTE)))
    st.progress(tamam / len(LISTE))