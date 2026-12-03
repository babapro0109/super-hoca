# -*- coding: utf-8 -*-
import datetime
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import kocluk, analiz, hiz


def goster(s, C):
    if s == "Ana Sayfa":
        _ana(C)
    elif s == "Program":
        _program(C)
    elif s == "Bugun":
        _bugun(C)
    elif s == "Notlar":
        _notlar(C)
    elif s == "Net Takibi":
        _net(C)
    elif s == "Pomodoro":
        _pomo(C)


def _ana(C):
    v, kart, G = C["veri"], C["kart"], C["G"]
    h = datetime.datetime.now().hour
    s = "Gunaydin" if h < 12 else ("Iyi gunler" if h < 18
                                   else "Iyi aksamlar")
    if v["isim"]:
        s += ", " + v["isim"]
    st.markdown("<div class='kutu'><span class='k1'>" + s + "</span>" +
                C["SOZ"][datetime.date.today().day % len(C["SOZ"])] +
                "</div>", unsafe_allow_html=True)
    if st.session_state.get("YENI"):
        C["efekt"].rozet_patlama(st.session_state.YENI)
        st.session_state.YENI = []

    kt, kb, kc = hiz.onbellek("konu", kocluk.konu_ozet, v)
    bs = sum(v["gunluk_soru"].get(C["BUGUN"], {}).values())
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Sinava Kalan", str(C["KALAN"]) + " gun"
             if C["KALAN"] is not None else "Belirlenmedi",
             v["sinav_tarihi"] or "Ayarlardan gir")
        kart("Program", str(C["bitti"]) + " / " + str(C["tum"]),
             "%" + str(C["yuzde"]) + " tamamlandi")
    with b:
        kart("Seri", str(v["seri"]["gun"]) + " gun",
             "Rekor " + str(v["seri"]["rekor"]) + " gun")
        kart("Bugunku Soru", str(bs) + " / " + str(v["gunluk_hedef"]))
    with c:
        kart("Bitirilen Konu", str(kb), str(kc) + " devam ediyor")
        if v["hedef_bolum"]:
            kart("Hedefim", v["hedef_bolum"],
                 str(v["hedef_puan"]) + " puan")
        else:
            kart("Rozet", str(len(v["rozetler"])) + " / " +
                 str(len(kocluk.ROZETLER)))
    st.progress(C["yuzde"] / 100)

    tk = hiz.onbellek("tekrar", analiz.bugun_tekrar, v)
    if tk:
        st.warning("Bugun " + str(len(tk)) + " konu tekrar edilmeli.")
    st.divider()

    sol, sag = st.columns(2, gap="large")
    with sol:
        st.subheader("Bugunun Plani")
        if C["BUGUN"] in v["plan"]:
            g = v["plan"][C["BUGUN"]]
            kart(g["konu"], str(g["soru"]) + " soru", g["tekrar"])
        else:
            st.info("Bugun icin plan yok.")
        st.subheader("Son Notlarin")
        if v["notlar"]:
            for n in v["notlar"][-3:][::-1]:
                kart(n["kategori"], n["baslik"], n["tarih"])
        else:
            st.caption("Henuz not yok.")
    with sag:
        st.subheader("Net Gelisimin")
        dn = v["denemeler"]
        if len(dn) >= 2:
            st.plotly_chart(C["ciz"](C["cizgi"](
                [x["ad"] for x in dn],
                [x["toplam"] for x in dn]), 280), **G)
        else:
            st.info("En az 2 deneme gerekli.")
        st.subheader("Son Hareketler")
        for k in v["log"][-4:][::-1]:
            st.write(k["tarih"][:10] + "   " + k["islem"])


def _program(C):
    v, G = C["veri"], C["G"]
    sv = st.selectbox("Sinav turu", C["SINAVLAR"])
    sa = st.slider("Gunluk calisma saati", 1, 12, 4)
    gn = st.slider("Kac gunluk", 3, 60, 7)
    tv = st.checkbox("Tavsiye al", value=True)
    if st.button("Programi Olustur", type="primary", **G):
        kl = []
        for x in kocluk.KONULAR[sv].values():
            kl.extend(x)
        v.update({"sinav": sv, "saat": sa, "plan": {}})
        bg = datetime.date.today()
        for i in range(gn):
            t = (bg + datetime.timedelta(days=i)).strftime("%d/%m/%Y")
            v["plan"][t] = {"konu": kl[i % len(kl)],
                            "soru": 20 + sa * 5,
                            "tekrar": "Dunku konuyu 15 dk tekrar et",
                            "durum": False}
        C["log"](v, str(gn) + " gunluk program olusturuldu")
        C["kaydet"](v, True)
        hiz.temizle()
        st.success("Programin hazir.")
        st.balloons()
        st.dataframe([{"Tarih": t, "Konu": g["konu"],
                       "Soru": g["soru"]}
                      for t, g in v["plan"].items()],
                     hide_index=True, **G)
        if tv and C["AI"]:
            st.write_stream(C["beyin"].program_tavsiye(sv, sa, gn))


