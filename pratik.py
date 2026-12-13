# -*- coding: utf-8 -*-
import re, random, datetime, time
import plotly.graph_objects as go
import streamlit as st
from kocluk import KONULAR
import gemini

HEDEFLER = {"Tip": 500, "Dis Hekimligi": 480, "Hukuk": 460,
            "Bilgisayar Muh": 450, "Elektrik Muh": 430,
            "Makine Muh": 410, "Endustri Muh": 400, "Psikoloji": 400,
            "Ogretmenlik": 350, "Isletme": 330, "Hemsirelik": 320,
            "Diger": 300}


def hazirla(v):
    v.setdefault("kartlar", [])
    v.setdefault("quiz_gecmis", [])
    v.setdefault("hedef_bolum", "")
    v.setdefault("hedef_puan", 0)
    return v


def _bg():
    return datetime.date.today().strftime("%d/%m/%Y")


def _yazi_akisi(metin):
    """Metni ekrana daktilo efektiyle akıtır."""
    for kelime in metin.split(" "):
        yield kelime + " "
        time.sleep(0.015)


def _ai_sor(beyin, prompt, rol="ogretmen", uzunluk=400):
    """Düz metin yanıtı almak için (Quiz soruları ve kartlar üretirken kullanılır)."""
    try:
        if hasattr(beyin, "ozet_bilgi"):
            b_info = beyin.ozet_bilgi()
            if b_info.get("calisiyor") and b_info.get("hazir"):
                return beyin.sor(prompt, rol, uzunluk)
    except Exception:
        pass

    if gemini.gemini_hazir_mi():
        sistem = f"Sen Süper Hoca'sın. Uzman bir {rol}sin. Sorulan sınav içeriğini hatasız ve kurallara tam uyarak hazırla."
        return gemini.gemini_sor(prompt, sistem)
    return ""


def _ai_cevap(beyin, prompt, rol="ogretmen", uzunluk=400):
    """Ekrana akış (stream) olarak yazdırmak için kullanılır."""
    try:
        if hasattr(beyin, "ozet_bilgi"):
            b_info = beyin.ozet_bilgi()
            if b_info.get("calisiyor") and b_info.get("hazir"):
                return beyin.akan(prompt, rol, uzunluk)
    except Exception:
        pass

    if gemini.gemini_hazir_mi():
        sistem = f"Sen Süper Hoca'sın. Uzman bir {rol}sin."
        yanit = gemini.gemini_sor(prompt, sistem)
        return _yazi_akisi(yanit)

    def _bos():
        yield "Yapay zeka servisine ulaşılamadı."

    return _bos()


def soru_ayikla(metin):
    b = re.split(r"CEVAP\s*ANAHTARI", metin, flags=re.I)
    govde = b[0]
    anahtar = b[1] if len(b) > 1 else ""
    cv = {}
    for m in re.finditer(r"(\d+)\s*[\).\-:]*\s*([A-E])\b", anahtar):
        cv[int(m.group(1))] = m.group(2).upper()
    sorular = []
    for p in re.split(r"\n\s*(?=\d+\s*[\).])", govde):
        p = p.strip()
        if len(p) < 15:
            continue
        m = re.match(r"(\d+)", p)
        if not m:
            continue
        no = int(m.group(1))
        if cv.get(no):
            sorular.append({"no": no, "metin": p, "cevap": cv[no]})
    return sorular


def _dersler(v):
    return list(KONULAR.get(v["sinav"], KONULAR["YKS-TYT"]).keys())


def _cizgi(x, y, renk, bas=""):
    f = go.Figure(go.Scatter(x=x, y=y, mode="lines+markers",
                             line=dict(color=renk, width=4,
                                       shape="spline"),
                             marker=dict(size=10, color=renk),
                             fill="tozeroy",
                             fillcolor="rgba(255,255,255,0.05)"))
    f.update_layout(showlegend=False, yaxis_title=bas)
    return f


