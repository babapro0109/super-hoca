# -*- coding: utf-8 -*-
"""Performans katmani - sanal RAM onbellegi ve parca yenileme."""

import time
import streamlit as st

try:
    _FRAG = st.fragment
except AttributeError:
    _FRAG = None


def parca(fn):
    """Sadece bu bolumu yeniler, tum sayfayi degil."""
    if _FRAG:
        return _FRAG(fn)
    return fn


def sayac_parca(fn):
    """Saniyelik yenilenen bolum icin."""
    if _FRAG:
        try:
            return _FRAG(run_every=1)(fn)
        except TypeError:
            return _FRAG(fn)
    return fn


def onbellek(anahtar, fn, *a, **k):
    """Agir hesabi RAM'de saklar, ikinci cagrida aninda doner."""
    ad = "_C_" + anahtar
    imza = st.session_state.get("VI", "")
    eski = st.session_state.get(ad)
    if eski and eski[0] == imza:
        return eski[1]
    sonuc = fn(*a, **k)
    st.session_state[ad] = (imza, sonuc)
    return sonuc


def kalici(anahtar, fn, *a, **k):
    """Veri degisse bile saklar. Sabit listeler icin."""
    ad = "_K_" + anahtar
    if ad not in st.session_state:
        st.session_state[ad] = fn(*a, **k)
    return st.session_state[ad]


def gecikmeli_kaydet(kaydet_fn, veri, saniye=2.0):
    """Cok sik kaydetmeyi onler."""
    simdi = time.time()
    son = st.session_state.get("_SK", 0)
    if simdi - son < saniye:
        st.session_state["_BEKLEYEN"] = True
        return False
    st.session_state["_SK"] = simdi
    st.session_state["_BEKLEYEN"] = False
    kaydet_fn(veri, True)
    return True


def bekleyeni_yaz(kaydet_fn, veri):
    if st.session_state.get("_BEKLEYEN"):
        kaydet_fn(veri, True)
        st.session_state["_BEKLEYEN"] = False


def temizle():
    for k in list(st.session_state.keys()):
        if k.startswith("_C_") or k.startswith("_K_"):
            del st.session_state[k]


def durum():
    g = len([k for k in st.session_state if k.startswith("_C_")])
    s = len([k for k in st.session_state if k.startswith("_K_")])
    return {"gecici": g, "kalici": s, "toplam": len(st.session_state),
            "parca": "Aktif" if _FRAG else "Yok (Streamlit eski)"}


def tarayici_ayari():
    """Tarayici tarafinda cizim optimizasyonu."""
    st.markdown("""
<style>
.main .block-container{contain:layout style}
.kart,[data-testid="stMetric"],[data-testid="stExpander"]{
contain:layout paint}
.js-plotly-plot{contain:strict}
[data-testid="stSidebar"]{will-change:auto}
img,canvas{image-rendering:auto}
</style>""", unsafe_allow_html=True)