# -*- coding: utf-8 -*-
import datetime, time
import plotly.graph_objects as go
import streamlit as st
from kocluk import KONULAR
import gemini

SEBEP = ["Bilgi eksigi", "Dikkatsizlik", "Zaman yetmedi",
         "Soruyu yanlis anladim", "Islem hatasi", "Tahmin ettim"]
ARALIK = [1, 3, 7, 21]


def hazirla(v):
    v.setdefault("hatalar", [])
    v.setdefault("tekrarlar", [])
    return v


def _bg():
    return datetime.date.today()


def _td(s):
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%d").date()
    except Exception:
        return _bg()


def _yazi_akisi(metin):
    """Metni ekrana daktilo efektiyle akıtarak yazar."""
    for kelime in metin.split(" "):
        yield kelime + " "
        time.sleep(0.015)


def _ai_cevap(beyin, prompt, rol="analist", uzunluk=400):
    """Ollama varsa Ollama'yı, yoksa Gemini Flash'ı kullanarak yanıt akışı döndürür."""
    try:
        if hasattr(beyin, "ozet_bilgi"):
            b_info = beyin.ozet_bilgi()
            if b_info.get("calisiyor") and b_info.get("hazir"):
                return beyin.akan(prompt, rol, uzunluk)
    except Exception:
        pass

    if gemini.gemini_hazir_mi():
        sistem = "Sen Süper Hoca'sın. Uzman bir sınav koçu, eğitim analisti ve rehberlik öğretmenisin."
        yanit = gemini.gemini_sor(prompt, sistem)
        return _yazi_akisi(yanit)

    def _bos():
        yield "Yapay zeka servisine ulaşılamadı."
    return _bos()


def tekrar_senkron(v):
    mevcut = set(t["konu"] for t in v["tekrarlar"])
    n = 0
    for sinav, d in v.get("konular", {}).items():
        liste = KONULAR.get(sinav, {})
        for konu, durum in d.items():
            if durum != 2 or konu in mevcut:
                continue
            ders = "Genel"
            for dr, kl in liste.items():
                if konu in kl:
                    ders = dr
                    break
            v["tekrarlar"].append({"konu": konu, "ders": ders,
                                   "tarih": _bg().strftime("%Y-%m-%d"),
                                   "asama": 0})
            n += 1
    return n


def bugun_tekrar(v):
    r = []
    for t in v.get("tekrarlar", []):
        a = t.get("asama", 0)
        if a >= len(ARALIK):
            continue
        if (_bg() - _td(t["tarih"])).days >= ARALIK[a]:
            r.append(t)
    return r


def hafta_ozet(v):
    b = _bg()
    g = [(b - datetime.timedelta(days=i)).strftime("%d/%m/%Y")
         for i in range(7)]
    return {"soru": sum(sum(v["gunluk_soru"].get(x, {}).values())
                        for x in g),
            "pomo": sum(x["dakika"] for x in v.get("pomodoro", [])
                        if x["tarih"] in g),
            "gorev": len([1 for t, x in v.get("plan", {}).items()
                          if t in g and x.get("durum")]),
            "hata": len([1 for h in v["hatalar"] if h["tarih"] in g]),
            "deneme": len([1 for d in v.get("denemeler", [])
                           if d.get("tarih") in g])}


def _bar(x, y, renk):
    f = go.Figure(go.Bar(x=x, y=y, text=y, textposition="outside",
                         marker=dict(color=renk), width=0.55))
    f.update_layout(showlegend=False)
    return f


