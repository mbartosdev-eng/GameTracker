# GameTrack: jak to rozjet a otestovat (Windows)

Pořadí: **A** příprava → **B** spuštění → **C** ruční zkouška → **D** Google přihlášení → **E** automatické testy → **F** problémy.
Dělej to popořadě. Přihlášení přes Google (D) řeš až když běží B a C.

---

## A) Příprava

1. Rozbal `gametrack-vse.zip` celý jako složku (pravé tlačítko → Extrahovat vše). Nepřesouvej soubory jednotlivě, jsou tam dva soubory `index.html` a jeden by přepsal druhý.
2. Otevři složku `gametrack-vse\gametrack`. Musí tam být `app.py`, `requirements.txt`, složka `static` a složka `tests`.
3. Klikni do adresního řádku Průzkumníka, smaž text, napiš `powershell` a stiskni Enter. PowerShell se otevře rovnou v téhle složce.
4. Napiš `dir static`. Musí se zobrazit `index.html`, `script.js` a `style.css`. Když ne, zip se špatně rozbalil, vrať se na krok 1.
5. Zjisti, jestli máš Python: `python --version`.
   - Vypíše verzi (3.10 a víc): pokračuj.
   - Nevypíše: zkus `py --version`. Když funguje, piš všude místo `python` příkaz `py`.
   - Nefunguje ani to: nainstaluj Python z python.org a zaškrtni „Add python.exe to PATH“. Pak zavři a znovu otevři PowerShell.

## B) Spuštění serveru

6. `python -m pip install -r requirements.txt`
7. `python app.py`
8. Má se vypsat „Running on http://127.0.0.1:5000“. Okno nech otevřené.
9. V prohlížeči otevři **`http://localhost:5000`** (ne dvojklikem na soubor).

Zastavení serveru: Ctrl+C v okně PowerShellu.

## C) Ruční zkouška bez Googlu

Hláška o nenastaveném přihlášení nahoře je v tomhle kroku v pořádku.

| # | Co udělat | Co má být výsledek |
|---|---|---|
| 1 | Otevři stránku | Vidíš vzhled, hlášku „Knihovna je prázdná“ |
| 2 | Do hledání napiš „elden“ | Objeví se Elden Ring s tlačítkem Přidat |
| 3 | Klikni Přidat | Hra je v knihovně, nahoře „1 her v knihovně“ |
| 4 | Změň stav na Rozehráno | Stav se uloží |
| 5 | Posuň progress na 100 % | Stav se sám změní na Dohráno |
| 6 | Klikni na filtr Dohráno / Chci hrát | Ukáže se jen odpovídající počet her |
| 7 | Napiš poznámku | Po obnovení stránky (F5) tam je |
| 8 | Ozubené kolo → změň pozadí | Barva se změní a po F5 zůstane |
| 9 | V nastavení vypni Poznámky / Hodnocení / Progress | Odpovídající část z karet zmizí |
| 10 | Klikni na ✕ u hry | Hra zmizí z knihovny |
| 11 | Hodnoť hvězdičkami | Bez přihlášení hlásí „Hodnotit můžeš po přihlášení“ |
| 12 | Hledej „nesmysl123“ | Nabídne „Přidat do katalogu“ (bez přihlášení to nepustí) |
| 13 | F12 → záložka Console | Žádné červené chyby |
| 14 | F12 → ikona telefonu | Stránka na úzké šířce nemá vodorovný posuvník |

## D) Přihlášení přes Google

### D1) Nastavení v Google Cloud Console

1. Otevři console.cloud.google.com a přihlas se svým Google účtem.
2. Nahoře vytvoř nový projekt (třeba „GameTrack“).
3. Menu → **APIs & Services → OAuth consent screen**.
   - User type: **External**, název aplikace „GameTrack“, tvůj e-mail jako podpora i kontakt.
   - V části **Test users** přidej e-mail svého účtu a případně druhého účtu na zkoušku. Aplikace je v režimu Testing, jiné účty se nepřihlásí.
4. Menu → **APIs & Services → Credentials → Create Credentials → OAuth client ID**.
   - Application type: **Web application**.
   - **Authorized JavaScript origins**: přidej `http://localhost:5000`. Přesně takhle, bez lomítka na konci.
   - Redirect URI nepotřebuješ.
