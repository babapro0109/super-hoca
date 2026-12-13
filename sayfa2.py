# -*- coding: utf-8 -*-
import os, json, time, datetime, platform
import streamlit as st
from beyin import ONERILEN, HIZ
import bellek, hiz
import gemini

MOD_BILGI = {
    "qwen2.5:1.5b": ("1 GB", "4 GB RAM", "Cok hizli", "Iyi"),
    "qwen2.5:3b": ("2 GB", "8 GB RAM", "Dengeli", "Cok iyi"),
    "qwen2.5:7b": ("4.7 GB", "16 GB RAM", "Yavas", "Mukemmel"),
    "gemma3:4b": ("3.3 GB", "8 GB RAM", "Orta", "Cok iyi"),
    "llama3.2:3b": ("2 GB", "8 GB RAM", "Dengeli", "Iyi"),
    "qwen2.5vl:3b": ("3 GB", "8 GB RAM", "Orta", "Goruntu okur"),
    "llava:7b": ("4.7 GB", "8 GB RAM", "Yavas", "Goruntu okur"),
    "moondream": ("1.7 GB", "4 GB RAM", "Hizli", "Goruntu okur"),
}
ROL_AD = {"koc": "Sinav Kocu", "ogretmen": "Ogretmen",
          "soru": "Soru Yazari", "analist": "Veri Analisti",
          "ozetci": "Ozet Cikaran", "motivator": "Motivasyon Kocu",
          "hata": "Hata Analisti"}
ROL_ACK = {"koc": "Plan yapar, yonlendirir, kisa konusur",
           "ogretmen": "Konu anlatir, ornek verir, ipucu gosterir",
           "soru": "Coktan secmeli soru ve cevap anahtari uretir",
           "analist": "Netleri inceler, guclu zayif yon soyler",
           "ozetci": "Uzun metni madde madde ozetler",
           "motivator": "Sicak ve enerjik konusur, moral verir",
           "hata": "Yanlisin nedenini bulur, dogrusunu gosterir"}

def _yazi_akisi(metin):
    """Metni ekrana kelime kelime akıtarak yazar."""
    for kelime in metin.split(" "):
        yield kelime + " "
        time.sleep(0.015)

def goster(s, C):
    if s == "Hocaya Sor":
        _sohbet(C)
    elif s == "Soru Uret":
        _soru(C)
    elif s == "Yapay Zeka":
        _ai(C)
    elif s == "Performans":
        _perf(C)
    elif s == "Gorunum":
        _gorunum(C)
    elif s == "Ayarlar":
        _ayar(C)

def _sohbet(C):
    v, by = C["veri"], C["beyin"]
    gemini_var = C.get("GEMINI_HAZIR", gemini.gemini_hazir_mi())
    ollama_var = C.get("AI_OLLAMA", False)

    if not ollama_var and not gemini_var:
        st.warning("Yapay zeka servisi şu an kullanılamıyor.")

    if "sohbet" not in st.session_state:
        st.session_state.sohbet = []

    for m in st.session_state.sohbet:
        with st.chat_message(m["r"]):
            st.markdown(m["t"])

    q = st.chat_input("Sorunu yaz...")
    if q:
        st.session_state.sohbet.append({"r": "user", "t": q})
        with st.chat_message("user"):
            st.markdown(q)

        with st.chat_message("assistant"):
            # ÖNCE OLLAMA GERÇEKTEN VAR MI KONTROL ET
            if ollama_var:
                c = st.write_stream(by.sohbet(q, v["sinav"]))
            # OLLAMA YOKSA KESİNLİKLE GEMINI'YE GİT
            elif gemini_var:
                with st.spinner("Süper Hoca düşünüyor..."):
                    sistem = f"Sen Süper Hoca'sın. Öğrencinin hazırlandığı sınav: {v.get('sinav', 'Sınav')}. Samimi, öğretici, net ve motive edici yanıtlar veren bir sınav koçusun."
                    yanit = gemini.gemini_sor(q, sistem)
                    c = st.write_stream(_yazi_akisi(yanit))
            else:
                c = "Yapay zeka servisine bağlanılamadı."
                st.error(c)

        st.session_state.sohbet.append({"r": "assistant", "t": c})

    if st.session_state.sohbet and st.button("Sohbeti Temizle"):
        st.session_state.sohbet = []
        if ollama_var:
            by.hafiza_temizle()
        st.rerun()

