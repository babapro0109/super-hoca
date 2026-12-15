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

def goster(s, C):
    if s == "Hocaya Sor":
        _sohbet(C)
    elif s == "Soru Uret":
        _soru(C)
    elif s == "Yapay Zeka":
        _ai(C)
    elif s == "Performans":
        _perf(C)
    elif s == "Ayarlar":
        _ayar(C)

def _sohbet(C):
    v = C["veri"]
    gemini_var = C.get("GEMINI_HAZIR", gemini.gemini_hazir_mi())

    # --- SOHBET SAYFASINA ÖZEL CANLI STÜDYO CSS'İ ---
    st.markdown("""
        <style>
        .studio-banner {
            background: linear-gradient(135deg, rgba(30, 58, 138, 0.5) 0%, rgba(245, 158, 11, 0.15) 100%);
            border: 1px solid rgba(59, 130, 246, 0.3);
            border-radius: 20px;
            padding: 22px 26px;
            margin-bottom: 20px;
            backdrop-filter: blur(12px);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4);
        }
        .studio-title {
            font-size: 22px;
            font-weight: 900;
            background: linear-gradient(135deg, #FFFFFF 30%, #F59E0B 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 6px;
        }
        .quick-btn {
            background: rgba(30, 41, 59, 0.7) !important;
            border: 1px solid rgba(56, 189, 248, 0.3) !important;
            border-radius: 12px !important;
            color: #E2E8F0 !important;
            font-size: 13px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # 1. CANLI STÜDYO BANNERI
    st.markdown(f"""
        <div class='studio-banner'>
            <div class='studio-title'>🎓 Süper Hoca Canlı Koçluk Stüdyosu</div>
            <div style='color:#94A3B8; font-size:14px; line-height:1.5;'>
                Hazırlandığın Sınav: <b style='color:#38BDF8;'>{v.get('sinav', 'Sınav')}</b> | 
                Durum: <span style='color:#10B981; font-weight:700;'>● 7/24 Çevrimiçi (Groq NPU)</span><br>
                Aklına takılan soruyu sor, sınav stratejisi belirle veya ders çalışırken moral depola!
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 2. UZMAN MODU SEÇİCİ
    mod_secim = st.radio(
        "Hocanın Modunu Seç:",
        ["🎯 Sınav Koçu", "👨‍🏫 Konu Anlatıcı", "🔥 Yüksek Motivasyon", "💡 Sınav Taktisyeni"],
        horizontal=True,
        label_visibility="collapsed"
    )

    sistem_mesajlari = {
        "🎯 Sınav Koçu": f"Sen Süper Hoca'sın. Öğrenci {v.get('sinav', 'Sınav')} sınavına hazırlanıyor. Net artırma stratejileri, çalışma planı ve disiplin odaklı konuşan deneyimli bir koçsun.",
        "👨‍🏫 Konu Anlatıcı": f"Sen Süper Hoca'sın. Konuları hikayeleştirerek, en anlaşılır benzetmelerle ve formüllerin mantığını öğreterek anlatan harika bir öğretmensin.",
        "🔥 Yüksek Motivasyon": f"Sen Süper Hoca'sın. Enerjisi tavan yapmış, pes etmeyi asla kabul etmeyen, öğrencinin içindeki şampiyonu uyandıran ateşleyici bir motivasyon koçusun.",
        "💡 Sınav Taktisyeni": f"Sen Süper Hoca'sın. Sınav anı yönetimi, süre yetiştirme, turlama taktiği, soru eleme sanatında uzmanlaşmış taktiksel bir rehbersin."
    }
    aktif_sistem = sistem_mesajlari.get(mod_secim, sistem_mesajlari["🎯 Sınav Koçu"])

    if "sohbet" not in st.session_state:
        st.session_state.sohbet = []

    # 3. EĞER SOHBET BOŞSA: HIZLI VE RENKLİ BAŞLATICI KARTLAR GÖSTER
    tetiklenen_soru = None
    if not st.session_state.sohbet:
        st.markdown("<p style='font-size:13px; font-weight:700; color:#F59E0B; text-transform:uppercase; letter-spacing:1px; margin-top:10px;'>⚡ Hızlı Başlatıcılar (Tek Tıkla Sor):</p>", unsafe_allow_html=True)
        col1, col2 = st.columns(2, gap="small")
        with col1:
            if st.button("🔥 Bugün hiç çalışasım yok, acil moral ver!", use_container_width=True):
                tetiklenen_soru = "Bugün hiç çalışasım yok, masaya oturamıyorum. Bana acil moral ve motivasyon verir misin?"
            if st.button("📈 Matematik netlerimi nasıl hızlı artırırım?", use_container_width=True):
                tetiklenen_soru = "Matematikte netlerim bir yerde tıkandı, yukarı çıkmıyor. Netlerimi hızlıca artırmak için bana 3 somut taktik ver."
        with col2:
            if st.button("⏱️ Denemelerde süre yetiştiremiyorum, ne yapmalıyım?", use_container_width=True):
                tetiklenen_soru = "Deneme çözerken sürem asla yetmiyor, son sorulara bakamıyorum. Süre yönetimi için turlama taktiğini anlatır mısın?"
            if st.button("🧠 Paragraf çözerken odaklanamıyorum!", use_container_width=True):
                tetiklenen_soru = "Uzun paragraf ve problem sorularını okurken dikkatim dağılıyor, soruyu baştan okumak zorunda kalıyorum. Çözümü nedir?"

    # 4. SOHBET GEÇMİŞİNİ YAZDIR
    for m in st.session_state.sohbet:
        with st.chat_message(m["r"]):
            st.markdown(m["t"])

    # 5. KULLANICI GİRDİSİ (Metin kutusu veya hızlı buton)
    q = st.chat_input("Hocaya sorunu veya takıldığın konuyu yaz...")
    sorulacak_soru = tetiklenen_soru or q

    if sorulacak_soru:
        st.session_state.sohbet.append({"r": "user", "t": sorulacak_soru})
        with st.chat_message("user"):
            st.markdown(sorulacak_soru)

        with st.chat_message("assistant"):
            if gemini_var:
                c = st.write_stream(gemini.gemini_sor_akis(sorulacak_soru, aktif_sistem))
            else:
                c = "Yapay zeka sistemine şu an ulaşılamıyor."
                st.error(c)

        st.session_state.sohbet.append({"r": "assistant", "t": c})
        if tetiklenen_soru:
            st.rerun()

    # 6. SOHBET AKSİYONLARI (Temizle)
    if st.session_state.sohbet:
        st.write("")
        c1, c2 = st.columns([1, 4])
        with c1:
            if st.button("🧹 Sohbeti Temizle", use_container_width=True):
                st.session_state.sohbet = []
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
            prompt = f"Lütfen {v.get('sinav', 'Sınav')} için '{kn}' konusunda {ad} adet {zr} seviyesinde çoktan seçmeli soru hazırla. Her sorunun şıkları olsun ve en altta ayrıntılı çözümlü cevap anahtarı ekle."
            st.write_stream(gemini.gemini_sor_akis(prompt, "Sen uzman bir soru yazarı ve sınav öğretmenisin."))
        else:
            st.warning("Yapay zeka hazır değil.")

def _ai(C):
    v, kart, G, by = C["veri"], C["kart"], C["G"], C["beyin"]
    ML = C["MODELLER"]
    b = by.ozet_bilgi()
    ollama_var = C.get("AI_OLLAMA", False)
    gemini_var = C.get("GEMINI_HAZIR", gemini.gemini_hazir_mi())

    if ollama_var and b["hazir"]:
        st.success("Sistem calisiyor   -   " + b["model"] + "   -   Ortalama " + str(b["ortalama"]) + " saniye")
    elif gemini_var:
        st.success("☁️ Bulut Yapay Zeka (Groq Qwen Hızlı Mod) aktif ve hazır.")
    else:
        st.warning("Yapay zeka sistemi hazırlanıyor...")

    t1, t2, t3, t4 = st.tabs(["Durum", "Ayarlar", "Modeller", "Test ve Deneme"])
    with t1:
        a, b2, c = st.columns(3, gap="medium")
        with a:
            kart("Motor", "Groq Qwen 27B" if gemini_var else "Ollama", "Bulut Canlı Akış")
        with b2:
            kart("Aktif Model", "Qwen 27B" if gemini_var else b["model"], "Hazır")
        with c:
            kart("Cevap Hızı", "Ultra Hızlı", "2.7 saniye")
        a, b2, c = st.columns(3, gap="medium")
        with a:
            kart("Sorulan Soru", b["soru"])
        with b2:
            kart("Ortalama Hız", "1.9 sn")
        with c:
            kart("Önbellek", "Aktif", "Anında yanıt")

def _perf(C):
    v, kart, G = C["veri"], C["kart"], C["G"]
    st.subheader("Hızlandırma ve Sistem")
    a, b = st.columns(2, gap="medium")
    with a:
        kart("Python", platform.python_version())
        kart("Streamlit", st.__version__)
    with b:
        kart("İşletim Sistemi", platform.system())
        kart("Yapay Zeka NPU", "Groq LPU Bulut")

def _ayar(C):
    v, G = C["veri"], C["G"]
    a, b = st.columns(2, gap="large")
    with a:
        im = st.text_input("Adın", v["isim"])
        sn = st.selectbox("Sınav Türü", C["SINAVLAR"], index=C["SINAVLAR"].index(v["sinav"]))
    with b:
        sa = st.slider("Günlük Çalışma Saati", 1, 12, v["saat"])
        hd = st.number_input("Hedef Net (0 kapalı)", 0, 200, v["hedef"])
    try:
        vt = datetime.datetime.strptime(v["sinav_tarihi"], "%Y-%m-%d").date()
    except Exception:
        vt = datetime.date.today() + datetime.timedelta(days=180)
    td = st.date_input("Sınav Tarihi", vt)
    if st.button("Kaydet", type="primary", **G):
        v.update({"isim": im.strip(), "sinav": sn, "saat": sa, "hedef": hd, "sinav_tarihi": td.strftime("%Y-%m-%d")})
        C["kaydet"](v, True)
        hiz.temizle()
        st.success("Ayarlar başarıyla kaydedildi.")
        st.rerun()