def sayfa_quiz(v, kaydet, kart, G, beyin, ciz, renk):
    if "quiz" not in st.session_state:
        st.session_state.quiz = None
        st.session_state.cevaplar = {}
        st.session_state.bitti = False

    if st.session_state.quiz is None:
        a, b = st.columns(2, gap="medium")
        d = a.selectbox("Ders", _dersler(v))
        kl = KONULAR.get(v["sinav"], {}).get(d, ["Genel"])
        k = b.selectbox("Konu", kl)
        ad = st.slider("Kac soru", 3, 8, 5)
        zr = st.select_slider("Zorluk", ["Kolay", "Orta", "Zor"], "Orta")

        if st.button("Quiz Baslat", type="primary", **G):
            with st.spinner("Sorular Süper Hoca tarafından hazırlanıyor..."):
                prompt = (
                        v["sinav"] + " seviyesinde " + k + " konusundan " +
                        str(ad) + " adet " + zr.lower() + " çoktan seçmeli soru yaz. "
                                                          "Her sorunun A, B, C, D, E şıkları olsun. "
                                                          "En altta mutlaka 'CEVAP ANAHTARI' başlığı altında 1) A 2) C şeklinde cevapları ver."
                )
                m = _ai_sor(beyin, prompt, "soru", ad * 180)

            s = soru_ayikla(m)
            if len(s) < 2:
                st.error("Sorular düzgün oluşturulamadı, lütfen tekrar deneyin.")
            else:
                st.session_state.quiz = {"konu": k, "ders": d,
                                         "sorular": s}
                st.session_state.cevaplar = {}
                st.session_state.bitti = False
                st.rerun()

        st.divider()
        g = v.get("quiz_gecmis", [])
        tp = sum(x["toplam"] for x in g)
        dg = sum(x["dogru"] for x in g)
        a, b, c = st.columns(3, gap="medium")
        with a:
            kart("Cozulen Quiz", len(g))
        with b:
            kart("Toplam Soru", tp)
        with c:
            kart("Basari", "%" + str(round(dg * 100 / tp) if tp else 0))
        if len(g) >= 2:
            st.subheader("Basari Grafigi")
            x = [str(i + 1) for i in range(len(g))]
            y = [round(q["dogru"] * 100 / q["toplam"]) for q in g]
            st.plotly_chart(ciz(_cizgi(x, y, renk, "Basari %"), 310),
                            **G)
        return

    q = st.session_state.quiz
    st.subheader(q["ders"] + " - " + q["konu"])

    if not st.session_state.bitti:
        for i, s in enumerate(q["sorular"]):
            st.markdown(s["metin"])
            st.session_state.cevaplar[i] = st.radio(
                "Cevabin", ["A", "B", "C", "D", "E"], index=None,
                horizontal=True, key="qc" + str(i))
            st.divider()
        if st.button("Quizi Bitir", type="primary", **G):
            st.session_state.bitti = True
            dg = len([1 for i, s in enumerate(q["sorular"])
                      if st.session_state.cevaplar.get(i) == s["cevap"]])
            v["quiz_gecmis"].append({"tarih": _bg(), "konu": q["konu"],
                                     "ders": q["ders"],
                                     "toplam": len(q["sorular"]),
                                     "dogru": dg})
            kaydet(v, True)
            st.rerun()
    else:
        dg = 0
        for i, s in enumerate(q["sorular"]):
            bn = st.session_state.cevaplar.get(i)
            if bn == s["cevap"]:
                dg += 1
                st.success("Soru " + str(s["no"]) + ": Dogru (" +
                           s["cevap"] + ")")
            else:
                st.error("Soru " + str(s["no"]) + ": Yanlis. Senin: " +
                         str(bn) + "   Dogru: " + s["cevap"])
        tp = len(q["sorular"])
        o = round(dg * 100 / tp)
        kart("Sonuc", str(dg) + " / " + str(tp), "%" + str(o))
        st.progress(o / 100)
        if o >= 80:
            st.success("Harika is cikardin.")
            st.balloons()
        elif o >= 50:
            st.info("Fena degil, biraz daha calis.")
        else:
            st.warning("Bu konuyu tekrar etmelisin.")
        st.divider()
        c1, c2 = st.columns(2, gap="medium")
        if c1.button("Yeni Quiz", type="primary", **G):
            st.session_state.quiz = None
            st.rerun()
        if c2.button("Bu konuyu anlat", **G):
            with st.spinner("Konu anlatımı hazırlanıyor..."):
                prompt = (v["sinav"] + " sinavinda " + q["konu"] +
                          " konusunu anlat, 3 onemli ipucu ver.")
                st.write_stream(_ai_cevap(beyin, prompt, "ogretmen", 350))


