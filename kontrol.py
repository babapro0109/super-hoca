import os, sys, urllib.request, urllib.parse

GRUP_ID = "120363417181584915@g.us"
FONNTE_KEY = "iEeG7azhbY3UZqBAXQaE"

def gruba_gonder(mesaj):
    try:
        url = "https://api.fonnte.com/send"
        d = urllib.parse.urlencode({"target": GRUP_ID, "message": mesaj}).encode()
        req = urllib.request.Request(url, data=d, headers={"Authorization": FONNTE_KEY})
        urllib.request.urlopen(req, timeout=15)
        print("GRUBA GONDERILDI!")
    except Exception as e:
        print("Hata:", e)

hatalar = []

for f in ["uygulama.py","gemini.py","sayfa1.py","sayfa2.py",
          "bellek.py","kocluk.py","analiz.py","pratik.py",
          "ekstra.py","kamera.py","beyin.py","hiz.py"]:
    if not os.path.exists(f):
        hatalar.append("Dosya silinmis: " + f)

for f in os.listdir("."):
    if f.endswith(".py") and not f.startswith("__"):
        try:
            with open(f, encoding="utf-8") as fh:
                compile(fh.read(), f, "exec")
        except SyntaxError as e:
            hatalar.append("Kod hatasi: " + f + " satir " + str(e.lineno))

if hatalar:
    mesaj = "SUPER HOCA HATA!\n\n"
    for i, h in enumerate(hatalar, 1):
        mesaj += str(i) + ". " + h + "\n"
    gruba_gonder(mesaj)
    print("HATA BULUNDU!")
    sys.exit(1)
else:
    print("Sistem saglikli.")