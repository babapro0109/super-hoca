# -*- coding: utf-8 -*-
import os, json, random
import streamlit as st
import gemini
from kocluk import KONULAR

DB_DOSYA = "sorular_db.json"

def veritabani_yukle():
    if os.path.exists(DB_DOSYA):
        try:
            with open(DB_DOSYA, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"Matematik": [], "Turkce": []}

def sayfa(veri, kaydet, kart, G):
    st.markdown("""
        <div style='background:linear-gradient(135deg, rgba(37,99,235,0.2), rgba(245,158,11,0.15)); border:1px solid rgba(59,130,246,0.3); border-radius:18px; padding:18px 22px; margin-bottom:20px;'>
            <h2 style='margin:0; font-size:22px; color:#F59E0B;'>🎯 2025 & 2026 ÖSYM Soru Bankası</h2>
            <p style='margin:4px 0 0 0; color:#94A3B8; font-size:13px;'>2025 Sınavı Nokta Atışı Tahminleri ve 2026 Yeni Nesil Müfredat Uyumlu Soru Havuzu!</p>
        </div>
    """, unsafe_allow_html=True)

    db = veritabani_yukle()
    sinav = veri.get("sinav", "YKS-TYT")
    dersler = list(KONULAR.get(sinav, {"Matematik": [], "Turkce": []}).keys())

    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        secilen_ders = st.selectbox("Ders Seç", dersler)
    with col2:
        konu_listesi = KONULAR.get(sinav, {}).get(secilen_ders, ["Genel"])
        secilen_konu = st.selectbox("Konu Seç", konu_listesi)
    with col3:
        filtre_yil = st.selectbox("Kategori", ["Tümü", "🎯 2025 ÖSYM Tahmini", "⚡ 2026 Yeni Nesil Kalıp"])

    tab1, tab2 = st.tabs(["📝 Soruları Çöz & Öğren", "✨ 2025/2026 Yeni Soru Üret"])

    # TAB 1: SORULARI ÇÖZ
    with tab1:
        tum_sorular = db.get(secilen_ders, [])
        if not tum_sorular:
            tum_sorular = db.get("Matematik", [])

        # Kategori filtresi
        if filtre_yil != "Tümü":
            sorular = [s for s in tum_sorular if s.get("yil") == filtre_yil]
            if not sorular:
                sorular = tum_sorular
        else:
            sorular = tum_sorular

        st.caption(f"Aktif Soru Havuzu: {len(sorular)} Soru Listelendi | Hedef: 2025 & 2026 Derece")

        for i, s in enumerate(sorular):
            yil_etiketi = s.get("yil", "2025 TAHMİNİ")
            renk = "#10B981" if "2025" in yil_etiketi else "#8B5CF6"

            st.markdown(f"""
                <div style='background:rgba(15,23,42,0.7); border:1px solid rgba(59,130,246,0.25); border-left:4px solid {renk}; border-radius:14px; padding:18px; margin-bottom:15px;'>
                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                        <span style='color:#38BDF8; font-weight:800; font-size:13px;'>SORU {i+1} • {s.get("konu", secilen_konu)}</span>
                        <span style='background:{renk}; color:#fff; font-size:11px; font-weight:800; padding:3px 10px; border-radius:8px;'>{yil_etiketi}</span>
                    </div>
                    <p style='color:#F8FAFC; font-size:15px; font-weight:600; margin-top:12px; line-height:1.55;'>{s["soru"]}</p>
                </div>
            """, unsafe_allow_html=True)

            secim = st.radio(
                f"Soru {i+1} Cevabın:",
                [f"A) {s['A']}", f"B) {s['B']}", f"C) {s['C']}", f"D) {s['D']}", f"E) {s['E']}"],
                key=f"sb_2526_{secilen_ders}_{i}",
                index=None,
                horizontal=True
            )

            if secim:
                verilen_sik = secim[0]
                if verilen_sik == s["dogru"]:
                    st.success(f"🎉 Doğru Seçenek: {s['dogru']}! 2025/2026 sınavında tam puan!")
                else:
                    st.error(f"❌ Yanlış Cevap! Doğru Seçenek: {s['dogru']}")
                    if st.button("📕 Hata Defterime Ekle", key=f"sb_err2_{secilen_ders}_{i}"):
                        veri.setdefault("hatalar", []).append({
                            "id": int(random.random() * 100000),
                            "ders": secilen_ders,
                            "konu": secilen_konu,
                            "sebep": "2025/2026 Tahmin Sorusu Yanlışı",
                            "aciklama": s["soru"],
                            "tarih": "Bugün"
                        })
                        kaydet(veri, True)
                        st.info("Hata defterine kaydedildi!")

            with st.expander("💡 Çözümü ve Püf Noktasını Gör"):
                st.markdown(f"**Ayrıntılı Çözüm:**\n{s['cozum']}")
                st.info(f"**Süper Hoca'nın 2025/2026 Sınav Tüyosu:** {s.get('puf', 'Dikkatli okuyun.')}")

            st.divider()

    # TAB 2: YENİ 2025 / 2026 SORULARI ÜRET
    with tab2:
        st.subheader("⚡ 2025 / 2026 Gelecek Soru Simülatörü")
        hedef_yil = st.radio("Hangi yıl için soru üretilsin?", ["2025 ÖSYM Çıkması Muhtemel Soru", "2026 Yeni Müfredat & Beceri Temelli"], horizontal=True)

        if st.button(f"🚀 {secilen_konu} için {hedef_yil} Üret", type="primary", **G):
            with st.spinner("Süper Hoca 2025/2026 soru kalıplarını hesaplıyor..."):
                prompt = (
                    f"{sinav} sınavı için {secilen_ders} dersinin '{secilen_konu}' konusunda {hedef_yil} formatında çok kaliteli, özgün 1 adet çoktan seçmeli soru hazırla.\n"
                    f"A, B, C, D, E şıkları olsun. En altta 'DOĞRU CEVAP', 'AYRINTILI ÇÖZÜM' ve '2025/2026 PÜF NOKTASI' başlıklarını yaz."
                )
                yeni = gemini.gemini_sor(prompt, "Sen ÖSYM soru komisyonunda görevli, geleceğin sınav formatlarını belirleyen uzman bir başyazarsın.")
                st.markdown("### 📝 Yapay Zekanın 2025/2026 Tahmini:")
                st.markdown(yeni)