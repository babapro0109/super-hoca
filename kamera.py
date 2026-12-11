# -*- coding: utf-8 -*-
import streamlit as st

def hazirla(v):
    v.setdefault("cozumler", [])
    return v

def sayfa(veri, kaydet, kart, G, beyin, efekt):
    st.caption("Fotoğraf yükle ya da çek, yapay zeka çözsün. Bilgisayarda kamera yoksa Dosya yükle seç.")
    # Kamerayı sütun / form içine koymuyoruz, yoksa removeChild hatası veriyor
    yontem = st.radio("Nasıl ekleyeceksin?", ["Dosya yükle", "Kamera ile çek"], horizontal=True, key="foto_yontem")

    foto = None
    if yontem == "Dosya yükle":
        foto = st.file_uploader("Fotoğraf seç", type=["png", "jpg", "jpeg"], key="foto_dosya")
    else:
        foto = st.camera_input("Fotoğraf çek", key="foto_kamera_sabit")

    if foto is None:
        st.info("Önce fotoğraf ekle.")
        return

    st.image(foto, caption="Yüklenen fotoğraf", use_container_width=True)

    ek = st.text_input("Eklemek istediğin bir şey (isteğe bağlı)", key="foto_ek", placeholder="Örn: 2. soruyu çöz")

    if st.button("Soruyu Çöz", type="primary", key="foto_coz_btn", **G):
        with st.spinner("Yapay zeka bakıyor..."):
            try:
                soru_metni = ek.strip() if ek.strip() else "Fotoğraftaki soruyu adım adım çöz."
                # Vision model varsa resimle sor, yoksa yazıyla sor
                cevap = None
                if hasattr(beyin, "gorsel_coz"):
                    from PIL import Image
                    foto.seek(0)
                    img = Image.open(foto)
                    cevap = beyin.gorsel_coz(img, soru_metni)
                elif hasattr(beyin, "resim_sor"):
                    from PIL import Image
                    foto.seek(0)
                    img = Image.open(foto)
                    cevap = beyin.resim_sor(img, soru_metni)
                else:
                    # Düz metin sorusu olarak sor
                    if hasattr(beyin, "sor"):
                        cevap = beyin.sor(soru_metni + " (Fotoğraf yüklendi, fotoğraftaki soru olarak düşün)", "ogretmen", 600)
                    else:
                        cevap = "Beyin hazır değil."

                st.divider()
                st.markdown("### Cevap")
                if hasattr(cevap, "__iter__") and not isinstance(cevap, str):
                    st.write_stream(cevap)
                else:
                    st.write(cevap)

                try:
                    veri["cozumler"].append({"ek": soru_metni})
                    kaydet(veri)
                except Exception:
                    pass
            except Exception as e:
                st.error(f"Çözülürken hata oldu: {e}")
                st.caption("Bilgisayarda kamerayla değil, Dosya yükle ile dene.")