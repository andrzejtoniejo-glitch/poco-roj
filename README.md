# POCO Rój Studio

Lokalne studio do tworzenia własnych pełnoletnich modelek i towarzyszek AI (18+), napisane w czystym Pythonie 3 + SQLite + HTML/JS (bez ciężkich zależności). Działa na **Poco X6 Pro (Android / Termux)** oraz **Kali Linux / Ubuntu / Debian**.

## Jak uruchomić na komputerze (Kali Linux)

1. Kliknij zielony przycisk **`<> Code`** na górze strony → **`Download ZIP`**.
2. Rozpakuj pobrany plik `poco-roj-main.zip` (prawy przycisk myszy → **Rozpakuj tutaj**).
3. Wejdź do rozpakowanego folderu, kliknij prawym na puste miejsce → **Otwórz terminal tutaj**.
4. Wklej po kolei (każdą linijkę zatwierdź Enterem):

```bash
chmod +x instaluj.sh start.sh app.py
bash instaluj.sh
./start.sh
```

5. Otwórz w przeglądarce: `http://127.0.0.1:8787`

*(Zatrzymanie serwera: `Ctrl` + `C` w terminalu. Kolejne uruchomienie: `./start.sh`.)*

## Jak uruchomić na telefonie (Poco X6 Pro — Termux z F-Droid)

1. Pobierz ZIP ze strony GitHuba (lub sklonuj repozytorium) i zapisz jako **`poco-roj-main.zip`** w folderze **Pobrane / Download**.
2. Zainstaluj **Termux** ze strony **`f-droid.org`** (nie ze Sklepu Play).
3. Otwórz Termuxa i wpisuj po kolei:

```bash
termux-setup-storage
pkg update -y && pkg install -y unzip python
unzip ~/storage/downloads/poco-roj-main.zip -d ~
cd ~/poco-roj-main
chmod +x instaluj.sh start.sh app.py
bash instaluj.sh
./start.sh
```

4. Zostaw Termuxa działającego w tle, otwórz **Chrome** na telefonie i wpisz: `http://127.0.0.1:8787`
5. W menu Chrome (`⋮`) wybierz **Dodaj do ekranu głównego**.

*(Zatrzymanie serwera: przycisk `CTRL` nad klawiaturą w Termuxie + litera `c`.)*