def sayfa_hata(v, kaydet, kart, G, ciz, beyin, renk, palet):
    dersler = list(KONULAR.get(v["sinav"], KONULAR["YKS-TYT"]).keys())

    with st.expander("Yeni Hata Ekle", expanded=not v["hatalar"]):
        a, b = st.columns(2, gap="medium")
        d = a.selectbox("Ders", dersler)
        kl = KONULAR.get(v["sinav"], {}).get(d, ["Genel"])
        k = b.selectbox("Konu", kl)
        s = st.selectbox("Neden yanlis yaptin", SEBEP)
        ac = st.text_area("Soru veya aciklama", height=90)
        if st.button("Hatayi Kaydet", type="primary", **G):
            v["hatalar"].append({
                "id": int(datetime.datetime.now().timestamp() * 1000),
                "ders": d, "konu": k, "sebep": s,
                "aciklama": ac.strip(),
                "tarih": _bg().strftime("%d/%m/%Y")})
            kaydet(v, True)
            st.rerun()

    st.divider()
    h = v["hatalar"]
    if not h:
        st.info("Henuz hata kaydin yok.")
        return

    ds, sb, kn = {}, {}, {}
    for x in h:
        ds[x["ders"]] = ds.get(x["ders"], 0) + 1
        sb[x["sebep"]] = sb.get(x["sebep"], 0) + 1
        kn[x["konu"]] = kn.get(x["konu"], 0) + 1

    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Toplam Hata", len(h))
    with b:
        ed = max(ds, key=ds.get)
        kart("En Zor Ders", ed, str(ds[ed]) + " hata")
    with c:
        ek = max(kn, key=kn.get)
        kart("En Zayif Konu", ek, str(kn[ek]) + " hata")

    st.divider()
    st.subheader("Hata Sebepleri")
    f = go.Figure(go.Pie(labels=list(sb.keys()), values=list(sb.values()),
                         hole=0.55, marker=dict(colors=palet),
                         textinfo="label+percent"))
    f.update_layout(showlegend=False)
    st.plotly_chart(ciz(f, 310), **G)

    st.subheader("Ders Bazli Hatalar")
    st.plotly_chart(ciz(_bar(list(ds.keys()), list(ds.values()), renk),
                        330), **G)

    st.divider()
    if st.button("AI Hatalarimi Analiz Etsin", type="primary", **G):
        with st.spinner("Hatalar analiz ediliyor..."):
            oz = ", ".join(x["ders"] + "/" + x["konu"] + " (" + x["sebep"] +
                           ")" for x in h[-15:])
            prompt = (v["sinav"] + " ogrencisinin hatalari: " + oz +
                      " Hangi konulara odaklanmali? Ogrenciye moral vererek 4 maddede gelisim tavsiyesi yaz.")
            st.write_stream(_ai_cevap(beyin, prompt, "analist", 350))

    st.divider()
    st.subheader("Hata Listesi")
    fd = st.selectbox("Derse gore filtrele", ["Tumu"] + list(ds.keys()))
    for x in h[::-1]:
        if fd != "Tumu" and x["ders"] != fd:
            continue
        with st.expander(x["ders"] + " - " + x["konu"] + "   (" +
                         x["sebep"] + ")   " + x["tarih"]):
            if x["aciklama"]:
                st.write(x["aciklama"])
            k = str(x["id"])
            c1, c2 = st.columns(2, gap="small")
            if c1.button("Bu konuyu anlat", key="ha" + k, **G):
                with st.spinner("Konu özeti ve ipuçları hazırlanıyor..."):
                    prompt = (v["sinav"] + " sinavinda " + x["konu"] +
                              " konusunu kisaca anlat, 2 onemli puf noktasi ver.")
                    st.write_stream(_ai_cevap(beyin, prompt, "ogretmen", 350))
            if c2.button("Sil", key="hs" + k, **G):
                v["hatalar"] = [y for y in v["hatalar"]
                                if y["id"] != x["id"]]
                kaydet(v, True)
                st.rerun()