def _bugun(C):
    v, kart, G, B = C["veri"], C["kart"], C["G"], C["BUGUN"]
    plan = v["plan"]
    if B not in plan:
        st.warning("Bugun icin plan yok.")
    else:
        g = plan[B]
        a, b = st.columns(2, gap="medium")
        with a:
            kart("Konu", g["konu"])
            kart("Soru Hedefi", str(g["soru"]) + " soru")
        with b:
            kart("Tekrar", g["tekrar"])
            kart("Durum", "Tamamlandi" if g["durum"] else "Bekliyor")
        if st.button("Bu konu icin ipucu al", **G):
            st.write_stream(C["beyin"].ipucu(v["sinav"], g["konu"]))
        if g["durum"]:
            st.success("Bugunu tamamladin.")
        elif st.button("Tamamladim", type="primary", **G):
            v["plan"][B]["durum"] = True
            C["log"](v, "Gorev tamamlandi: " + g["konu"])
            C["kaydet"](v, True)
            hiz.temizle()
            st.balloons()
            st.rerun()
    st.divider()
    if plan:
        st.dataframe([{"Durum": "Tamam" if g["durum"] else
                       ("Bugun" if t == B else "-"),
                       "Tarih": t, "Konu": g["konu"]}
                      for t, g in plan.items()], hide_index=True, **G)


def _notlar(C):
    v, G, by = C["veri"], C["G"], C["beyin"]
    with st.expander("Yeni Not Ekle", expanded=not v["notlar"]):
        a, b = st.columns(2, gap="medium")
        bl = a.text_input("Baslik")
        kt = b.selectbox("Kategori", C["KATEGORI"])
        ic = st.text_area("Icerik", height=160)
        if st.button("Notu Kaydet", type="primary", **G):
            if bl.strip() and ic.strip():
                z = datetime.datetime.now()
                v["notlar"].append({"id": int(z.timestamp() * 1000),
                                    "baslik": bl.strip(),
                                    "icerik": ic.strip(),
                                    "kategori": kt,
                                    "tarih": z.strftime("%d/%m/%Y")})
                C["log"](v, "Not eklendi: " + bl.strip())
                C["kaydet"](v, True)
                st.rerun()
            else:
                st.error("Baslik ve icerik bos olamaz.")
    if not v["notlar"]:
        st.info("Henuz notun yok.")
        return
    ar = st.text_input("Notlarda ara")
    for n in v["notlar"][::-1]:
        if ar and ar.lower() not in (n["baslik"] +
                                     n["icerik"]).lower():
            continue
        with st.expander(n["baslik"] + "   |   " + n["kategori"]):
            st.markdown(n["icerik"])
            k = str(n["id"])
            c1, c2, c3 = st.columns(3, gap="small")
            if c1.button("Ozetle", key="o" + k, **G):
                st.write_stream(by.ozetle(n["icerik"]))
            if c2.button("Soru Uret", key="s" + k, **G):
                st.write_stream(by.nottan_soru(n["icerik"]))
            if c3.button("Sil", key="x" + k, **G):
                v["notlar"] = [y for y in v["notlar"]
                               if y["id"] != n["id"]]
                C["kaydet"](v, True)
                st.rerun()


