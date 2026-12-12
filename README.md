# GameTrack (Flask + SQLite + přihlášení přes Google)

**▶ Ukázka v prohlížeči:** https://mbartosdev-eng.github.io/GameTracker/

Ukázka běží na GitHub Pages bez serveru: katalog, knihovna, stavy, progress, poznámky, hodnocení i změna pozadí fungují a ukládají se v prohlížeči. Přihlášení přes Google a sdílený katalog s hodnocením ostatních hráčů vyžadují spuštěný server (viz níže).

Dokumentace (Iterace 0, Iterace 1, LAB 3, katalog požadavků) je ve složce [`dokumentace`](dokumentace/).

## Co to umí
- **Katalog her** v databázi (30 her na začátku). Hledáš v něm a přidáváš hry do své knihovny.
- **Hodnocení od hráčů:** každý přihlášený hráč dá hře 1–5 hvězd, u hry se ukazuje průměr a počet hodnocení.
- Když hra v katalogu chybí, přihlášený hráč ji do katalogu přidá.
- **Nastavení:** výběr pozadí a volba, jestli chceš u her vidět progress, hodnocení a poznámky.
- Bez přihlášení se knihovna ukládá jen v prohlížeči, po přihlášení na serveru pod účtem.

## Rychlé spuštění bez serveru
Dvakrát klikni na `index.html` (nebo `static/index.html`). Všechno se ukládá v prohlížeči, přihlášení přes Google tu nefunguje.

## Spuštění se serverem
1. `pip install -r requirements.txt`
2. Proměnné prostředí (PowerShell):
   ```
   $env:GOOGLE_CLIENT_ID="xxxx.apps.googleusercontent.com"
   $env:SECRET_KEY="nejaky-dlouhy-nahodny-retezec"
   ```
3. `python app.py` a otevři http://localhost:5000

## Google Client ID
Google Cloud Console, projekt, obrazovka souhlasu (External, přidej sebe jako testovacího uživatele), Credentials, OAuth client ID, Web application. Do *Authorized JavaScript origins* dej `http://localhost:5000` a adresu z hostingu.

## Databáze
Tabulky `users`, `games` (katalog) a `ratings` (uživatel + hra + hodnocení) jsou v `gametrack.db` (SQLite), vytvoří se samy. Na bezplatných hostinzích se soubor může při restartu smazat, pro ostrý provoz použij trvalý disk nebo PostgreSQL.

## Nasazení
Start command: `gunicorn app:app`. Proměnné `GOOGLE_CLIENT_ID` a `SECRET_KEY` nastav v hostingu.
