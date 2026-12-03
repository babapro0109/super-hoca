# -*- coding: utf-8 -*-
import datetime
import streamlit as st

GORUNTU = {"qwen2.5vl:3b": "Hafif ve iyi - 8GB RAM (onerilen)",
           "moondream": "En hafif - 4GB RAM",
           "llava:7b": "Klasik secim - 8GB RAM",
           "llama3.2-vision:11b": "En iyi ama agir - 16GB RAM"}

KURAL = ("SADECE TURKCE CEVAP VER. Goruntudeki soruyu oku ve coz. "
         "Once soruyu kisaca yaz, sonra ADIM ADIM cozumu anlat, "
         "en sonda 'SONUC:' yazip net cevabi belirt.")


def hazirla(v):
    v.setdefault("cozumler", [])
    v.setdefault("goruntu_model", "qwen2.5vl:3b")
    return v


def goruntu_modelleri(beyin):
    liste = []
    for m in beyin.modeller():
        ad = m.lower()
        for k in ["vl", "llava", "vision", "moondream", "minicpm"]:
            if k in ad:
                liste.append(m)
                break
    return liste


def coz(model, resim, ekstra=""):
    try:
        import ollama
        istek = KURAL
        if ekstra.strip():
            istek += "\n\nOgrencinin notu: " + ekstra.strip()
        for p in ollama.chat(model=model, stream=True,
                             keep_alive="30m",
                             messages=[{"role": "user",
                                        "content": istek,
                                        "images": [resim]}],
                             options={"num_predict": 700,
                                      "temperature": 0.3}):
            yield p["message"]["content"]
    except Exception as e:
        yield "Sorun olustu: " + str(e)


def sayfa(v, kaydet, kart, G, beyin, efekt):
    modeller = goruntu_modelleri(beyin)

    if not modeller:
        st.warning("Goruntu okuyabilen model kurulu degil.")
        st.divider()
        st.subheader("Goruntu Modeli Indir")
        sec = st.selectbox("Model", list(GORUNTU.keys()))
        st.caption(GORUNTU[sec])
        if st.button("Modeli Indir", type="primary", **G):
            cb = st.progress(0.0)
            yz = st.empty()
            for d, o, mb in beyin.model_indir(sec):
                cb.progress(o)
                yz.caption(d + "  " + mb)
            cb.progress(1.0)
            v["goruntu_model"] = sec
            kaydet(v, True)
            st.cache_data.clear()
            st.success(sec + " indirildi.")
            st.balloons()
            st.rerun()
        return

    mv = modeller.index(v["goruntu_model"]) \
        if v["goruntu_model"] in modeller else 0
    model = st.selectbox("Goruntu modeli", modeller, index=mv)
    if model != v["goruntu_model"]:
        v["goruntu_model"] = model
        kaydet(v, True)

    kaynak = st.radio("Kaynak", ["Kamera", "Dosya"], horizontal=True,
                      label_visibility="collapsed")

    resim = None
    if kaynak == "Kamera":
        f = st.camera_input("Soruyu cek", label_visibility="collapsed")
        if f:
            resim = f.getvalue()
    else:
        f = st.file_uploader("Soru fotografi yukle",
                             type=["png", "jpg", "jpeg", "webp"])
        if f:
            resim = f.getvalue()
            st.image(resim, width=340)

    ek = st.text_input("Eklemek istedigin bir sey (istege bagli)")

    if resim and st.button("Soruyu Coz", type="primary", **G):
        st.divider()
        kutu = st.empty()
        toplam = ""
        for parca in coz(model, resim, ek):
            toplam += parca
            kutu.markdown(efekt.defter(toplam), unsafe_allow_html=True)
        st.session_state.son_cozum = toplam

    if st.session_state.get("son_cozum"):
        c1, c2 = st.columns(2, gap="medium")
        if c1.button("Cozumu Kaydet", **G):
            z = datetime.datetime.now()
            v["cozumler"].append({
                "id": int(z.timestamp() * 1000),
                "tarih": z.strftime("%d/%m/%Y %H:%M"),
                "metin": st.session_state.son_cozum})
            kaydet(v, True)
            st.success("Kaydedildi.")
            st.rerun()
        if c2.button("Temizle", **G):
            st.session_state.son_cozum = ""
            st.rerun()

    st.divider()
    st.subheader("Kayitli Cozumler")
    cz = v["cozumler"]
    if not cz:
        st.caption("Henuz kayitli cozum yok.")
    else:
        kart("Toplam Cozum", len(cz))
        for x in cz[::-1][:15]:
            ilk = x["metin"].strip().split("\n")[0][:60]
            with st.expander(x["tarih"] + "   |   " + ilk):
                st.markdown(efekt.defter(x["metin"]),
                            unsafe_allow_html=True)
                if st.button("Sil", key="cs" + str(x["id"]), **G):
                    v["cozumler"] = [y for y in cz
                                     if y["id"] != x["id"]]
                    kaydet(v, True)
                    st.rerun()