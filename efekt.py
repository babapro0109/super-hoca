from html import escape, unescape
import re

import streamlit as st
import streamlit.components.v1 as bilesen

_CSS = """
<style>
.stApp, [data-testid="stAppViewContainer"] {
    background: var(--sh-zemin);
}
[data-testid="stMainBlockContainer"], .main .block-container {
    max-width: 1180px;
    padding-top: 4.5rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: var(--sh-kenar);
    border-right: 1px solid #ffffff16;
}
[data-testid="stHeader"] { background: var(--sh-zemin); }

p, span, label, li, td, th, button, input, textarea {
    font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
    color: #e4e9f2;
    line-height: 1.6;
}
h1, h2, h3, h4 {
    color: #f0f4fb;
    font-weight: 700;
    line-height: 1.3;
    margin-top: 1.4rem;
    margin-bottom: .7rem;
}

.sh-marka {
    display: flex;
    align-items: center;
    gap: .75rem;
    margin-bottom: 1rem;
}
.sh-simge {
    display: grid;
    place-items: center;
    flex: 0 0 2.5rem;
    height: 2.5rem;
    border-radius: 13px;
    background: var(--sh-vurgu);
    color: #1a1f2e;
    font-weight: 800;
    font-size: .95rem;
}
.sh-marka b { display: block; font-size: 1.25rem; line-height: 1.3; }
.sh-marka small { display: block; color: #9eb0c6; font-size: .75rem; }

.profil, .kart, .kutu, .sh-hero {
    box-sizing: border-box;
    min-width: 0;
    overflow-wrap: anywhere;
    border: 1px solid #ffffff18;
    line-height: 1.6;
    border-radius: 16px;
}
.profil, .kart, .kutu {
    background: var(--sh-panel);
    padding: 1rem 1.2rem;
    margin-bottom: .9rem;
}
.profil { display: grid; gap: .3rem; }
.kart { display: grid; gap: .35rem; }

.profil .p1, .kart .b2 { color: #f0f4fb; font-weight: 700; font-size: 1.1rem; }
.kart .b1 { color: #9eb0c6; font-size: .8rem; text-transform: uppercase; letter-spacing: .4px; }
.kart .b3 { color: #9eb0c6; font-size: .85rem; }
.profil .p2, .profil .p3 { color: #9eb0c6; font-size: .85rem; }
.kutu .k1 { display: block; margin-bottom: .4rem; font-weight: 700; color: #f0f4fb; }

.sh-hero {
    background: linear-gradient(120deg, var(--sh-panel), #38465c);
    padding: clamp(1.2rem, 4vw, 2.2rem);
    margin-bottom: .8rem;
}
.sh-hero small {
    display: inline-block;
    background: #ffffff14;
    color: var(--sh-vurgu);
    border-radius: 20px;
    padding: .25rem .7rem;
    font-size: .8rem;
}
.sh-hero h1 {
    color: #f0f4fb;
    font-size: clamp(1.6rem, 4vw, 2.4rem);
    line-height: 1.2;
    margin: .6rem 0 0;
}
.sh-hero p { color: #9eb0c6; margin: .5rem 0 0; font-size: .9rem; }

[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 9px;
    padding: .35rem .55rem;
}
[data-testid="stSidebar"] [role="radiogroup"] label p {
    white-space: normal;
    overflow-wrap: anywhere;
    line-height: 1.4;
    font-size: .88rem;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #ffffff16;
    box-shadow: inset 3px 0 var(--sh-vurgu);
}
[data-testid="stButton"] button {
    border-radius: 11px;
}
[data-testid="stSidebar"] [data-testid="stButton"] button {
    min-width: 0;
    padding: .4rem .4rem;
}
[data-testid="stExpander"] details { border-radius: 14px; }
[data-testid="stFormSubmitButton"] button { border-radius: 11px; }
[data-testid="stDownloadButton"] button { border-radius: 11px; }

.durum {
    display: flex;
    align-items: center;
    gap: .5rem;
    padding: .5rem .75rem;
    border-radius: 11px;
    background: #ffffff0c;
    font-size: .82rem;
    overflow-wrap: anywhere;
}
.nokta { flex: 0 0 8px; height: 8px; border-radius: 50%; }
.yesil { background: #80dbad; }
.sari { background: #f2cc81; }
.kirmizi { background: #f3a1a6; }

.defter {
    background: repeating-linear-gradient(#fff 0 27px, #e2eaf3 27px 28px);
    color: #171d27;
    border-radius: 14px;
    padding: 1.2rem;
    min-height: 6rem;
    line-height: 28px;
    overflow-wrap: anywhere;
    box-shadow: 0 6px 20px rgba(0,0,0,.35);
}
.defter .bos { color: #596676; font-style: italic; }
.defter .sonuc {
    background: #f9ebbd;
    border-radius: 5px;
    padding: 0 .35rem;
}

#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }
</style>
"""

_ANIM = """
<style>
@media (prefers-reduced-motion: no-preference) {
    @keyframes shGiris {
        from { opacity: .5; transform: translateY(6px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes shKay {
        from { opacity: .5; transform: translateX(-14px); }
        to { opacity: 1; transform: translateX(0); }
    }
    .sh-hero, .sh-marka, .profil { animation: shGiris .3s ease-out; }
    [data-testid="stSidebar"] [role="radiogroup"] { animation: shKay .35s ease-out; }
}
@media (hover: hover) and (prefers-reduced-motion: no-preference) {
    [data-testid="stSidebar"] [role="radiogroup"] label {
        transition: transform .15s ease, background .15s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        transform: translateX(3px);
        background: #ffffff14;
    }
    .kart { transition: border-color .18s ease; }
    .kart:hover { border-color: #ffffff40; }
    .stButton > button { transition: transform .15s ease; }
    .stButton > button:hover { transform: translateY(-1px); }
}
</style>
"""