def sayfa_kart(v, kaydet, kart, G, beyin):
    if "ks" not in st.session_state:
        st.session_state.ks = 0
        st.session_state.ka = False

    with st.expander("Yeni Kart Ekle", expanded=not v["kartlar"]):
        a, b = st.columns(2, gap="medium")
        d = a.selectbox("Ders", _dersler(v), key="kd")
        on = b.text_input("On yuz")
        ar = st.text_area("Arka yuz", height=85)
        if st.button("Karti Kaydet", type="primary", **G):
            if on.strip() and ar.strip():
                v["kartlar"].append({
                    "id": int(datetime.datetime.now().timestamp() * 1000),
                    "ders": d, "on": on.strip(), "arka": ar.strip(),
                    "dogru": 0, "yanlis": 0})
                kaydet(v, True)
                st.rerun()
            else:
                st.error("Iki yuz de dolu olmali.")

    with st.expander("AI ile Toplu Kart Uret"):
        a, b = st.columns(2, gap="medium")
        kd = a.selectbox("Ders", _dersler(v), key="akd")
        kl = KONULAR.get(v["sinav"], {}).get(kd, ["Genel"])
        kk = b.selectbox("Konu", kl, key="akk")
        if st.button("5 Kart Uret", **G):
            with st.spinner("Çalışma kartları Süper Hoca tarafından hazırlanıyor..."):
                prompt = (v["sinav"] + " icin " + kk +
                          " konusundan 5 ezber karti yaz. "
                          "Her satir mutlaka 'soru = cevap' formatinda olsun.")
                m = _ai_sor(beyin, prompt, "ogretmen", 350)
            n = 0
            for s in m.split("\n"):
                if "=" in s and len(s) > 8:
                    p = s.split("=", 1)
                    v["kartlar"].append({
                        "id": int(datetime.datetime.now()
                                  .timestamp() * 1000) + n,
                        "ders": kd, "on": p[0].strip(" -*0123456789."),
                        "arka": p[1].strip(), "dogru": 0, "yanlis": 0})
                    n += 1
            kaydet(v, True)
            st.success(str(n) + " kart eklendi.")
            st.rerun()

    st.divider()
    k = v["kartlar"]
    if not k:
        st.info("Henuz kartin yok.")
        return

    dl = ["Tumu"] + sorted(set(x["ders"] for x in k))
    fd = st.selectbox("Deste sec", dl)
    deste = k if fd == "Tumu" else [x for x in k if x["ders"] == fd]
    if not deste:
        st.info("Bu destede kart yok.")
        return

    i = st.session_state.ks % len(deste)
    c = deste[i]
    st.caption("Kart " + str(i + 1) + " / " + str(len(deste)))
    kart(c["ders"], c["on"])

    if st.session_state.ka:
        st.success(c["arka"])
        a, b = st.columns(2, gap="medium")
        if a.button("Biliyordum", type="primary", **G):
            c["dogru"] = c.get("dogru", 0) + 1
            st.session_state.ks += 1
            st.session_state.ka = False
            kaydet(v, True)
            st.rerun()
        if b.button("Bilmiyordum", **G):
            c["yanlis"] = c.get("yanlis", 0) + 1
            st.session_state.ks += 1
            st.session_state.ka = False
            kaydet(v, True)
            st.rerun()
    else:
        if st.button("Cevabi Goster", type="primary", **G):
            st.session_state.ka = True
            st.rerun()

    g1, g2 = st.columns(2, gap="medium")
    if g1.button("Onceki", **G):
        st.session_state.ks -= 1
        st.session_state.ka = False
        st.rerun()
    if g2.button("Karistir", **G):
        random.shuffle(v["kartlar"])
        st.session_state.ks = 0
        st.session_state.ka = False
        kaydet(v, True)
        st.rerun()

    st.divider()
    td = sum(x.get("dogru", 0) for x in k)
    ty = sum(x.get("yanlis", 0) for x in k)
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Toplam Kart", len(k))
    with b:
        kart("Bildigin", td)
    with c:
        kart("Basari", "%" + str(round(td * 100 / (td + ty))
                                 if (td + ty) else 0))

    with st.expander("Zorlandigin Kartlar"):
        zor = sorted([x for x in k if x.get("yanlis", 0) > 0],
                     key=lambda z: z["yanlis"], reverse=True)[:10]
        if not zor:
            st.caption("Henuz zorlandigin kart yok.")
        for x in zor:
            st.write(x["on"] + "  ->  " + x["arka"])

    with st.expander("Kart Sil"):
        sl = st.selectbox("Silinecek kart", [x["on"] for x in k])
        if st.button("Sil"):
            v["kartlar"] = [x for x in k if x["on"] != sl]
            kaydet(v, True)
            st.rerun()


