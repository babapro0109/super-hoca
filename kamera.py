# -*- coding: utf-8 -*-
import streamlit as st
import time
import gemini


def _yazi_akisi(metin):
    for kelime in metin.split(" "):
        yield kelime + " "
        time.sleep(0.015)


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
        with st.spinner("Süper Hoca soruyu inceliyor ve çözüyor..."):
            try:
                foto.seek(0)
                resim_bytes = foto.read()
                mime = getattr(foto, "type", "image/jpeg") or "image/jpeg"
                soru_metni = ek.strip() if ek.strip() else "Fotoğraftaki soruyu adım adım detaylıca çöz."
                sinav = veri.get("sinav", "Sınav")
                sistem = f"Sen Süper Hoca'sın. Öğrenci {sinav} sınavına hazırlanıyor. Fotoğraftaki soruyu adım adım, net, anlaşılır ve motive edici şekilde çöz. Doğru seçeneği ve kritik püf noktalarını açıkça belirt."

                cevap = None
                # 1. Öncelik: Gemini Bulut Vision (En yüksek doğruluk ve hız)
                if gemini.gemini_hazir_mi():
                    cevap = gemini.gemini_gorsel_sor(resim_bytes, mime_type=mime, soru=soru_metni, sistem_mesaji=sistem)
                # 2. Alternatif: Yerel Ollama modelleri
                elif hasattr(beyin, "gorsel_coz"):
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
                    cevap = "Yapay zeka görsel servisi şu an aktif değil."

                st.divider()
                st.markdown("### 📝 Süper Hoca'nın Çözümü")
                if isinstance(cevap, str) and not cevap.startswith("Gemini Hatası"):
                    st.write_stream(_yazi_akisi(cevap))
                else:
                    st.write(cevap)

                try:
                    veri["cozumler"].append({"ek": soru_metni, "tarih": time.strftime("%d/%m/%Y %H:%M")})
                    kaydet(veri)
                except Exception:
                    pass
            except Exception as e:
                st.error(f"Çözülürken hata oldu: {e}")
                st.caption("Farklı bir fotoğraf formatı ile deneyebilirsiniz.")