def _net(C):
    v, kart, G = C["veri"], C["kart"], C["G"]
    dl = C["DERS"][v["sinav"]]
    dn = v["denemeler"]
    with st.expander("Yeni Deneme Ekle", expanded=not dn):
        ad = st.text_input("Deneme adi", "Deneme " + str(len(dn) + 1))
        net = {}
        for d in dl:
            st.write("**" + d + "**")
            a, b = st.columns(2, gap="medium")
            dg = a.number_input("Dogru", 0, 150, 0, key="d" + d)
            yn = b.number_input("Yanlis", 0, 150, 0, key="y" + d)
            net[d] = round(dg - yn / 4, 2)
            st.caption("Net: " + str(net[d]))
        tn = round(sum(net.values()), 2)
        kart("Toplam Net", tn)
        if st.button("Denemeyi Kaydet", type="primary", **G):
            dn.append({"ad": ad, "tarih": C["BUGUN"], "netler": net,
                       "toplam": tn})
            C["log"](v, "Deneme eklendi: " + ad)
            C["kaydet"](v, True)
            hiz.temizle()
            st.balloons()
            st.rerun()
    if not dn:
        st.info("Henuz deneme girmedin.")
        return

    son, ilk = dn[-1], dn[0]
    ort = round(sum(x["toplam"] for x in dn) / len(dn), 2)
    a, b, c, d = st.columns(4, gap="medium")
    with a:
        kart("Deneme", len(dn))
    with b:
        kart("Son Net", son["toplam"], "Fark " +
             str(round(son["toplam"] - ilk["toplam"], 2)))
    with c:
        kart("En Iyi", max(x["toplam"] for x in dn))
    with d:
        kart("Ortalama", ort)
    if v["hedef"] > 0:
        kl = round(v["hedef"] - son["toplam"], 2)
        if kl > 0:
            st.info("Hedefe " + str(kl) + " net kaldi.")
            st.progress(min(son["toplam"] / v["hedef"], 1.0))
        else:
            st.success("Hedefini gectin.")

    sat = []
    for x in dn:
        r = {"Deneme": x["ad"]}
        r.update(x["netler"])
        r["Toplam"] = x["toplam"]
        sat.append(r)
    tb = pd.DataFrame(sat).set_index("Deneme")
    adlar = [x["ad"] for x in dn]

    st.subheader("Toplam Net Gelisimin")
    f1 = C["cizgi"](adlar, [x["toplam"] for x in dn])
    f1.add_hline(y=ort, line_dash="dot", line_color="#6B7280")
    if v["hedef"] > 0:
        f1.add_hline(y=v["hedef"], line_dash="dash",
                     line_color=C["ACIK"])
    st.plotly_chart(C["ciz"](f1, 390), **G)

    st.subheader("Ders Bazli Gelisim")
    f2 = go.Figure()
    for i, d in enumerate(dl):
        if d in tb.columns:
            f2.add_trace(go.Scatter(
                x=adlar, y=tb[d].tolist(), name=d,
                mode="lines+markers", marker=dict(size=9),
                line=dict(color=C["PALET"][i % len(C["PALET"])],
                          width=3, shape="spline")))
    st.plotly_chart(C["ciz"](f2, 390), **G)

    st.subheader("Son Deneme")
    st.plotly_chart(C["ciz"](C["sutun"](list(son["netler"].keys()),
                                        list(son["netler"].values())),
                             370), **G)
    st.dataframe(tb, **G)

    if st.button("Netlerimi Analiz Et", type="primary", **G):
        oz = " ".join(x["ad"] + ": " + str(x["netler"])
                      for x in dn[-3:])
        st.write_stream(C["beyin"].net_analiz(v["sinav"], oz))


def _pomo(C):
    v, kart, G = C["veri"], C["kart"], C["G"]
    if "bitis" not in st.session_state:
        st.session_state.bitis = None
        st.session_state.tur = ""
    a, b, c = st.columns(3, gap="medium")
    cs = a.number_input("Calisma dakika", 5, 90, 25)
    ms = b.number_input("Mola dakika", 1, 30, 5)
    dr = c.text_input("Ders", "Matematik")
    k1, k2, k3 = st.columns(3, gap="medium")
    if k1.button("Basla", type="primary", **G):
        st.session_state.bitis = datetime.datetime.now() + \
            datetime.timedelta(minutes=int(cs))
        st.session_state.tur = "Calisma"
        st.rerun()
    if k2.button("Mola", **G):
        st.session_state.bitis = datetime.datetime.now() + \
            datetime.timedelta(minutes=int(ms))
        st.session_state.tur = "Mola"
        st.rerun()
    if k3.button("Durdur", **G):
        st.session_state.bitis = None
        st.rerun()

    if st.session_state.bitis is None:
        C["efekt"].sayac(0, C["PANEL"], C["ACIK"], "Baslatilmadi")
    else:
        kl = int((st.session_state.bitis -
                  datetime.datetime.now()).total_seconds())
        C["efekt"].sayac(max(kl, 0), C["PANEL"], C["ACIK"],
                         st.session_state.tur + "   " + dr)
        if kl <= 0:
            st.success("Sure doldu.")
        if st.session_state.tur == "Calisma":
            if st.button("Bu seansi kaydet", type="primary", **G):
                v["pomodoro"].append({"tarih": C["BUGUN"], "ders": dr,
                                      "dakika": int(cs)})
                C["log"](v, "Pomodoro: " + dr)
                C["kaydet"](v, True)
                hiz.temizle()
                st.session_state.bitis = None
                st.rerun()

    st.divider()
    pm = v["pomodoro"]
    if not pm:
        st.info("Henuz kayitli seans yok.")
        return
    td = sum(x["dakika"] for x in pm)
    bd = sum(x["dakika"] for x in pm if x["tarih"] == C["BUGUN"])
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Toplam Seans", len(pm))
    with b:
        kart("Toplam Sure", str(round(td / 60, 1)) + " saat")
    with c:
        kart("Bugun", str(bd) + " dakika")
    dt = {}
    for x in pm:
        dt[x["ders"]] = dt.get(x["ders"], 0) + x["dakika"]
    st.plotly_chart(C["ciz"](C["sutun"](list(dt.keys()),
                                        list(dt.values())), 340), **G)