def sayfa_hedef(v, kaydet, kart, G, beyin, ciz, renk):
    bl = list(HEDEFLER.keys())
    mv = bl.index(v["hedef_bolum"]) if v["hedef_bolum"] in bl else 0
    a, b = st.columns(2, gap="medium")
    bolum = a.selectbox("Hedef bolum", bl, index=mv)
    gr = HEDEFLER[bolum]
    pn = b.number_input("Hedef puanin", 150, 560,
                        v["hedef_puan"] or gr, step=5)

    if st.button("Hedefi Kaydet", type="primary", **G):
        v["hedef_bolum"] = bolum
        v["hedef_puan"] = pn
        kaydet(v, True)
        st.success("Kaydedildi.")
        st.rerun()

    st.divider()
    dn = v.get("denemeler", [])
    son = dn[-1]["toplam"] if dn else 0
    hn = v.get("hedef", 0)

    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Hedef Bolum", v["hedef_bolum"] or "Secilmedi")
    with b:
        kart("Gereken Puan", pn, "Ortalama " + str(gr))
    with c:
        if hn:
            k = round(hn - son, 2)
            kart("Son Net", son, ("Hedefe " + str(k))
            if k > 0 else "Hedefi gectin")
        else:
            kart("Son Net", son, "Hedef net girilmedi")

    if hn and son:
        st.progress(min(son / hn, 1.0))

    st.divider()
    if len(dn) >= 2:
        st.subheader("Hedefe Giden Yol")
        f = _cizgi([d["ad"] for d in dn], [d["toplam"] for d in dn],
                   renk, "Net")
        if hn:
            f.add_hline(y=hn, line_dash="dash", line_color="#4ADE80")
        st.plotly_chart(ciz(f, 350), **G)
        ar = round((dn[-1]["toplam"] - dn[0]["toplam"]) /
                   max(len(dn) - 1, 1), 2)
        kart("Deneme Basi Artis", ar)
        if hn and ar > 0 and son < hn:
            st.info("Bu hizla " + str(int((hn - son) / ar) + 1) +
                    " deneme sonra hedefine ulasirsin.")

    st.divider()
    if st.button("AI Hedef Analizi Yapsin", type="primary", **G):
        with st.spinner("Hedef analizi yapılıyor..."):
            bit = sum(len([1 for x in d.values() if x == 2])
                      for d in v.get("konular", {}).values())
            m = (v["sinav"] + " ogrencisi " +
                 (v["hedef_bolum"] or "bir bolum") + " hedefliyor. "
                                                     "Hedef puan " + str(pn) + ". Son net " + str(son) +
                 ". Bitirilen konu " + str(bit) +
                 ". Durumu ayrintili degerlendir, ogrenciye moral ver ve 4 somut adim yaz.")
            st.write_stream(_ai_cevap(beyin, m, "analist", 400))