def sayfa_tekrar(v, kaydet, kart, G):
    if st.button("Bitirilen konulari ekle", type="primary", **G):
        n = tekrar_senkron(v)
        kaydet(v, True)
        st.success(str(n) + " konu eklendi.")
        st.rerun()

    t = v["tekrarlar"]
    if not t:
        st.info("Once Konular sayfasindan konu bitir, sonra "
                "yukaridaki butona bas.")
        return

    bg = bugun_tekrar(v)
    bitti = len([1 for x in t if x.get("asama", 0) >= len(ARALIK)])

    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Takipteki Konu", len(t))
    with b:
        kart("Bugun Tekrar", len(bg))
    with c:
        kart("Pekisti", bitti)

    st.divider()
    st.subheader("Bugun Tekrar Edilecekler")
    if not bg:
        st.success("Bugun tekrar edilecek konu yok.")
    for x in bg:
        a = x.get("asama", 0)
        with st.expander(x["ders"] + " - " + x["konu"] + "   (" +
                         str(ARALIK[a]) + ". gun tekrari)"):
            st.caption("Son calisma: " + x["tarih"])
            if st.button("Tekrar ettim", type="primary",
                         key="te" + x["konu"].replace(" ", ""), **G):
                x["asama"] = a + 1
                x["tarih"] = _bg().strftime("%Y-%m-%d")
                kaydet(v, True)
                st.rerun()

    st.divider()
    st.subheader("Tum Takip Listesi")
    sat = []
    for x in t:
        a = x.get("asama", 0)
        if a >= len(ARALIK):
            du, kl = "Pekisti", "-"
        else:
            k = ARALIK[a] - (_bg() - _td(x["tarih"])).days
            du = str(a + 1) + ". tekrar"
            kl = "Bugun" if k <= 0 else str(k) + " gun"
        sat.append({"Ders": x["ders"], "Konu": x["konu"],
                    "Asama": du, "Kalan": kl})
    st.dataframe(sat, hide_index=True, **G)

    with st.expander("Listeyi Sifirla"):
        if st.button("Tum tekrar listesini sil"):
            v["tekrarlar"] = []
            kaydet(v, True)
            st.rerun()


def sayfa_rapor(v, kart, G, ciz, beyin, renk):
    o = hafta_ozet(v)
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Cozulen Soru", o["soru"], "Son 7 gun")
        kart("Kaydedilen Hata", o["hata"])
    with b:
        kart("Calisma Suresi", str(round(o["pomo"] / 60, 1)) + " saat",
             str(o["pomo"]) + " dakika")
        kart("Cozulen Deneme", o["deneme"])
    with c:
        kart("Tamamlanan Gorev", o["gorev"])
        kart("Seri", str(v["seri"]["gun"]) + " gun",
             "Rekor " + str(v["seri"]["rekor"]))

    st.divider()
    st.subheader("Gunluk Soru Dagilimi")
    bg = _bg()
    g, d = [], []
    for i in range(6, -1, -1):
        t = (bg - datetime.timedelta(days=i)).strftime("%d/%m/%Y")
        g.append(t[:5])
        d.append(sum(v["gunluk_soru"].get(t, {}).values()))
    st.plotly_chart(ciz(_bar(g, d, renk), 330), **G)

    hf = v.get("gunluk_hedef", 50) * 7
    st.caption("Haftalik hedef: " + str(hf) + " soru")
    st.progress(min(o["soru"] / hf, 1.0) if hf else 0)

    st.divider()
    if st.button("AI Haftalik Rapor Hazirlasin", type="primary", **G):
        with st.spinner("Süper Hoca haftalık koçluk raporunu hazırlıyor..."):
            dn = v.get("denemeler", [])
            sn = dn[-1]["toplam"] if dn else 0
            bit = sum(len([1 for x in dd.values() if x == 2])
                      for dd in v.get("konular", {}).values())
            m = (v["sinav"] + " ogrencisi. Son 7 gun: " + str(o["soru"]) +
                 " soru, " + str(round(o["pomo"] / 60, 1)) + " saat, " +
                 str(o["gorev"]) + " gorev, " + str(o["hata"]) + " hata. "
                 "Bitirilen konu " + str(bit) + ". Son net " + str(sn) +
                 ". Bu haftayi detaylica degerlendir, guclu/zayif yanlari soyle ve onumuzdeki hafta icin 3 net hedef ver.")
            st.write_stream(_ai_cevap(beyin, m, "analist", 400))