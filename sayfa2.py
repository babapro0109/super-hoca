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

    # --- NEŞELİ BOT VE CANLI KARAKTER CSS'İ ---
    st.markdown("""
        <style>
        @keyframes bot-salinim {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-8px) rotate(2deg); }
        }
        @keyframes goz-kirp {
            0%, 90%, 100% { transform: scaleY(1); }
            95% { transform: scaleY(0.1); }
        }
        @keyframes anten-isik {
            0%, 100% { box-shadow: 0 0 8px #F59E0B; }
            50% { box-shadow: 0 0 20px #F59E0B, 0 0 30px #EF4444; }
        }
        .bot-kapsayici {
            display: flex;
            align-items: center;
            gap: 20px;
            background: linear-gradient(135deg, rgba(30, 58, 138, 0.45) 0%, rgba(245, 158, 11, 0.15) 100%);
            border: 2px solid rgba(59, 130, 246, 0.35);
            border-radius: 24px;
            padding: 20px 24px;
            margin-bottom: 22px;
            backdrop-filter: blur(14px);
            box-shadow: 0 12px 35px -5px rgba(0, 0, 0, 0.5), inset 0 0 20px rgba(56, 189, 248, 0.1);
        }
        .bot-govde {
            animation: bot-salinim 3s ease-in-out infinite;
            display: flex;
            flex-direction: column;
            align-items: center;
            position: relative;
            min-width: 90px;
        }
        .bot-kep {
            font-size: 28px;
            position: absolute;
            top: -22px;
            right: 12px;
            transform: rotate(15deg);
            filter: drop-shadow(0 4px 8px rgba(0,0,0,0.4));
        }
        .bot-kafa {
            width: 76px;
            height: 64px;
            background: linear-gradient(145deg, #1E293B, #0F172A);
            border: 2px solid #38BDF8;
            border-radius: 20px;
            box-shadow: 0 0 18px rgba(56, 189, 248, 0.4);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            position: relative;
        }
        .bot-anten {
            width: 4px;
            height: 12px;
            background: #38BDF8;
            position: absolute;
            top: -12px;
            border-radius: 2px;
        }
        .bot-anten-top {
            width: 10px;
            height: 10px;
            background: #F59E0B;
            border-radius: 50%;
            position: absolute;
            top: -20px;
            animation: anten-isik 1.5s infinite;
        }
        .bot-ekran {
            width: 60px;
            height: 44px;
            background: #030712;
            border-radius: 12px;
            border: 1px solid rgba(56, 189, 248, 0.3);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 4px;
        }
        .bot-gozler {
            display: flex;
            gap: 14px;
        }
        .bot-goz {
            width: 10px;
            height: 10px;
            background: #38BDF8;
            border-radius: 50%;
            box-shadow: 0 0 8px #38BDF8;
            animation: goz-kirp 4s infinite;
        }
        .bot-agiz {
            width: 22px;
            height: 10px;
            border-bottom: 3px solid #F59E0B;
            border-radius: 0 0 12px 12px;
            box-shadow: 0 2px 4px rgba(245, 158, 11, 0.5);
        }
        .bot-balon {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(245, 158, 11, 0.35);
            border-radius: 18px;
            padding: 14px 18px;
            position: relative;
            flex-grow: 1;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
        }
        .bot-balon:before {
            content: '';
            position: absolute;
            left: -10px;
            top: 50%;
            transform: translateY(-50%);
            border-top: 8px solid transparent;
            border-bottom: 8px solid transparent;
            border-right: 10px solid rgba(245, 158, 11, 0.35);
        }
        .bot-isim {
            font-size: 17px;
            font-weight: 900;
            background: linear-gradient(135deg, #FFFFFF, #F59E0B);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .bot-mesaj {
            color: #E2E8F0;
            font-size: 14px;
            margin-top: 4px;
            line-height: 1.45;
        }
        </style>
    """, unsafe_allow_html=True)

    # 1. NEŞELİ ROBOT HOCA VE GÜLEN GÖZLER KARŞILAMASI
    st.markdown(f"""
        <div class='bot-kapsayici'>
            <div class='bot-govde'>
                <div class='bot-kep'>🎓</div>
                <div class='bot-anten-top'></div>
                <div class='bot-anten'></div>
                <div class='bot-kafa'>
                    <div class='bot-ekran'>
                        <div class='bot-gozler'>
                            <div class='bot-goz'></div>
                            <div class='bot-goz'></div>
                        </div>
                        <div class='bot-agiz'></div>
                    </div>
                </div>
            </div>
            <div class='bot-balon'>
                <div class='bot-isim'>🤖 Süper Bot <span style='font-size:11px; background:#10B981; color:#fff; padding:2px 8px; border-radius:10px; -webkit-text-fill-color:#fff;'>NEŞELİ & HAZIR</span></div>
                <div class='bot-mesaj'>
                    Selam şampiyon! 🌟 Bugün enerjim tavan! <b>{v.get('sinav', 'Sınav')}</b> için aklına takılan ne varsa sor; birlikte çözelim, netleri uçuralım! Hazırım, sorunu patlat! 😄🚀
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 2. HOCA MODU SEÇİCİ
    mod_secim = st.radio(
        "Hocanın Modunu Seç:",
        ["🎯 Sınav Koçu", "👨‍🏫 Konu Anlatıcı", "🔥 Yüksek Motivasyon", "💡 Sınav Taktisyeni"],
        horizontal=True,
        label_visibility="collapsed"
    )

    sistem_mesajlari = {
        "🎯 Sınav Koçu": f"Sen Süper Hoca'sın. Öğrenci {v.get('sinav', 'Sınav')} sınavına hazırlanıyor. Net artırma stratejileri, çalışma planı ve disiplin odaklı konuşan, çok samimi ve neşeli bir koçsun.",
        "👨‍🏫 Konu Anlatıcı": f"Sen Süper Hoca'sın. Konuları hikayeleştirerek, en eğlenceli ve anlaşılır benzetmelerle anlatan güler yüzlü bir öğretmensin.",
        "🔥 Yüksek Motivasyon": f"Sen Süper Hoca'sın. Enerjisi tavan yapmış, asla pes ettirmeyen, 'Sen bu sınavın canına okursun!' diyen ateşleyici neşeli bir motivatörsün.",
        "💡 Sınav Taktisyeni": f"Sen Süper Hoca'sın. Sınav anı yönetimi, süre turlama taktiği, soru eleme tüyoları veren eğlenceli bir rehbersin."
    }
    aktif_sistem = sistem_mesajlari.get(mod_secim, sistem_mesajlari["🎯 Sınav Koçu"])

    if "sohbet" not in st.session_state:
        st.session_state.sohbet = []

    # 3. HIZLI VE RENKLİ BAŞLATICI KARTLAR (SOHBET BOŞSA)
    tetiklenen_soru = None
    if not st.session_state.sohbet:
        st.markdown("<p style='font-size:12px; font-weight:800; color:#F59E0B; text-transform:uppercase; letter-spacing:1px; margin-top:6px;'>⚡ Neşeli Başlatıcılar (Dokun ve Başla):</p>", unsafe_allow_html=True)
        col1, col2 = st.columns(2, gap="small")
        with col1:
            if st.button("🔥 Bugün hiç çalışasım yok, acil neşe ve moral ver!", use_container_width=True):
                tetiklenen_soru = "Bugün hiç çalışasım yok, masaya oturamıyorum. Bana acil neşeli bir moral ve motivasyon verir misin?"
            if st.button("📈 Matematik netlerimi nasıl 10 net artırırım?", use_container_width=True):
                tetiklenen_soru = "Matematikte netlerim tıkandı. Netlerimi hızlıca artırmak için bana 3 pratik taktik ver."
        with col2:
            if st.button("⏱️ Denemelerde süre yetiştiremiyorum, ne yapayım?", use_container_width=True):
                tetiklenen_soru = "Deneme çözerken sürem yetmiyor. Süre yönetimi ve turlama taktiğini en eğlenceli şekilde anlatır mısın?"
            if st.button("🧠 Paragraf çözerken uykum geliyor, dikkatim dağılıyor!", use_container_width=True):
                tetiklenen_soru = "Uzun paragraf ve problem sorularını okurken dikkatim dağılıyor. Buna nasıl son veririm?"

    # 4. SOHBET GEÇMİŞİ (NEŞELİ BOT VE ÖĞRENCİ AVATARLARIYLA)
    for m in st.session_state.sohbet:
        avatar_icon = "🧑‍🎓" if m["r"] == "user" else "🤖"
        with st.chat_message(m["r"], avatar=avatar_icon):
            st.markdown(m["t"])

    # 5. KULLANICI GİRDİSİ
    q = st.chat_input("Süper Bot'a sorunu yaz veya dertleş...")
    sorulacak_soru = tetiklenen_soru or q

    if sorulacak_soru:
        st.session_state.sohbet.append({"r": "user", "t": sorulacak_soru})
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(sorulacak_soru)

        with st.chat_message("assistant", avatar="🤖"):
            if gemini_var:
                c = st.write_stream(gemini.gemini_sor_akis(sorulacak_soru, aktif_sistem))
            else:
                c = "Yapay zeka sistemine şu an ulaşılamıyor."
                st.error(c)

        st.session_state.sohbet.append({"r": "assistant", "t": c})
        if tetiklenen_soru:
            st.rerun()

    # 6. SOHBETİ TEMİZLE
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