def _ton(zemin, renk, oran=0.2):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(renk)):
        return zemin
    sonuc = []
    for i in (1, 3, 5):
        a = int(zemin[i:i + 2], 16)
        b = int(renk[i:i + 2], 16)
        sonuc.append(f"{round(a * (1 - oran) + b * oran):02x}")
    return "#" + "".join(sonuc)


def yukle(ana, acik, panel, arka, kenar, hafif=False):
    renk = {
        "zemin": _ton("#2a3443", arka),
        "panel": _ton("#394556", panel),
        "kenar": _ton("#273344", kenar),
        "vurgu": _ton("#bacaff", ana, 0.65),
        "acik": _ton("#e1e9ff", acik, 0.65),
    }
    deg = ";".join(f"--sh-{k}:{v}" for k, v in renk.items())
    css = f"<style>:root{{{deg}}}</style>" + _CSS
    if not hafif:
        css += _ANIM
    st.markdown(css, unsafe_allow_html=True)


def marka(ad="Super Hoca", alt="calisma kocu"):
    metin = (
        '<div class="sh-marka"><span class="sh-simge">SH</span>'
        f"<div><b>{escape(ad)}</b><small>{escape(alt)}</small></div></div>"
    )
    if hasattr(st, "html"):
        st.html(metin)
    else:
        st.markdown(metin, unsafe_allow_html=True)


def profil(isim, seri, sinav, kalan):
    ad = escape(unescape(str(isim or "Ogrenci")))
    sv = escape(unescape(str(sinav)))
    if kalan is None:
        t = "Sinav tarihi secilmedi"
    elif kalan < 0:
        t = "Sinav tarihi gecti"
    elif kalan == 0:
        t = "Sinav bugun"
    else:
        t = f"Sinava {kalan} gun kaldi"
    metin = (
        f'<div class="profil"><span class="p1">{ad}</span>'
        f'<span class="p2">{sv}  |  {escape(str(seri))} gun seri</span>'
        f'<span class="p3">{t}</span></div>'
    )
    if hasattr(st, "html"):
        st.html(metin)
    else:
        st.markdown(metin, unsafe_allow_html=True)


def durum(metin, renk="yesil"):
    renk = renk if renk in ("yesil", "sari", "kirmizi") else "yesil"
    metin = escape(str(metin))
    m = (
        f'<div class="durum"><span class="nokta {renk}"></span>'
        f"<span>{metin}</span></div>"
    )
    if hasattr(st, "html"):
        st.html(m)
    else:
        st.markdown(m, unsafe_allow_html=True)


def baslik(ana, alt=""):
    aciklama = f"<p>{escape(str(alt))}</p>" if alt else ""
    m = (
        '<div class="sh-hero"><small>Super Hoca</small>'
        f"<h1>{escape(str(ana))}</h1>{aciklama}</div>"
    )
    if hasattr(st, "html"):
        st.html(m)
    else:
        st.markdown(m, unsafe_allow_html=True)


def karsilama(b, alt=""):
    baslik(b, alt)


def grup_basligi(ad):
    st.caption(ad)


def donen():
    st.caption("Hazirlaniyor...")


def iskelet(n=3):
    m = '<div class="kart" aria-hidden="true">&nbsp;</div>' * max(0, min(int(n), 6))
    if hasattr(st, "html"):
        st.html(m)
    else:
        st.markdown(m, unsafe_allow_html=True)


def rozet_patlama(isimler):
    adlar = escape(", ".join(map(str, isimler)))
    m = (
        f'<div class="kart"><span class="b1">Yeni rozet</span>'
        f'<span class="b2">{adlar}</span></div>'
    )
    if hasattr(st, "html"):
        st.html(m)
    else:
        st.markdown(m, unsafe_allow_html=True)
    st.balloons()


def defter(metin):
    if not metin:
        return '<div class="defter"><span class="bos">Cozum burada gorunecek...</span></div>'
    y = escape(str(metin)).replace("\r\n", "\n").replace("\r", "\n")
    y = re.sub(r"\*\*(.+?)\*\*", r"\1", y)
    y = re.sub(r"sonu[cç]\s*:", '<strong class="sonuc">SONUC:</strong>',
               y, flags=re.IGNORECASE)
    return '<div class="defter">' + y.replace("\n", "<br>") + "</div>"


def sayac(saniye, panel="#171C28", renk="#A8BCFF", etiket=""):
    sure = max(0, int(saniye))
    zemin = _ton("#394556", panel)
    yazi = _ton("#e1e9ff", renk, 0.65)
    et = escape(str(etiket))
    bilesen.html(f"""
    <style>body{{margin:0;font-family:system-ui,sans-serif}}
    .sa{{background:{zemin};color:{yazi};border-radius:16px;
    padding:22px;text-align:center;overflow-wrap:anywhere}}
    #z{{font-size:clamp(34px,7vw,50px);font-weight:800;
    font-variant-numeric:tabular-nums;line-height:1.2}}
    .el{{color:#9eb0c6;margin-top:8px;font-size:14px}}</style>
    <div class="sa">
        <div id="z" role="timer">00:00</div>
        <div class="el">{et}</div>
    </div>
    <script>
    const bitis=Date.now()+{sure}*1000;
    function g(){{
        const s=Math.max(0,Math.ceil((bitis-Date.now())/1000));
        const p=[Math.floor(s/60)%60,s%60];
        if(s>=3600)p.unshift(Math.floor(s/3600));
        document.getElementById("z").textContent=
            p.map(x=>String(x).padStart(2,"0")).join(":");
        if(s>0)setTimeout(g,1000);
    }}
    g();
    </script>""", height=170)