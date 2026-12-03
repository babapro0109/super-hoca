# -*- coding: utf-8 -*-
import json
import streamlit as st

DOSYA = "veriler.json"


def yukle(varsayilan, hazirlar=()):
    if "V" not in st.session_state:
        try:
            with open(DOSYA, "r", encoding="utf-8") as f:
                d = json.load(f)
            for k, x in varsayilan().items():
                d.setdefault(k, x)
        except Exception:
            d = varsayilan()
        for fn in hazirlar:
            d = fn(d)
        st.session_state.V = d
        st.session_state.VI = ""
    return st.session_state.V


def kaydet(d=None, zorla=False):
    d = d if d is not None else st.session_state.get("V")
    if d is None:
        return
    y = json.dumps(d, sort_keys=True, ensure_ascii=False)
    if not zorla and y == st.session_state.get("VI"):
        return
    st.session_state.VI = y
    try:
        with open(DOSYA, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)
    except Exception:
        pass