5. Zkopíruj **Client ID** (končí na `.apps.googleusercontent.com`). Client secret nepotřebuješ.

Změna origins se někdy projeví až po několika minutách.

### D2) Spuštění s přihlášením

V PowerShellu ve složce `gametrack` (nejdřív zastav server přes Ctrl+C):

```
$env:GOOGLE_CLIENT_ID="SEM-VLOZ-SVE-ID.apps.googleusercontent.com"
$env:SECRET_KEY="libovolny-dlouhy-nahodny-retezec"
python app.py
```

Proměnné platí jen pro to jedno okno PowerShellu. Po jeho zavření je nastav znovu.

### D3) Zkouška přihlášení

| # | Co udělat | Co má být výsledek |
|---|---|---|
| 1 | Obnov stránku | Objeví se tlačítko „Přihlásit přes Google“ |
| 2 | Přihlas se | Nahoře tvoje jméno a fotka, ve Network (F12) `POST /api/login` stav 200 |
| 3 | Obnov stránku (F5) | Pořád jsi přihlášený (`/api/me` stav 200) |
| 4 | Ohodnoť hru hvězdičkami | Zobrazí se „Tvoje: x/5“ a průměr hráčů |
| 5 | Klikni na stejnou hvězdičku znovu | Hodnocení se smaže |
| 6 | Vyhledej neexistující hru a klikni Přidat do katalogu | Hra se přidá do katalogu i do knihovny |
| 7 | Přidej hru do knihovny, odhlas se a přihlas znovu | Hra tam pořád je (je uložená na serveru) |
| 8 | Otevři stránku v anonymním okně | Knihovna tam není (host má jen vlastní) |
| 9 | Nejdřív bez přihlášení přidej hru, pak se přihlas | Knihovna z prohlížeče se přenese na účet (jen když jsi na účtu ještě žádnou neměl) |
| 10 | Odhlas se | Jméno zmizí, hodnocení přestane fungovat |
| 11 | Přihlas se druhým účtem a ohodnoť stejnou hru | Průměr se spočítá z obou hodnocení, každý účet vidí své |

## E) Automatické testy (bez Googlu)

V PowerShellu ve složce `gametrack`:

```
python -m pip install pytest
python -m pytest
```

Očekávaný výsledek: `36 passed`. Testy používají dočasnou databázi, tvoje `gametrack.db` se nezmění. Přihlášení přes Google je v nich nahrazené (mock), ověřuje se logika serveru, ne spojení s Googlem.

## F) Nejčastější problémy

| Příznak | Příčina a řešení |
|---|---|
| Holá tlačítka bez vzhledu | Otevíráš soubor dvojklikem místo adresy `http://localhost:5000`, nebo chybí složka `static` |
| „This site can't be reached“ | Server neběží, zkontroluj okno s `python app.py` |
| `python` není rozpoznán | Použij `py`, nebo přeinstaluj Python se zaškrtnutým PATH |
| `pip install` selže | Pošli mi celý text chyby |
| Port 5000 je obsazený | V `app.py` na posledním řádku změň na `app.run(debug=True, port=5001)` a otevři `localhost:5001` (a stejnou adresu přidej do Google origins) |
| Tlačítko Google se neobjeví | Server nemá `GOOGLE_CLIENT_ID` (proměnná se nastavuje v tom samém okně, kde spouštíš server) |
| Chyba `origin_mismatch` | Adresa v Google konzoli není přesně `http://localhost:5000` |
| „Access blocked“ / „app not verified“ | Účet není mezi Test users na obrazovce souhlasu |
| Po přihlášení a F5 jsi odhlášený | Zablokované cookies, zkus jiný prohlížeč nebo anonymní okno |

## G) Co zůstává mimo zkoušku

- Výkon (odezva do 2 s): změř záložkou Lighthouse v DevTools (F12).
- Skutečný telefon: otevři `http://IP-tvého-počítače:5000` ve stejné Wi-Fi (Google přihlášení tak ale nepůjde, origin se liší).
- Nasazení na veřejný hosting: viz `README.md`.
