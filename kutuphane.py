import json
import re
import unicodedata
from pathlib import Path

import streamlit as st


DOSYA = Path(__file__).resolve().parent / "bilgi_kutuphanesi.json"

GENEL = {
    "yks", "tyt", "ayt", "kpss", "ydt",
    "sinav", "sinavi", "sinavinda",
    "soru", "sorusu", "ogrenci", "icin",
    "nedir", "nasil", "bana", "lutfen",
    "anlat", "acikla", "ornek", "kac",
}


def oku():
    if not DOSYA.exists():
        return []

    kayitlar = json.loads(DOSYA.read_text(encoding="utf-8"))

    if not isinstance(kayitlar, list):
        raise ValueError("Kütüphane dosyasının biçimi yanlış.")

    if any(not isinstance(k, dict) for k in kayitlar):
        raise ValueError("Kütüphanede okunamayan kayıt var.")

    return kayitlar


def yaz(kayitlar):
    gecici = DOSYA.with_name(DOSYA.name + ".tmp")
    gecici.write_text(
        json.dumps(kayitlar, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    gecici.replace(DOSYA)


def sayi():
    try:
        return len(oku())
    except (OSError, ValueError):
        return 0


def kelimeler(metin):
    metin = str(metin).casefold().replace("ı", "i")
    metin = unicodedata.normalize("NFKD", metin)
    metin = "".join(
        harf for harf in metin
        if not unicodedata.combining(harf)
    )
    return set(re.findall(r"[a-z0-9]{3,}", metin))


def benziyor(a, b):
    if a == b:
        return True

    if min(len(a), len(b)) >= 4:
        return a.startswith(b) or b.startswith(a)

    return False


def puanla(aranan, metindeki):
    return sum(
        1 for a in aranan
        if any(benziyor(a, b) for b in metindeki)
    )


def ara(soru, adet=2):
    """Soruyla eşleşen en fazla iki kısa bilgi parçası bulur."""
    try:
        kayitlar = oku()
    except (OSError, ValueError):
        return ""

    tum_kelimeler = kelimeler(soru)
    aranan = {
        k for k in tum_kelimeler
        if k not in GENEL and not k.startswith("sinav")
    }

    if not aranan:
        aranan = tum_kelimeler & {"tyt", "ayt", "kpss", "ydt"}

    if not aranan:
        return ""

    bulunan = []

    for kayit in kayitlar:
        baslik = str(kayit.get("baslik", ""))
        metin = str(kayit.get("metin", ""))
        kaynak = str(kayit.get("kaynak", "")) or "Belirtilmedi"

        baslik_puani = puanla(aranan, kelimeler(baslik)) * 2
        en_iyi_puan = 0
        en_iyi_parca = ""

        # Uzun notların tamamı yerine ilgili kısa parçayı seç.
        for i in range(0, len(metin), 650):
            parca = metin[i:i + 800]
            puan = baslik_puani + puanla(aranan, kelimeler(parca))

            if puan > en_iyi_puan:
                en_iyi_puan = puan
                en_iyi_parca = parca

        if en_iyi_puan > 0:
            bulunan.append(
                (en_iyi_puan, baslik, kaynak, en_iyi_parca)
            )

    bulunan.sort(key=lambda x: x[0], reverse=True)

    return "\n\n".join(
        "Başlık: " + baslik +
        "\nKaynak: " + kaynak +
        "\n" + parca
        for _, baslik, kaynak, parca in bulunan[:adet]
    )


def goster(beyin):
    """Yapay Zekâ sayfasındaki kütüphane bölümü."""
    with st.expander("📚 Bilgi Kütüphanesi"):
        st.caption(
            "Kendi notunu yazabilir veya UTF-8 biçiminde "
            "bir .txt dosyası yükleyebilirsin."
        )

        try:
            kayitlar = oku()
        except (OSError, ValueError) as hata:
            st.error(
                "Kütüphane okunamadı. Dosyayı silme: " + str(hata)
            )
            return

        with st.form("kutuphane_formu"):
            baslik = st.text_input("Bilginin başlığı")
            kaynak = st.text_input("Kaynak veya bağlantı — isteğe bağlı")
            metin = st.text_area("Bilgi metni", height=150)

            dosya = st.file_uploader(
                "Veya bir .txt dosyası seç",
                type=["txt"],
            )
            st.caption("Dosya seçersen metin kutusu yerine dosya kullanılır.")
            basildi = st.form_submit_button("💾 Bilgiyi kaydet")

        if basildi:
            if dosya is not None:
                if dosya.size > 100_000:
                    st.error("Dosya çok büyük. En fazla 100 KB seç.")
                    metin = ""
                else:
                    try:
                        metin = dosya.getvalue().decode("utf-8-sig")
                    except UnicodeDecodeError:
                        st.error("Dosyayı UTF-8 biçiminde kaydetmelisin.")
                        metin = ""

            if not baslik.strip() or not metin.strip():
                st.warning("Başlık ve bilgi metni boş olamaz.")
            elif len(metin) > 30_000:
                st.warning("Bilgiyi 30.000 karakterden kısa tut.")
            else:
                yeni = kayitlar + [{
                    "baslik": baslik.strip(),
                    "kaynak": kaynak.strip(),
                    "metin": metin.strip(),
                }]

                try:
                    yaz(yeni)
                except OSError as hata:
                    st.error("Bilgi kaydedilemedi: " + str(hata))
                else:
                    kayitlar = yeni
                    if hasattr(beyin, "onbellek_temizle"):
                        beyin.onbellek_temizle()
                    st.success("Bilgi kütüphaneye kaydedildi.")

        st.divider()
        st.write("**Kayıtlı bilgi sayısı:**", len(kayitlar))

        if kayitlar:
            secim = st.selectbox(
                "Kayıtlı bilgiler",
                range(len(kayitlar)),
                format_func=lambda i: kayitlar[i]["baslik"],
            )

            kayit = kayitlar[secim]
            st.caption("Kaynak: " + (kayit.get("kaynak") or "Belirtilmedi"))
            st.text_area(
                "Seçilen bilgi",
                value=kayit["metin"],
                height=120,
                disabled=True,
                key="kutuphane_goster_" + str(secim),
            )

            st.download_button(
                "⬇️ Kütüphaneyi yedekle",
                data=json.dumps(
                    kayitlar, ensure_ascii=False, indent=2
                ).encode("utf-8"),
                file_name="bilgi_kutuphanesi_yedek.json",
                mime="application/json",
            )
        else:
            st.info("Henüz bilgi eklenmedi.")