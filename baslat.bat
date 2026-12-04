@echo off
title Süper Hoca
cd /d "%~dp0"
".venv\Scripts\python.exe" -m streamlit run uygulama.py
pause