def _soru(C):
    v, G = C["veri"], C["G"]
    kn = st.text_input("Hangi konudan", "Matematik - Problemler")
    ad = st.number_input("Kac soru", 1, 5, 3)
    zr = st.select_slider("Zorluk", ["Kolay", "Orta", "Zor"], "Orta")
    ollama_var = C.get("AI_OLLAMA", False)
    gemini_var = C.get("GEMINI_HAZIR", gemini.gemini_hazir_mi())

    if st.button("Sorulari Uret", type="primary", **G):
        if ollama_var:
            st.write_stream(C["beyin"].soru_uret(v["sinav"], kn, ad, zr.lower()))
        elif gemini_var:
            with st.spinner("Sorular Süper Hoca tarafından üretiliyor..."):
                prompt = f"Lütfen {v.get('sinav', 'Sınav')} için '{kn}' konusunda {ad} adet {zr} seviyesinde çoktan seçmeli soru hazırla. Her sorunun şıkları olsun ve en altta ayrıntılı çözümlü cevap anahtarı ekle."
                yanit = gemini.gemini_sor(prompt, "Sen uzman bir soru yazarı ve sınav öğretmenisin.")
                st.write_stream(_yazi_akisi(yanit))
        else:
            st.warning("Yapay zeka hazır değil.")

