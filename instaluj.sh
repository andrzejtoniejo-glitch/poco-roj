#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "=== Instalator POCO Rój Studio (Poco X6 Pro Termux & Linux) ==="

if [[ "${PREFIX:-}" == *"com.termux"* ]]; then
  echo "[1/3] Wykryto środowisko Android Termux (Poco X6 Pro)."
  pkg update -y
  pkg install -y python
else
  echo "[1/3] Wykryto środowisko Linux."
  if ! command -v python3 >/dev/null 2>&1; then
    echo "Błąd: wymagany jest Python 3.10+. Zainstaluj go przez apt/pacman/dnf."
    exit 1
  fi
fi

echo "[2/3] Weryfikacja Pythona i inicjalizacja bazy SQLite..."
python3 --version
python3 -c "import app; app.init_db(); print('Baza danych gotowa:', app.DEFAULT_DB_PATH)"

echo "[3/3] Ustawianie uprawnień wykonywania..."
chmod +x start.sh instaluj.sh app.py

echo ""
echo "Instalacja zakończona sukcesem!"
echo "Uruchom studio komendą: ./start.sh"
echo "Następnie otwórz w przeglądarce na Poco X6 Pro: http://127.0.0.1:8787"