def _ai(C):
    v, kart, G, by = C["veri"], C["kart"], C["G"], C["beyin"]
    ML = C["MODELLER"]
    b = by.ozet_bilgi()
    ollama_var = C.get("AI_OLLAMA", False)
    gemini_var = C.get("GEMINI_HAZIR", gemini.gemini_hazir_mi())

    if ollama_var and b["hazir"]:
        st.success("Sistem calisiyor   -   " + b["model"] +
                   "   -   Ortalama " + str(b["ortalama"]) +
                   " saniye")
    elif gemini_var:
        st.success("☁️ Bulut Yapay Zeka (Gemini Flash) aktif ve hazır.")
    else:
        st.warning("Yapay zeka sistemi hazırlanıyor...")

    t1, t2, t3, t4 = st.tabs(["Durum", "Ayarlar", "Modeller",
                              "Test ve Deneme"])
    with t1:
        a, b2, c = st.columns(3, gap="medium")
        with a:
            if ollama_var:
                kart("Motor", "Ollama (Yerel)", str(len(ML)) + " model kurulu")
            elif gemini_var:
                kart("Motor", "Gemini Flash", "Bulut Yapay Zeka")
            else:
                kart("Motor", "Kapali", "Servis yok")
        with b2:
            aktif_m = b["model"] if ollama_var else ("Gemini Flash" if gemini_var else "Yok")
            kart("Aktif Model", aktif_m, "Hazir" if (b["hazir"] or gemini_var) else "Secilmedi")
        with c:
            kart("Cevap Modu", by.hiz,
                 "Uzunluk " + str(HIZ[by.hiz]["num_predict"]))
        a, b2, c = st.columns(3, gap="medium")
        with a:
            kart("Sorulan Soru", b["soru"])
        with b2:
            kart("Ortalama Hiz", str(b["ortalama"]) + " sn")
        with c:
            kart("Onbellekten", b["hit"], "aninda cevaplandi")
        st.divider()
        st.subheader("Yetenekler")
        a, b2, c = st.columns(3, gap="medium")
        with a:
            kart("Bilgi Bankasi", str(b["bilgi"]) + " konu",
                 "Acik" if by.bilgi_acik else "Kapali")
        with b2:
            kart("Hafiza", str(len(by.gecmis) // 2) + " soru",
                 "Acik" if by.hafiza_acik else "Kapali")
        with c:
            kart("Onbellek", str(b["onbellek"]) + " kayit",
                 "Acik" if by.onbellek_acik else "Kapali")
        st.divider()
        y1, y2 = st.columns(2, gap="medium")
        if y1.button("Durumu Yenile", **G):
            st.cache_data.clear()
            st.rerun()
        if y2.button("Modeli Isit", type="primary", **G):
            with st.spinner("Model bellege yukleniyor..."):
                if ollama_var and by.isit():
                    st.success("Hazir. Artik cevaplar daha hizli.")
                else:
                    st.info("Bulut modu aktifken isitmaya gerek yoktur, hazirdir.")
    with t2:
        if not ollama_var:
            st.info("Bulut modu aktif. Yerel model degisiklikleri sadece kendi bilgisayarinizda Ollama acikken yapilabilir.")
        else:
            st.subheader("Aktif Model")
            sc = st.selectbox("Kurulu modeller", ML,
                              index=ML.index(by.model)
                              if by.model in ML else 0,
                              label_visibility="collapsed")
            if sc in MOD_BILGI:
                bz, rm, hz2, kl = MOD_BILGI[sc]
                a, b2, c, d = st.columns(4, gap="small")
                with a:
                    kart("Boyut", bz)
                with b2:
                    kart("Gereken", rm)
                with c:
                    kart("Hiz", hz2)
                with d:
                    kart("Kalite", kl)
            if st.button("Bu Modeli Kullan", type="primary", **G):
                by.model_sec(sc)
                v["model"] = sc
                C["kaydet"](v, True)
                st.cache_data.clear()
                st.rerun()
            st.divider()
            st.subheader("Cevap Modu")
            md = list(HIZ.keys())
            mo = st.radio("Mod", md, index=md.index(by.hiz),
                          horizontal=True,
                          label_visibility="collapsed")
            a, b2, c = st.columns(3, gap="small")
            with a:
                kart("Cok Hizli", "200 kelime", "Kisa, aninda")
            with b2:
                kart("Dengeli", "400 kelime", "Onerilen")
            with c:
                kart("Detayli", "800 kelime", "Uzun, yavas")
            if mo != by.hiz:
                by.hiz_sec(mo)
                st.rerun()
            st.divider()
            st.subheader("Akilli Ozellikler")
            h1 = st.toggle("Bilgi bankasi", by.bilgi_acik,
                           help="30 konuluk dogrulanmis sinav bilgisi")
            h2 = st.toggle("Hafiza", by.hafiza_acik,
                           help="Onceki sorulari hatirlar")
            h3 = st.toggle("Onbellek", by.onbellek_acik,
                           help="Ayni soruyu aninda cevaplar")
            if (h1, h2, h3) != (by.bilgi_acik, by.hafiza_acik,
                                by.onbellek_acik):
                by.bilgi_acik, by.hafiza_acik = h1, h2
                by.onbellek_acik = h3
                by.ayar_kaydet()
                st.rerun()
            st.write("")
            x1, x2 = st.columns(2, gap="medium")
            if x1.button("Hafizayi Temizle", **G):
                by.hafiza_temizle()
                st.success("Temizlendi.")
            if x2.button("Onbellegi Temizle", **G):
                by.onbellek_temizle()
                st.success("Temizlendi.")
    with t3:
        if ML:
            st.subheader("Kurulu Modeller")
            for m in ML:
                bz = MOD_BILGI.get(m, ("?", "?", "?", "?"))
                et = "Aktif model" if m == by.model else "Kurulu"
                kart(et, m, bz[0] + "   -   " + bz[2] + "   -   " +
                     bz[3])
            st.divider()
        st.subheader("Yeni Model Indir")
        yn = st.selectbox("Onerilen modeller", list(ONERILEN.keys()))
        st.caption(ONERILEN[yn])
        if yn in MOD_BILGI:
            bz, rm, hz2, kl = MOD_BILGI[yn]
            a, b2, c, d = st.columns(4, gap="small")
            with a:
                kart("Boyut", bz)
            with b2:
                kart("Gereken", rm)
            with c:
                kart("Hiz", hz2)
            with d:
                kart("Kalite", kl)
        oz = st.text_input("Veya model adini elle yaz", "",
                           placeholder="ornek: llama3.2:3b")
        if st.button("Modeli Indir", type="primary", **G):
            hf = oz.strip() or yn
            cb = st.progress(0.0)
            yz = st.empty()
            for d_, o, mb in by.model_indir(hf):
                cb.progress(o)
                yz.caption(d_ + "   " + mb)
            cb.progress(1.0)
            by.model_sec(hf)
            v["model"] = hf
            C["kaydet"](v, True)
            st.cache_data.clear()
            st.success(hf + " indirildi ve aktif yapildi.")
            st.balloons()
            st.rerun()
        if ML:
            st.divider()
            with st.expander("Model Sil"):
                st.caption("Yer acmak icin kullanmadigini sil.")
                sl = st.selectbox("Silinecek model", ML, key="sm")
                if st.button("Secileni Sil"):
                    by.model_sil(sl)
                    st.cache_data.clear()
                    st.success(sl + " silindi.")
                    st.rerun()
    with t4:
        st.subheader("Hiz Testi")
        if st.button("Testi Baslat", type="primary", **G):
            t = time.time()
            with st.spinner("Model yanit veriyor..."):
                if ollama_var:
                    c = by.sor("Tek cumlede kendini tanit.", "koc", 60)
                elif gemini_var:
                    c = gemini.gemini_sor("Tek cumlede kendini tanit.", "Sen Süper Hoca sınav koçusun.")
                else:
                    c = "Yapay zeka kapali."
            sr = round(time.time() - t, 1)
            a, b2 = st.columns(2, gap="medium")
            with a:
                kart("Cevap Suresi", str(sr) + " saniye")
            with b2:
                if sr < 5:
                    d_ = "Cok hizli"
                elif sr < 15:
                    d_ = "Normal"
                else:
                    d_ = "Yavas"
                kart("Degerlendirme", d_)
            st.info(c)
        st.divider()
        st.subheader("Uzman Rolleri")
        rl = st.selectbox("Rol sec", list(ROL_AD.keys()),
                          format_func=lambda x: ROL_AD[x])
        st.caption(ROL_ACK[rl])
        dn = st.text_area("Sorun", "TYT kac soru ve kac dakika?",
                          height=80)
        uz = st.slider("Cevap uzunlugu", 100, 800, 400, step=50)
        if st.button("Gonder", type="primary", **G):
            if ollama_var:
                st.write_stream(by.akan(dn, rl, uz))
            elif gemini_var:
                rol_aciklama = ROL_ACK.get(rl, "Uzman öğretmen")
                with st.spinner("Cevap hazirlaniyor..."):
                    yanit = gemini.gemini_sor(dn, f"Rolün: {ROL_AD.get(rl, 'Öğretmen')}. {rol_aciklama}. Yaklaşık {uz} kelime yanıt ver.")
                    st.write_stream(_yazi_akisi(yanit))
            else:
                st.warning("Yapay zeka kapali.")
        st.divider()
        st.subheader("Bilgi Bankasi")
        st.caption("Yapay zekanin ezbere bildigi " +
                   str(b["bilgi"]) + " konu")
        ar = st.text_input("Bilgi ara", "net hesaplama")
        if ar:
            s = by.bilgi_ara(ar, 3)
            if s:
                st.info(s)
            else:
                st.caption("Eslesen bilgi bulunamadi.")

def _perf(C):
    v, kart, G = C["veri"], C["kart"], C["G"]
    st.subheader("Hizlandirma")
    a, b = st.columns(2, gap="medium")
    with a:
        hf = st.toggle("Hafif mod", v.get("hafif", False),
                       help="Animasyonlari kapatir")
    with b:
        gz = st.toggle("Sade grafik", v.get("sade_grafik", False),
                       help="Daha az detay, daha hizli cizim")
    if hf != v.get("hafif", False) or \
            gz != v.get("sade_grafik", False):
        v["hafif"] = hf
        v["sade_grafik"] = gz
        C["kaydet"](v, True)
        st.rerun()
    st.divider()
    st.subheader("Bellek Durumu")
    hd = hiz.durum()
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Gecici Onbellek", hd["gecici"], "hesap RAM'de")
    with b:
        kart("Kalici Onbellek", hd["kalici"], "sabit veri")
    with c:
        kart("Parca Yenileme", hd["parca"],
             "Sadece degisen kisim yenilenir")
    st.divider()
    st.subheader("Veri Boyutu")
    try:
        bt = os.path.getsize("veriler.json") / 1024
    except Exception:
        bt = 0
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Veri Dosyasi", str(round(bt, 1)) + " KB")
    with b:
        kart("Oturum Degiskeni", hd["toplam"])
    with c:
        kart("Kayit Sayisi",
             str(len(v.get("notlar", [])) +
                 len(v.get("denemeler", [])) +
                 len(v.get("hatalar", []))))
    st.divider()
    st.subheader("Sistem")
    a, b = st.columns(2, gap="medium")
    with a:
        kart("Python", platform.python_version())
        kart("Streamlit", st.__version__)
    with b:
        kart("Isletim Sistemi", platform.system())
        try:
            import multiprocessing
            cek = str(multiprocessing.cpu_count()) + " cekirdek"
        except Exception:
            cek = "Bilinmiyor"
        kart("Islemci", cek)
    st.divider()
    st.subheader("Temizlik")
    t1, t2, t3 = st.columns(3, gap="medium")
    if t1.button("Onbellegi Bosalt", **G):
        hiz.temizle()
        st.cache_data.clear()
        st.success("Temizlendi.")
        st.rerun()
    if t2.button("Eski Kayitlari Kisalt", **G):
        v["log"] = v["log"][-50:]
        for a_ in ["pomodoro", "quiz_gecmis"]:
            if a_ in v and len(v[a_]) > 100:
                v[a_] = v[a_][-100:]
        C["kaydet"](v, True)
        st.success("Temizlendi.")
        st.rerun()
    if t3.button("Hepsini Yenile", **G):
        hiz.temizle()
        st.cache_data.clear()
        st.cache_resource.clear()
        st.success("Yenilendi.")
        st.rerun()
    st.divider()
    with st.expander("Hiz Ipuclari"):
        st.write("1.  Streamlit guncel olsun: "
                 "pip install --upgrade streamlit")
        st.write("2.  Cok sekme acma, tek sekmede calis.")
        st.write("3.  Bilgisayarin yavassa Hafif modu ac.")
        st.write("4.  Eski kayitlari ara sira kisalt.")
        st.write("5.  AI icin kucuk model sec: qwen2.5:1.5b")

def _gorunum(C):
    v, kart, G = C["veri"], C["kart"], C["G"]
    tl = list(C["TEMA"].keys())
    yt = st.radio("Tema sec", tl, index=tl.index(v["tema"]))
    if yt != v["tema"]:
        v["tema"] = yt
        C["kaydet"](v, True)
        st.rerun()
    st.divider()
    st.subheader("Onizleme")
    a, b, c = st.columns(3, gap="medium")
    with a:
        kart("Ornek Kart", "Boyle gorunur", "Alt aciklama")
    with b:
        kart("Ikinci Kart", "123", "Deneme")
    with c:
        kart("Aktif Tema", v["tema"])
    st.progress(0.72)
    st.caption("Animasyon ve hiz ayarlari Performans sayfasinda.")

def _ayar(C):
    v, G = C["veri"], C["G"]
    a, b = st.columns(2, gap="large")
    with a:
        im = st.text_input("Adin", v["isim"])
        sn = st.selectbox("Sinav turu", C["SINAVLAR"],
                          index=C["SINAVLAR"].index(v["sinav"]))
    with b:
        sa = st.slider("Gunluk calisma saati", 1, 12, v["saat"])
        hd = st.number_input("Hedef net - 0 kapali", 0, 200,
                             v["hedef"])
    try:
        vt = datetime.datetime.strptime(v["sinav_tarihi"],
                                        "%Y-%m-%d").date()
    except Exception:
        vt = datetime.date.today() + datetime.timedelta(days=180)
    td = st.date_input("Sinav tarihi", vt)
    if st.button("Kaydet", type="primary", **G):
        v.update({"isim": im.strip(), "sinav": sn, "saat": sa,
                  "hedef": hd,
                  "sinav_tarihi": td.strftime("%Y-%m-%d")})
        C["kaydet"](v, True)
        hiz.temizle()
        st.success("Kaydedildi.")
        st.rerun()
    st.divider()
    st.download_button("Verilerimi Indir",
                       data=json.dumps(v, indent=2,
                                       ensure_ascii=False),
                       file_name="yedek.json", **G)
    with st.expander("Verileri Sil"):
        for ad, an in [("Denemeleri sil", "denemeler"),
                       ("Notlari sil", "notlar"),
                       ("Hatalari sil", "hatalar"),
                       ("Tekrarlari sil", "tekrarlar"),
                       ("Kartlari sil", "kartlar"),
                       ("Quiz gecmisini sil", "quiz_gecmis"),
                       ("Cozumleri sil", "cozumler")]:
            if st.button(ad, key="sil_" + an, **G):
                v[an] = []
                C["kaydet"](v, True)
                hiz.temizle()
                st.rerun()
        if st.button("Konu takibini sifirla", **G):
            v["konular"] = {}
            C["kaydet"](v, True)
            hiz.temizle()
            st.rerun()
        if st.checkbox("Hepsini silmek istiyorum"):
            if st.button("ONAYLA", type="primary"):
                bellek.kaydet(C["bos"](), True)
                for k in list(st.session_state.keys()):
                    del st.session_state[k]
                st.rerun()