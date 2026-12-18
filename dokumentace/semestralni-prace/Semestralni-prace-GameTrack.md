# Architektonická zpráva projektu GameTrack

**Semestrální práce:** Software Engineering, architektonická zpráva projektu (termín 30. 12. 2026)<br>
**Projekt:** GameTrack, webová aplikace pro správu herní knihovny<br>
**Autor:** Matěj Bartoš · **Stav dokumentu:** 18. 12. 2026<br>
**Podklady:** LAB1 (Iterace 0 a Business Case), LAB2 (Iterace 1: plánování, roadmapa a doména), LAB3 (architektura a správa požadavků)

Zpráva spojuje výstupy cvičení LAB1–LAB3 do jednoho celku. Kde se podklady rozcházely, jsou v této zprávě sjednocené a každé zpřesnění je vypsané v kapitole 5.3.

**Odkazy:**
Správa požadavků (GitHub Projects, právo čtení): https://github.com/users/mbartosdev-eng/projects/13<br>
Issues s požadavky: https://github.com/mbartosdev-eng/GameTracker/issues<br>
Repozitář (kód a dokumentace): https://github.com/mbartosdev-eng/GameTracker<br>
Ukázka webu (GitHub Pages, režim bez serveru): https://mbartosdev-eng.github.io/GameTracker/

## 1. Úvod, Business Case a vstupní kontext

### 1.1 Business Case

Hráči mají hry rozházené na více platformách a nemají jedno místo, kde by viděli, co vlastní, co rozehráli, kde skončili a co stojí za to hrát dál. Rozhodování „co hrát“ proto stojí na paměti a náhodných recenzích. GameTrack je webová aplikace, která hráči dává jedno místo pro přehled všech jeho her, postup v nich, poznámky a hodnocení.

Hlavní hodnota je ve spojení osobní knihovny se sdíleným katalogem: hráč si vede stav, progress a poznámky u svých her a zároveň vidí, jak hry hodnotí ostatní hráči (průměr a počet hodnocení), takže se rychleji rozhodne, co hrát dál. Katalog společně rozšiřují přihlášení hráči. Přihlášení probíhá přes účet Google bez vlastních hesel; kdo se přihlásit nechce, může aplikaci používat jako host s knihovnou uloženou jen v prohlížeči. Cílovou skupinou jsou hráči, kteří hrají víc her současně nebo mají velký „backlog“ nedohraných her.

**Role a aktéři:** *Host* (nepřihlášený hráč: hledá v katalogu, spravuje knihovnu v prohlížeči), *Přihlášený hráč* (navíc hodnotí hry, přidává hry do katalogu a má knihovnu na serveru) a externí služba *Google* (přihlášení).

### 1.2 Byznysové a systémové požadavky

Byznysové požadavky z Iterace 0 jsou cíle projektu; v celé zprávě se na ně odkazuje zkratkou BR1–BR7.

| ID | Byznysový požadavek (cíl projektu) | Jak ho systém naplňuje |
|---|---|---|
| BR1 | Aplikace poskytne hráči jedno místo pro přehled všech jeho her. | Knihovna s počítadlem her a dohraných her |
| BR2 | Hráč bude moct sledovat postup (stav, progress), psát poznámky a hodnotit hry. | Stav, progress 0–100 %, poznámka a hodnocení 1–5 u každé hry |
| BR3 | Hráč se bude moct rychle rozhodnout, co hrát dál. | Filtr podle stavu, průměr hodnocení hráčů |
| BR4 | Aplikace bude mít sdílený katalog her, který společně rozšiřují a hodnotí hráči. | Katalog v databázi, přidávání a hodnocení jen pro přihlášené |
| BR5 | Hráč si přizpůsobí vzhled aplikace a zobrazené údaje. | Výběr pozadí (6 motivů, vlastní barva nebo obrázek), přepínače údajů |
| BR6 | Přihlášení bude jednoduché a bezpečné, bez vlastních hesel. | Google Identity Services, ověření tokenu na serveru, podepsaná session |
| BR7 | Projekt půjde dodávat po iteracích, MVP musí být dokončitelné v rámci semestru. | Scrum s týdenními sprinty, MVP hotové v listopadu |

Systémové požadavky z Iterace 0 (funkční F1–F12 a nefunkční NF1–NF5) byly v LAB3 rozpracovány do měřitelného katalogu s ID GT-U, GT-F, GT-S a GT-N (kapitola 4). Tabulka ukazuje, kam se každý původní požadavek promítl:

| Iterace 0 | Původní znění (zkráceně) | Katalog (kap. 4) | Cíl |
|---|---|---|---|
| F1 | Přihlášení a odhlášení přes Google | GT-U07, GT-F01 | BR6 |
| F2 | Vyhledání hry v katalogu podle názvu | GT-U01, GT-F02 | BR3, BR4 |
| F3 | Přidání nové hry do katalogu (přihlášený) | GT-F03 | BR4 |
| F4 | Přidání a odebrání hry v knihovně | GT-F06 | BR1 |
| F5–F7 | Stav, progress 0–100 %, poznámka | GT-U02, GT-U04, GT-F07 | BR2 |
| F8 | Hodnocení 1–5, průměr a počet hodnocení | GT-U05, GT-F04, GT-F05 | BR2, BR3 |
| F9 | Filtrování knihovny podle stavu | GT-U03, GT-F09 | BR3 |
| F10–F11 | Pozadí, zapnutí a vypnutí zobrazených údajů | GT-U06, GT-F10 | BR5 |
| F12 | Knihovna přihlášeného na serveru, hosta v prohlížeči | GT-F08 | BR1, BR6 |
| NF1 | Použitelnost, responzivní web | GT-N04 | BR1 |
| NF2 | Bezpečnost (ověření tokenu, session, validace) | GT-N03, GT-F01, GT-S04 | BR6 |
| NF3 | Odezva stránek do 2 s | GT-N01, GT-N02 | BR3 |
| NF4 | Spustitelnost podle README | GT-S01, GT-S05 | BR7 |
| NF5 | Rozšiřitelnost (přechod na PostgreSQL) | GT-S02, GT-N05 | BR4, BR7 |

### 1.3 Technologický a organizační rámec

| Vrstva | Technologie | Poznámka |
|---|---|---|
| Frontend | HTML, CSS, JavaScript bez frameworku a bez build kroku | `static/index.html`, `script.js`, `style.css` |
| Backend | Python 3.10+ a Flask (REST API, session cookie), `requests`, `google-auth` | jeden soubor `app.py`, testy `pytest` |
| Databáze | SQLite (soubor `gametrack.db`) | návrh umožňuje přechod na PostgreSQL |
| Přihlášení | Google Identity Services (OpenID Connect, ID token) | token se ověřuje na serveru |
| Nasazení | `gunicorn app:app` na hostingu (Render, PythonAnywhere) | připraveno, zatím nenasazeno; ukázka na GitHub Pages |
| Verzování a správa požadavků | Git, GitHub, GitHub Issues + Projects | repozitář `GameTracker` |

**Dokumentování:** dokumentace se píše v Markdownu v Obsidianu a stejné soubory jsou ve složce `dokumentace/` v repozitáři. Diagramy jsou kreslené jako kód (Mermaid, Graphviz) a exportované do PNG, aby šly verzovat spolu s textem. Každý požadavek má issue na GitHubu, katalog je navíc exportovaný v `requirements.csv`.

**Způsob práce (Scrum):** projekt dělá jeden autor, který zastává role Product Ownera, Scrum Mastera i vývojáře. Product backlog tvoří issues seřazené podle priority MoSCoW. Sprint trvá 1 týden: na začátku se vyberou položky z backlogu, na konci se ukáže funkční přírůstek a proběhne krátká retrospektiva. **Definition of Done:** funkce funguje, je ověřená testem nebo proklikem, je uložená v Gitu a popsaná v dokumentaci.

### 1.4 Onboardingový kontext (Iterace 0)

Shrnutí pro nového člena týmu, aby se v projektu zorientoval do jednoho dne:

1. **Co to je:** webová aplikace pro herní knihovnu se sdíleným katalogem a hodnocením (kap. 1.1). Ukázka bez serveru: https://mbartosdev-eng.github.io/GameTracker/
2. **Kde co je:** v repozitáři `GameTracker` je `app.py` (backend), `static/` (frontend), `tests/test_api.py` (36 testů), `dokumentace/` (Iterace 0, Iterace 1, LAB3, tato zpráva, `requirements.csv`, `TESTOVANI.md`).
3. **Jak spustit:** `pip install -r requirements.txt`, nastavit `GOOGLE_CLIENT_ID` a `SECRET_KEY`, spustit `python app.py` a otevřít http://localhost:5000. Bez serveru stačí otevřít `index.html`.
4. **Jak ověřit, že funguje:** `pytest` (36 testů) a ruční scénáře v `TESTOVANI.md`.
5. **Kde jsou úkoly:** GitHub Projects „GameTrack: požadavky“ (odkaz výše); každý požadavek má štítky typ, priorita, komponenta a stav.
6. **Pravidla:** tajemství (`GOOGLE_CLIENT_ID`, `SECRET_KEY`) a databáze se nikdy necommitují (`.gitignore`); hotovo je až to, co splňuje Definition of Done.

## 2. Plán realizace a doménový základ

### 2.1 Přístup k realizaci a roadmapa

| | Waterfall (lineární) | Cyklický přístup (Scrum) |
|---|---|---|
| Princip | Fáze za sebou: požadavky → návrh → implementace → testy → nasazení | Krátké cykly (sprinty), v každém vzniká funkční přírůstek |
| Změny požadavků | Drahé, vracejí se k předchozím fázím | Běžné, řeší se v dalším sprintu |
| Zpětná vazba | Až na konci | Na konci každého sprintu |
| Vhodné, když | Požadavky jsou pevné a známé předem | Požadavky se vyvíjejí a projekt jde dodávat po částech |

**Volba: cyklický přístup (Scrum, sprinty po 1 týdnu).** Požadavky se během projektu skutečně měnily (původně import ze Steam API, pak vlastní sdílený katalog s hodnocením a přihlášením přes Google), projekt dělá jeden člověk a MVP musí být hotové v rámci semestru (BR7). Waterfall by takovou změnu směru nezvládl bez přepracování celého návrhu.

![Obrázek 1: roadmapa projektu (skutečný průběh)](diagrams/roadmap.png)

*Obrázek 1: roadmapa projektu (skutečný průběh)*

**Komentář.** Roadmapa ukazuje skutečný průběh projektu podle cvičení. Po Iteraci 0 vzniklo MVP (úkoly K-01 až K-08), v LAB2 dokumentace, kanban a UML, v LAB3 architektura a katalog požadavků na GitHubu. Oproti plánu z Iterace 1 se měření odezvy a nasazení (K-13, K-14) přesunuly až za semestr, protože Sprint 3 zabrala práce na LAB3 (viz kap. 5.3). Červená svislá čára je dnešní datum.

### 2.2 Přehled úkolů (Kanban)

Kanban má sloupce **Backlog → To Do → In Progress → Done**. Vychází ze 17 úkolů z LAB2, které jsou doplněné o úkoly vzniklé v LAB3 a semestrální práci (K-18 až K-21). Sloupec „Požadavky“ odkazuje na katalog z kapitoly 4, sloupec „Komponenta“ na komponentovou architekturu (obr. 10).

| ID | Úkol | Sloupec | Požadavky | Komponenta |
|---|---|---|---|---|
| K‑01 | Návrh a vytvoření databáze (users, games, ratings) | Done | GT-S02, GT-F08 | Databáze |
| K‑02 | Vyhledávání her v katalogu podle názvu | Done | GT-U01, GT-F02 | Katalog modul, UI modul |
| K‑03 | Přidání nové hry do sdíleného katalogu (jen přihlášený) | Done | GT-F03 | Katalog modul |
| K‑04 | Knihovna: přidání a odebrání hry, stav, progress, poznámka | Done | GT-U02, GT-U04, GT-F06, GT-F07 | UI modul, Knihovna modul |
| K‑05 | Filtrování knihovny podle stavu | Done | GT-U03, GT-F09 | UI modul |
| K‑06 | Hodnocení her 1–5, průměr a počet hodnocení | Done | GT-U05, GT-F04, GT-F05 | Hodnocení modul |
| K‑07 | Přihlášení a odhlášení přes Google, ověření tokenu na serveru | Done | GT-U07, GT-F01, GT-N03 | Auth klient, Auth modul |
| K‑08 | Nastavení: pozadí a zobrazené údaje | Done | GT-U06, GT-F10 | UI modul, Lokální úložiště |
| K‑09 | Dokumentace Iterace 1 (kanban, roadmapa, UML) | Done | DoD | dokumentace |
| K‑10 | Testovací scénáře (`TESTOVANI.md`) a automatické testy (36) | Done | DoD | všechny |
| K‑11 | Ověření spuštění podle README v čistém prostředí | Done | GT-S01 | Backend |
| K‑12 | Projekt na GitHubu a ukázka na GitHub Pages | Done | GT-S04 | Frontend |
| K‑18 | Architektura systému (workflow, action, komponenty, integrace) | Done | všechny | dokumentace |
| K‑19 | Katalog požadavků v GitHub Issues a Projects (29 issues) | Done | všechny | dokumentace |
| K‑21 | Vlastní barva a obrázek pozadí | Done | GT-U06, GT-F10 | UI modul, Lokální úložiště |
| K‑20 | Semestrální architektonická zpráva | In Progress | všechny | dokumentace |
| K‑13 | Změřit načtení stránky a odezvu API | To Do | GT-N01, GT-N02 | Frontend, Katalog modul |
| K‑14 | Nasazení na hosting (gunicorn, trvalý disk, zálohy) | To Do | GT-S05, GT-N03 (Secure cookie) | Hosting |
| K‑15 | Řazení knihovny (hodnocení, progress, název) | Backlog | GT-F11 | UI modul |
| K‑16 | Přepnutí databáze na PostgreSQL | Backlog | GT-S02, GT-N05 | Databáze |
| K‑17 | Import her ze Steam Web API | Backlog | GT-F12 | Integrace |

Shrnutí: 15 úkolů je hotových, 1 rozpracovaný, 2 připravené (To Do) a 3 v backlogu. Otevřené úkoly přesně odpovídají požadavkům, které v katalogu ještě nejsou ve stavu *Otestováno* (nasazení, měření výkonu, rozšíření), takže kanban a katalog požadavků ukazují stejný stav projektu.

### 2.3 Doménový model a klíčové třídy (UML)

![Obrázek 2: doménový model (UML diagram tříd)](diagrams/classes.png)

*Obrázek 2: doménový model (UML diagram tříd)*

| Třída | Klíčové atributy | Uložení | Vazby |
|---|---|---|---|
| User | `sub` (ID z Googlu), `email`, `name`, `picture`, `library` | tabulka `users` | vlastní 0..* LibraryEntry, hodnotí 0..* Rating |
| Game | `id`, `title`, `genre`; odvozené průměr a počet hodnocení | tabulka `games` (sdílený katalog) | má 0..* Rating, odkazuje na ni 0..* LibraryEntry |
| Rating | `userSub`, `gameId`, `value` 1–5 | tabulka `ratings`, jedno hodnocení na dvojici uživatel + hra | patří k 1 User a 1 Game |
| LibraryEntry | `id`, `gameId`, `title`, `status`, `progress` 0–100, `note` | JSON ve sloupci `users.library`; host v `localStorage` | součást knihovny User, odkazuje na 1 Game |
| Settings | `background`, `customColor`, `customImage`, `showProgress`, `showRating`, `showNote` | jen `localStorage` prohlížeče | bez vazby na server, platí pro hosta i přihlášeného |

Hodnoty `status`: `want` (Chci hrát), `playing` (Rozehráno), `done` (Dohráno), `hold` (Odloženo).

**Hlavní funkcionality** (více než 4) a jejich vazba na třídy a rozhraní:

| # | Funkcionalita | Třídy | Rozhraní (endpointy) | Požadavky |
|---|---|---|---|---|
| 1 | Přihlášení a odhlášení přes Google | User | `POST /api/login`, `POST /api/logout`, `GET /api/me` | GT-U07, GT-F01 |
| 2 | Vyhledání hry a přidání do katalogu | Game | `GET /api/catalog`, `POST /api/catalog` | GT-U01, GT-F02, GT-F03 |
| 3 | Správa knihovny (stav, progress, poznámka, filtr) | User, LibraryEntry | `PUT /api/library` | GT-U02–U04, GT-F06–F09 |
| 4 | Hodnocení hry a průměr hráčů | Rating, Game | `PUT /api/rate` | GT-U05, GT-F04, GT-F05 |
| 5 | Nastavení vzhledu a zobrazených údajů | Settings | jen prohlížeč (`localStorage`) | GT-U06, GT-F10 |

![Obrázek 3: základní workflow hráče](diagrams/workflow_hrac.png)

*Obrázek 3: základní workflow hráče*

**Komentář.** Základní workflow z LAB2 ukazuje cestu hráče aplikací a místa, kde rozhoduje přihlášení: host má knihovnu jen v prohlížeči, přidávat hry do katalogu a hodnotit smí jen přihlášený hráč. V kapitole 3 je toto workflow rozpracované do tří procesů se swimlanes (W1–W3) a sekvenčních diagramů; sekvenční diagram hodnocení z LAB2 je nahrazen podrobnějším obrázkem 8.

## 3. Návrh architektury systému

Architektura je popsána čtyřmi pohledy: workflow (procesy), action (interakce a stavy), komponentový a integrační. Navazuje na doménový model a workflow z kapitoly 2. Diagramy odpovídají skutečné implementaci (Flask backend, SQLite, statický frontend v JavaScriptu).

### 3.1 Systémová architektura (behaviorální pohled)

#### 3.1.1 Workflow: hlavní byznys procesy

Systém podporuje tři hlavní procesy, každý je zakreslen se třemi swimlanes: *Hráč*, *Frontend* (prohlížeč) a *Backend + databáze*.

![Obrázek 4: W1, vyhledání hry a správa knihovny](diagrams/workflow1.png)

*Obrázek 4: W1, vyhledání hry a správa knihovny*

**Komentář.** Hráč zadá aspoň dva znaky a frontend po 300 ms odešle hledání. Backend vrátí nejvýše 50 her s průměrem a počtem hodnocení. Pokud hra v seznamu je, hráč ji přidá do knihovny (stav Chci hrát, 0 %); knihovna hosta se ukládá do localStorage, knihovna přihlášeného navíc na server (PUT /api/library). Pokud hra chybí, proces pokračuje procesem W2. Změny stavu, progressu a poznámky se ukládají s odezvou 500 ms.

![Obrázek 5: W2, přidání nové hry do sdíleného katalogu](diagrams/workflow2.png)

*Obrázek 5: W2, přidání nové hry do sdíleného katalogu*

**Komentář.** Hru do katalogu smí přidat jen přihlášený hráč. Backend ověří session a název (1–80 znaků) a hru vloží bez duplicit (nerozlišuje se velikost písmen). Nepřihlášený hráč dostane hlášení a může se přihlásit. Nová hra se následně zobrazí ve výsledcích a hráč ji přidá do knihovny (W1).

![Obrázek 6: W3, hodnocení hry](diagrams/workflow3.png)

*Obrázek 6: W3, hodnocení hry*

**Komentář.** Hodnotit smí jen přihlášený hráč. Kliknutí na stejnou hvězdičku jako dosud pošle hodnotu 0, což hodnocení zruší. Backend ověří session a rozsah 0–5 (jinak vrátí 400 nebo 404), hodnocení uloží, přepíše nebo smaže a následně se spočítá průměr a počet hodnocení, které frontend zobrazí.

#### 3.1.2 Action: interakce a stavy

```mermaid
sequenceDiagram
  autonumber
  actor Hráč
  participant FE as Frontend (script.js)
  participant G as Google
  participant BE as Backend (Flask)
  participant DB as SQLite
  Hráč->>FE: Otevře aplikaci
  FE->>BE: GET /api/config
  BE-->>FE: clientId
  FE->>G: Načte skript gsi/client, zobrazí tlačítko Google
  Hráč->>G: Vybere účet a potvrdí
  G-->>FE: ID token (JWT)
  FE->>BE: POST /api/login {credential}
  BE->>G: Stáhne veřejné klíče Google (HTTPS, JSON, ukládají se do cache)
  G-->>BE: veřejné klíče
  BE->>BE: Ověří podpis, platnost a audience (GOOGLE_CLIENT_ID)
  alt token platný
    BE->>DB: INSERT ... ON CONFLICT DO UPDATE (users: sub, e-mail, jméno, foto)
    BE-->>FE: 200 + profil + knihovna, nastaví podepsanou session cookie
    FE-->>Hráč: Zobrazí jméno a fotku
  else token neplatný
    BE-->>FE: 401 Neplatný Google token
    FE-->>Hráč: Hlášení o nepovedeném přihlášení
  end
```

*Obrázek 7: sekvenční diagram, přihlášení přes Google*

**Komentář.** Frontend si od backendu vyžádá `clientId`, načte skript Google Identity Services a po výběru účtu dostane ID token (JWT). Token pošle na `POST /api/login`. Backend stáhne veřejné klíče Google (knihovna je ukládá do cache), lokálně ověří podpis, platnost a audience (`GOOGLE_CLIENT_ID`) a uživatele uloží nebo aktualizuje v tabulce `users`. Odpověď nastaví podepsanou session cookie. Při neplatném tokenu vrací backend 401.

```mermaid
sequenceDiagram
  autonumber
  actor Hráč
  participant FE as Frontend (script.js)
  participant BE as Backend (Flask)
  participant DB as SQLite
  Hráč->>FE: Klikne na hvězdičku (1–5)
  alt hráč není přihlášen
    FE-->>Hráč: Hodnotit můžeš po přihlášení
  else hráč je přihlášen
    Note over FE: stejná hodnota => pošle 0
    FE->>BE: PUT /api/rate {game_id, rating} + session cookie
    BE->>BE: Ověří session a rozsah 0–5
    alt neplatná data
      BE-->>FE: 400 Neplatná data
    else hra neexistuje
      BE-->>FE: 404 Hra neexistuje
    else platné
      BE->>DB: INSERT OR REPLACE / DELETE (ratings)
      BE-->>FE: 200 ok
      FE->>BE: GET /api/catalog?ids=...
      BE->>DB: AVG(rating), COUNT(rating), moje hodnocení
      BE-->>FE: průměr, počet, mine
      FE-->>Hráč: Zobrazí „Tvoje: x/5“ a průměr hráčů
    end
  end
```

*Obrázek 8: sekvenční diagram, hodnocení hry*

**Komentář.** Diagram ukazuje reakce systému na podnět „klik na hvězdičku“ včetně chybových větví (nepřihlášený hráč, neplatná data 400, neexistující hra 404). Po úspěšném uložení si frontend vyžádá aktuální průměr a počet hodnocení (`GET /api/catalog?ids=`), které databáze spočítá agregací (AVG, COUNT).

```mermaid
stateDiagram-v2
  direction LR
  [*] --> VKnihovne : přidání hry z katalogu
  state "Hra v knihovně" as VKnihovne {
    direction LR
    [*] --> want
    want : Chci hrát
    playing : Rozehráno
    done : Dohráno
    hold : Odloženo
    want --> playing : progress > 0 %
    want --> done : progress = 100 %
    playing --> done : progress = 100 %
    playing --> hold : ruční volba
    hold --> playing : ruční volba
    done --> playing : ruční volba
  }
  VKnihovne --> [*] : odebrání hry
```

*Obrázek 9: stavový diagram hry v knihovně*

**Komentář.** Hra vstupuje do knihovny ve stavu *Chci hrát*. Stav se mění automaticky podle progressu (progress > 0 % přepne *Chci hrát* na *Rozehráno*, progress 100 % nastaví *Dohráno*) nebo ručně volbou v rozbalovací nabídce, která dovoluje přejít do libovolného stavu; ruční volba *Dohráno* nastaví progress na 100 %. Hru lze ze všech stavů odebrat z knihovny.

### 3.2 Komponentová architektura (strukturální pohled)

![Obrázek 10: komponentový diagram](diagrams/component.png)

*Obrázek 10: komponentový diagram*

Systém je rozdělen na tři vrstvy: frontend v prohlížeči, backend (Flask) a databázi SQLite. Backendové moduly jsou logické celky, fyzicky jsou v jednom souboru `app.py`, který také servíruje statické soubory frontendu (`GET /`).

| Komponenta | Odpovědnost | Rozhraní (interfaces) |
|---|---|---|
| UI modul | Vykreslení karet knihovny, výsledků hledání, filtrů a nastavení; zpracování akcí hráče a automatika stavu a progressu. | DOM události; volá API klient, Auth klient a lokální úložiště |
| Lokální úložiště | Knihovna hosta (klíč `gt-lib`) a nastavení vzhledu (`gt-settings`). | Web Storage API (localStorage), JSON |
| API klient | Komunikace s backendem, převod chyb serveru na hlášení hráči. | `fetch`, REST / JSON, session cookie |
| Auth klient | Zobrazení tlačítka Google a získání ID tokenu. | Google Identity Services (JavaScript), callback → `POST /api/login` |
| Auth modul | Ověření Google tokenu, vytvoření a zrušení session, profil přihlášeného. | `GET /api/config`, `POST /api/login`, `POST /api/logout`, `GET /api/me` |
| Katalog modul | Vyhledání her, přidání nové hry, výpočet průměru a počtu hodnocení. | `GET /api/catalog?q=` nebo `?ids=`, `POST /api/catalog` {title, genre} |
| Hodnocení modul | Uložení, přepsání a smazání hodnocení uživatele. | `PUT /api/rate` {game_id, rating 0–5} |
| Knihovna modul | Uložení knihovny přihlášeného uživatele (nejvýše 1 MB). | `PUT /api/library` [seznam položek] |
| Databáze (SQLite) | Trvalé uložení dat: `users` (sub, email, name, picture, library), `games` (id, title, genre), `ratings` (sub, game_id, rating 1–5). | SQL přes modul `sqlite3`; soubor `gametrack.db` |


### 3.3 Integrační architektura (okolí systému)

![Obrázek 11: integrační diagram (C4 Container a okolí systému)](diagrams/integration.png)

*Obrázek 11: integrační diagram (C4 Container a okolí systému)*

| Tok dat | Protokol | Formát | Účel |
|---|---|---|---|
| Hráč → Frontend | HTTPS (v produkci), prohlížeč | HTML, CSS, JavaScript | Používání aplikace |
| Frontend ↔ Backend | REST přes HTTPS, session cookie | JSON | Katalog, hodnocení, knihovna, přihlášení |
| Frontend → Google Identity Services | načtení skriptu `accounts.google.com/gsi/client`; výstupem je ID token (OpenID Connect) | JavaScript, JWT | Přihlášení hráče |
| Backend → Google | HTTPS GET veřejných klíčů Google (knihovna google-auth) | JSON | Ověření podpisu ID tokenu |
| Frontend → Google Fonts | HTTPS | CSS, písmo | Písmo Rubik |
| Backend → SQLite | SQL, lokální soubor | relační tabulky | Trvalé uložení dat |
| Backend → Steam Web API (plán) | REST přes HTTPS | JSON | Import her ze Steamu; v MVP se neimplementuje (GT-F12, Won't) |

**Komentář.** Systém integruje jen jednu externí službu s přímým vlivem na funkčnost, Google (přihlášení). Backend nikdy neposílá token zpět Googlu, ověřuje ho lokálně pomocí veřejných klíčů. Platební brána, e-mail a webhooky se nepoužívají. Pro produkční nasazení je připravené spuštění pod `gunicorn app:app` na hostingu (např. Render, PythonAnywhere) s konfigurací v proměnných prostředí (`GOOGLE_CLIENT_ID`, `SECRET_KEY`, `DB_FILE`); v rámci LAB 3 se na hosting zatím nenasazovalo.


## 4. Specifikace a správa požadavků

### 4.1 Návrh správy požadavků

**Zvolený nástroj: GitHub Issues + GitHub Projects.** Zdůvodnění: zdrojový kód projektu je už verzovaný na GitHubu (Iterace 0), takže každý požadavek je jako issue přímo u kódu a lze ho propojit s commity a pull requesty (`Closes #12`). Je zdarma a stačí jednomu vývojáři, štítky (labels) pokryjí typ, prioritu, komponentu a stav, a Project nabídne tabulku i kanban pohled pro sprinty. Alternativy: Jira je pro projekt jednoho autora zbytečně těžká, Trello a Notion nemají vazbu na kód.

**Životní cyklus požadavku:**

| Stav | Podmínka přechodu |
|---|---|
| Návrh | Požadavek je zapsán (ID, název, popis, typ). |
| Schváleno | Má akceptační kritéria, prioritu MoSCoW a komponentu; je v backlogu. |
| V realizaci | Je vybrán do sprintu a vývojář na něm pracuje. |
| Otestováno | Akceptační kritéria jsou ověřena automatickým nebo ručním testem. |
| Hotovo | Splňuje Definition of Done z Iterace 0: funkce funguje, je uložená v Gitu a popsaná v dokumentaci. |

Stav *Návrh* lze ukončit také zamítnutím (štítek `stav:zamitnuto`).

**Evidované atributy a jejich umístění v nástroji:**

| Atribut | Hodnoty | Umístění v GitHubu |
|---|---|---|
| ID | GT-U01, GT-F01, GT-S01, GT-N01 | začátek názvu issue |
| Název a popis | stručný název a text požadavku (user story nebo „Systém musí…“) | název a tělo issue |
| Typ | Uživatelský, Funkční, Systémový, Nefunkční | štítek `typ:*` |
| Priorita | MoSCoW: Must, Should, Could, Won't | štítek `prio:*` |
| Komponenta | UI, Auth, Katalog, Hodnocení, Knihovna, Databáze, Backend, Frontend, Hosting | štítek `komp:*` |
| Stav | viz životní cyklus | štítek `stav:*` (v Projectu filtr `label:stav:…`) |
| Akceptační kritéria / měřitelná hodnota | ověřitelná podmínka splnění | tělo issue |
| Vazba a ověření | business požadavek BR1–BR7 a test, který požadavek ověřuje | tělo issue |


### 4.2 Nastavení nástroje

1. Na GitHubu je veřejný repozitář `GameTracker` (veřejný repozitář je čitelný komukoli s odkazem).
2. Skript `import_issues.py` (součást odevzdání) vytvoří štítky `typ:*`, `prio:*`, `komp:*`, `stav:*` a jedno issue na každý požadavek z `requirements.csv`.
3. V záložce Projects je založen veřejný Project „GameTrack: požadavky“ v pohledu Table se sloupci Status a Labels; obsahuje všech 29 issues (skript je umí přidat parametrem `--project`).

**Odkaz do nástroje (právo čtení):** https://github.com/users/mbartosdev-eng/projects/13<br>
Issues v repozitáři: https://github.com/mbartosdev-eng/GameTracker/issues<br>
Ukázka webu: https://mbartosdev-eng.github.io/GameTracker/

### 4.3 Katalog požadavků

Stav k 18. 12. 2026. *Otestováno* znamená, že akceptační kritéria ověřují automatické testy (36 testů v `pytest`) nebo proklik v prohlížeči; stav *Hotovo* se nastaví až po zápisu do dokumentace (Definition of Done). Požadavky jsou ve stavu *V realizaci*, pokud je část ověření ještě otevřená (reálné přihlášení přes Google, příznak Secure u cookie, ověření ve více prohlížečích).

**Testování proběhlo bez hostingu.** Aplikace nebyla nasazena na produkční server; backend běžel lokálně (`python app.py` na http://localhost:5000 s databází SQLite v souboru na disku) a ověřoval se 36 automatickými testy (`pytest`) a proklikem v prohlížeči (Chromium, šířka 1100 px i 375 px). Frontend byl navíc vyzkoušen jako statická ukázka na GitHub Pages v režimu bez serveru (katalog, knihovna a hodnocení jen v prohlížeči). Požadavky vázané na nasazení (GT-S05 nasazení a zálohování, GT-N01 rychlost načtení, GT-N02 a GT-N05 zátěž, příznak Secure u cookie v GT-N03) proto zatím nejsou otestované a mají stav *Schváleno* nebo *V realizaci*.

#### Uživatelské požadavky (7)

| ID | Požadavek | Akceptační kritéria / měřitelná hodnota | MoSCoW | Komponenta | Stav | Vazba |
|---|---|---|---|---|---|---|
| GT-U01 | **Vyhledání hry v katalogu**<br>Jako hráč chci vyhledat hru v katalogu podle názvu, abych ji rychle našel a přidal do knihovny. | Po zadání aspoň 2 znaků se (300 ms po posledním stisku klávesy) zobrazí hry, jejichž název obsahuje zadaný text (např. „elden“ najde Elden Ring); u každé hry je průměr hodnocení a počet hodnocení; pokud hra chybí, nabídne se její přidání do katalogu. | Must | UI modul, Katalog modul | Otestováno | BR3, BR4 |
| GT-U02 | **Přehled mé knihovny**<br>Jako hráč chci mít přehled svých her se stavem a progressem na jednom místě, abych věděl, co právě hraju. | Každá hra v knihovně ukazuje stav (Chci hrát, Rozehráno, Dohráno, Odloženo) a progress 0–100 %; nahoře je počet her v knihovně a počet dohraných; hru lze z knihovny odebrat. | Must | UI modul, Knihovna modul | Otestováno | BR1, BR2 |
| GT-U03 | **Filtrování knihovny podle stavu**<br>Jako hráč chci filtrovat knihovnu podle stavu, abych se rychle rozhodl, co hrát dál. | Po kliknutí na filtr (Vše, Chci hrát, Rozehráno, Dohráno, Odloženo) se zobrazí jen hry v daném stavu; pokud žádná nevyhovuje, zobrazí se informace, že v tomto stavu není žádná hra. | Should | UI modul | Otestováno | BR3 |
| GT-U04 | **Poznámky ke hrám**<br>Jako hráč chci ke hře psát poznámky, abych si pamatoval důležité věci (např. kde jsem skončil nebo jaké mám tipy). | Poznámka se ukládá průběžně při psaní, bez tlačítka Uložit; po obnovení stránky a po novém přihlášení je stále u své hry. | Should | UI modul, Knihovna modul | Otestováno | BR2 |
| GT-U05 | **Hodnocení her a průměr hráčů**<br>Jako přihlášený hráč chci hodnotit hry 1–5 hvězdami a vidět průměr ostatních hráčů, abych se při výběru hry opřel o názor komunity. | U hry vidím své hodnocení a průměr hráčů na 1 desetinné místo s počtem hodnocení; opětovné kliknutí na stejnou hvězdičku hodnocení zruší; nepřihlášený hráč dostane výzvu k přihlášení. | Must | UI modul, Hodnocení modul | Otestováno | BR2, BR3, BR4 |
| GT-U06 | **Přizpůsobení vzhledu a zobrazených údajů**<br>Jako hráč chci změnit pozadí aplikace a vybrat, které údaje se u her zobrazují, abych si aplikaci přizpůsobil. | K výběru je 6 pozadí (Světlý, Tmavý, Noc, Les, Západ, Neon), vlastní barva a vlastní obrázek (zmenšený na nejvýše 1920 px); přepínače zapnou nebo vypnou Progress, Hodnocení a Poznámky; volba zůstane i po obnovení stránky. | Should | UI modul, Lokální úložiště | Otestováno | BR5 |
| GT-U07 | **Přihlášení účtem Google**<br>Jako hráč se chci přihlásit svým účtem Google, abych nemusel vytvářet další heslo a měl knihovnu dostupnou na každém zařízení. | Po přihlášení se zobrazí jméno a fotka; po obnovení stránky zůstanu přihlášený; po odhlášení přestane fungovat hodnocení a přidávání her do katalogu; po novém přihlášení se knihovna načte ze serveru. | Must | Auth klient, Auth modul | V realizaci | BR6 |

#### Funkční požadavky (12)

| ID | Požadavek | Akceptační kritéria / měřitelná hodnota | MoSCoW | Komponenta | Stav | Vazba |
|---|---|---|---|---|---|---|
| GT-F01 | **Ověření Google tokenu a vytvoření session**<br>Systém musí na serveru ověřit Google ID token (podpis, platnost, audience = GOOGLE_CLIENT_ID), uložit nebo aktualizovat uživatele a vytvořit podepsanou session. | POST /api/login s platným tokenem vrací 200 a profil; s neplatným tokenem 401; bez nastaveného GOOGLE_CLIENT_ID 500; po přihlášení vrací GET /api/me kód 200. | Must | Auth modul, Databáze | Otestováno | BR6 |
| GT-F02 | **Vyhledávání v katalogu**<br>Systém musí vyhledávat hry podle části názvu (GET /api/catalog?q=) a vracet nejvýše 50 her s průměrem a počtem hodnocení. | Dotaz „elden“ vrátí Elden Ring; dotaz bez shody vrátí prázdný seznam; počet výsledků ≤ 50; znaky % a _ se v dotazu neberou jako zástupné. | Must | Katalog modul, Databáze | Otestováno | BR3, BR4 |
| GT-F03 | **Přidání hry do sdíleného katalogu**<br>Systém musí umožnit přihlášenému uživateli přidat novou hru do katalogu (POST /api/catalog) s názvem 1–80 znaků a žánrem do 40 znaků; hra se stejným názvem (bez ohledu na velikost písmen) se nevytvoří podruhé. | Nepřihlášený dostane 401; prázdný název nebo název delší než 80 znaků dostane 400; po přidání jedné nové hry vzroste počet her z 30 na 31; duplicita počet nezvýší. | Must | Katalog modul, Databáze | Otestováno | BR4 |
| GT-F04 | **Uložení hodnocení hry**<br>Systém musí uložit hodnocení 1–5 jako jedno hodnocení na dvojici uživatel + hra; hodnota 0 hodnocení smaže. | Nepřihlášený dostane 401; hodnota mimo 0–5 nebo nečíselná dostane 400; neexistující hra dostane 404; opakované hodnocení přepíše původní. | Must | Hodnocení modul, Databáze | Otestováno | BR2, BR4 |
| GT-F05 | **Průměr a počet hodnocení**<br>Systém musí pro každou hru spočítat průměr hodnocení (na 1 desetinné místo) a počet hodnocení a vrátit také hodnocení přihlášeného uživatele. | Hodnocení 5 a 2 od dvou uživatelů dá průměr 3,5 a počet 2; hra bez hodnocení má počet 0; přihlášený uživatel vidí v poli mine své hodnocení. | Must | Katalog modul, Databáze | Otestováno | BR3, BR4 |
| GT-F06 | **Přidání a odebrání hry v knihovně**<br>Systém musí umožnit přidat hru z katalogu do knihovny a odebrat ji; stejná hra se do knihovny nepřidá dvakrát. | U hry, která už v knihovně je, je tlačítko neaktivní a označené „V knihovně“; po odebrání hra z přehledu zmizí a počítadlo se aktualizuje. | Must | UI modul, Knihovna modul | Otestováno | BR1 |
| GT-F07 | **Stav, progress a poznámka hry**<br>Systém musí evidovat u každé hry v knihovně stav, progress 0–100 % a poznámku a udržovat soulad stavu a progressu. | Progress 100 % nastaví stav Dohráno; ruční volba Dohráno nastaví progress na 100 %; progress vyšší než 0 u stavu Chci hrát přepne stav na Rozehráno. | Must | UI modul | Otestováno | BR2 |
| GT-F08 | **Uložení knihovny**<br>Systém musí ukládat knihovnu přihlášeného uživatele na server (PUT /api/library, nejvýše 1 MB) a knihovnu hosta v localStorage; při přihlášení musí přenést lokální knihovnu na účet, pokud na něm žádná není. | Uložená knihovna se vrátí v GET /api/me beze změny; knihovny dvou uživatelů jsou oddělené; nepřihlášený dostane 401; tělo, které není seznam, dostane 400. | Must | Knihovna modul, Databáze, Lokální úložiště | Otestováno | BR1, BR6 |
| GT-F09 | **Filtrování knihovny podle stavu**<br>Systém musí umožnit filtrovat knihovnu podle stavu hry. | Filtr Dohráno zobrazí jen dohrané hry, filtr Vše zobrazí všechny; stav filtru se vyznačí. | Should | UI modul | Otestováno | BR3 |
| GT-F10 | **Uložení nastavení v prohlížeči**<br>Systém musí uložit zvolené pozadí a zobrazené údaje (progress, hodnocení, poznámky) v prohlížeči a použít je při dalším otevření. | Po obnovení stránky zůstane zvolené pozadí (včetně vlastní barvy nebo obrázku) a vypnuté přepínače. | Should | UI modul, Lokální úložiště | Otestováno | BR5 |
| GT-F11 | **Řazení knihovny**<br>Systém by mohl umožnit řadit knihovnu podle hodnocení, progressu nebo názvu. | Zvolené řazení se projeví v přehledu a zůstane po obnovení stránky. | Could | UI modul | Návrh | BR3 |
| GT-F12 | **Import knihovny ze Steamu**<br>Systém nebude v MVP importovat hry ze Steamu (Steam Web API); požadavek je evidován pro pozdější iteraci. | Požadavek je v backlogu s prioritou Won't; v MVP se neimplementuje. | Won't | Integrace (Steam Web API) | Návrh | BR7 |

#### Systémové požadavky (5)

| ID | Požadavek | Akceptační kritéria / měřitelná hodnota | MoSCoW | Komponenta | Stav | Vazba |
|---|---|---|---|---|---|---|
| GT-S01 | **Běhové prostředí backendu**<br>Backend musí běžet na Pythonu 3.10 nebo novějším s knihovnami z requirements.txt (flask, requests, google-auth, gunicorn). | Po pip install -r requirements.txt spustí python app.py server na portu 5000; automatické testy projdou (ověřeno na Pythonu 3.13). | Must | Backend | Otestováno | BR7 |
| GT-S02 | **Databáze SQLite**<br>Data musí být uložena v SQLite souboru (výchozí gametrack.db, cesta přes DB_FILE); tabulky users, games a ratings se vytvoří při prvním spuštění a katalog se naplní 30 hrami. | Po spuštění nad prázdným souborem existují 3 tabulky a v katalogu je 30 her; návrh umožňuje přechod na PostgreSQL beze změny REST API. | Must | Databáze | Otestováno | BR4, BR7 |
| GT-S03 | **Podporované prohlížeče**<br>Frontend musí fungovat v aktuálních verzích prohlížečů Chrome, Firefox, Edge a Safari (desktop i mobil) bez pluginů a bez kroku sestavení (build). | Zkušební scénáře z dokumentu TESTOVANI.md projdou ve všech čtyřech prohlížečích (automaticky ověřeno zatím jen v Chromiu). | Should | Frontend | V realizaci | BR1 |
| GT-S04 | **Konfigurace a tajemství**<br>Konfigurace musí být předávána proměnnými prostředí (GOOGLE_CLIENT_ID, SECRET_KEY, DB_FILE); tajemství a databáze nesmí být v repozitáři. | Soubor .gitignore obsahuje gametrack.db, .env a .venv; v repozitáři není žádné skutečné Client ID ani SECRET_KEY; výchozí vývojovou hodnotu SECRET_KEY musí produkce přepsat. | Must | Backend | Otestováno | BR6, BR7 |
| GT-S05 | **Nasazení a zálohování**<br>Produkční nasazení musí používat gunicorn app:app za HTTPS, trvalý disk pro soubor SQLite a zálohu databáze aspoň 1× denně. | Po restartu služby zůstanou data zachována; poslední záloha není starší než 24 hodin. | Should | Hosting | Schváleno | BR7 |

#### Nefunkční požadavky (5)

| ID | Požadavek | Akceptační kritéria / měřitelná hodnota | MoSCoW | Komponenta | Stav | Vazba |
|---|---|---|---|---|---|---|
| GT-N01 | **Rychlost načtení stránky**<br>Úvodní stránka musí být použitelná do 2 s od načtení na běžném mobilním připojení. | Lighthouse (mobilní profil): Largest Contentful Paint ≤ 2,0 s. | Should | Frontend | Schváleno | BR1 |
| GT-N02 | **Odezva API**<br>Odezva GET /api/catalog musí být do 300 ms. | 95. percentil odezvy ≤ 300 ms při 1 000 hrách v katalogu a 10 souběžných uživatelích. | Should | Katalog modul, Databáze | Schváleno | BR3, BR4 |
| GT-N03 | **Bezpečnost přístupu a vstupů**<br>Zápisové endpointy (POST /api/catalog, PUT /api/rate, PUT /api/library) musí odmítnout nepřihlášeného kódem 401; vstupy musí být validovány; SQL dotazy parametrizované; text z databáze escapovaný při zobrazení; session cookie podepsaná a při nasazení s příznakem Secure. | Uvedené případy (401 u 3 endpointů, 400 u neplatného názvu, hodnocení a knihovny, odolnost proti SQL injection a XSS) jsou pokryty automatickými testy; v produkci je SECRET_KEY nastavený a odlišný od výchozího a cookie má příznak Secure. | Must | Backend | V realizaci | BR6 |
| GT-N04 | **Použitelnost a responzivita**<br>Aplikace musí být použitelná na displeji od šířky 375 px bez vodorovného posuvníku a první hru musí hráč přidat do knihovny nejvýše na 3 interakce. | Na šířce 375 px je scrollWidth ≤ šířka okna; scénář „klik do hledání, napsání názvu, klik na Přidat“ má 3 interakce. | Should | Frontend | Otestováno | BR1, BR3 |
| GT-N05 | **Škálovatelnost katalogu**<br>Systém musí zvládnout 10 000 her v katalogu a 1 000 registrovaných uživatelů bez překročení limitu z GT-N02; vyhledávání vrací nejvýše 50 záznamů. | Zátěžový test s 10 000 hrami a 1 000 uživateli: 95. percentil odezvy GET /api/catalog ≤ 300 ms. | Could | Katalog modul, Databáze | Schváleno | BR4, BR7 |

### 4.4 Export požadavků

Všechny požadavky včetně sloupce „Ověření“ jsou v souboru `requirements.csv` (kódování UTF-8, oddělovač čárka), který lze otevřít v Excelu a který používá skript `import_issues.py`.


## 5. Závěr a sebereflexe konzistence

### 5.1 Stav návrhu

Návrh pokrývá celý rozsah MVP: všech sedm byznysových požadavků má odpovídající uživatelské a funkční požadavky, komponenty i diagramy. Aplikace je naprogramovaná podle tohoto návrhu (Flask, SQLite, statický frontend). Ověřuje ji 36 automatických testů a ruční scénáře; 21 z 29 požadavků je ve stavu *Otestováno*. Neověřené zůstávají jen požadavky vázané na produkční nasazení a výkon (GT-S05, GT-N01, GT-N02, GT-N05, příznak Secure v GT-N03) a vědomě odložená rozšíření (GT-F11 řazení, GT-F12 Steam). Testování proběhlo bez hostingu (kap. 4.3).

### 5.2 Jak části drží pohromadě

Každý byznysový požadavek lze sledovat přes celý návrh: od cíle (kap. 1) přes úkol v kanbanu a třídu doménového modelu (kap. 2) až ke komponentě, diagramu (kap. 3) a měřitelnému požadavku v nástroji (kap. 4).

| Cíl | Kanban | Doménové třídy | Požadavky (kap. 4) | Komponenty | Diagramy |
|---|---|---|---|---|---|
| BR1 Přehled her | K-04 | User, LibraryEntry | GT-U02, GT-F06, GT-N01, GT-N04 | UI modul, Knihovna modul | obr. 3, W1 (obr. 4), obr. 9 |
| BR2 Postup, poznámky, hodnocení | K-04, K-06 | LibraryEntry, Rating | GT-U02, GT-U04, GT-U05, GT-F04, GT-F07 | UI modul, Knihovna modul, Hodnocení modul | W1, W3 (obr. 6), obr. 8, obr. 9 |
| BR3 Rozhodnutí, co hrát | K-02, K-05, K-06 | Game, Rating | GT-U01, GT-U03, GT-U05, GT-F02, GT-F09, GT-N02 | UI modul, Katalog modul | W1, W3 |
| BR4 Sdílený katalog | K-01, K-03, K-16 | Game | GT-U01, GT-F02, GT-F03, GT-F05, GT-S02, GT-N05 | Katalog modul, Databáze | W2 (obr. 5), obr. 10 |
| BR5 Přizpůsobení vzhledu | K-08, K-21 | Settings | GT-U06, GT-F10 | UI modul, Lokální úložiště | obr. 2, obr. 10 |
| BR6 Přihlášení přes Google | K-07 | User | GT-U07, GT-F01, GT-S04, GT-N03 | Auth klient, Auth modul | obr. 7, obr. 11 |
| BR7 Dodání po iteracích, MVP | K-09 až K-14, K-20 | – | GT-S01, GT-S02, GT-S05, GT-F12 | Backend, Hosting | obr. 1, obr. 11 |

Kontrolou jsem ověřil, že každý požadavek z katalogu je přiřazen ke komponentě z obrázku 10, každá komponenta má aspoň jeden požadavek a každá doménová třída má odpovídající tabulku nebo úložiště v komponentovém a integračním pohledu. Stav úkolů v kanbanu a stav požadavků v nástroji ukazují totéž: otevřené jsou jen nasazení, měření výkonu a rozšíření.

### 5.3 Zpřesnění provedená při syntéze

Při spojení LAB1–LAB3 jsem našel tyto nesoulady a v této zprávě je sjednotil:

| # | Nesoulad mezi podklady | Sjednocení v této zprávě |
|---|---|---|
| 1 | Iterace 0 uvádí backend „Python, jen standardní knihovna“, implementace a LAB3 používají Flask, `requests`, `google-auth` a `gunicorn`. | Techstack opraven podle skutečné implementace (kap. 1.3, GT-S01). |
| 2 | Iterace 0 počítala s UML v draw.io, diagramy v LAB2 a LAB3 vznikly jako kód (Mermaid, Graphviz). | Uvedeno „diagramy jako kód exportované do PNG“ (kap. 1.3). |
| 3 | Požadavky Iterace 0 (F1–F12, NF1–NF5) a katalog LAB3 (GT-U/F/S/N) měly různé číslování a NF3 („odezva stránek do 2 s“) nebyl měřitelný. | Doplněna převodní tabulka (kap. 1.2); NF3 zpřesněn na GT-N01 (LCP ≤ 2,0 s) a GT-N02 (95. percentil API ≤ 300 ms). |
| 4 | V diagramu tříd z LAB2 měl každý `User` právě jedno `Settings` uložené u uživatele, ve skutečnosti se nastavení ukládá jen v prohlížeči a platí i pro hosta. | Vazba User–Settings odstraněna, `Settings` označeno jako lokální data prohlížeče (obr. 2); `LibraryEntry` je součástí `User` (kompozice, JSON v tabulce `users`). |
| 5 | Kanban v LAB2 odkazoval na požadavky Iterace 0 (F#, NF#), katalog v LAB3 už používá nová ID. | Kanban převeden na ID z katalogu a doplněn o komponenty a úkoly K-18 až K-21 (kap. 2.2). |
| 6 | Roadmapa z LAB2 plánovala měření odezvy a nasazení na 30. 11. – 6. 12.; tento čas zabral LAB3 a nasazení neproběhlo. | Roadmapa ukazuje skutečný průběh; K-13 a K-14 jsou přesunuty po semestru (obr. 1). |
| 7 | Po LAB3 přibylo vlastní pozadí (barva a obrázek), které GT-U06 a GT-F10 nepopisovaly. | Akceptační kritéria GT-U06 a GT-F10 rozšířena, doplněn úkol K-21 a atributy `customColor`, `customImage` ve třídě `Settings`. |
| 8 | Business Case v LAB1 počítal se Steam API jako zdrojem dat, LAB2 a LAB3 ho přesunuly do rozšíření. | Steam vedený jako GT-F12 s prioritou Won't a úkol K-17 v backlogu, v integraci označený jako plán. |
| 9 | Sekvenční diagram hodnocení z LAB2 a z LAB3 popisoval stejný proces různě podrobně. | Ponechán podrobnější diagram z LAB3 (obr. 8) s chybovými větvemi. |

### 5.4 Hlavní rizika a otevřené otázky

| Riziko / otázka | Dopad | Opatření |
|---|---|---|
| SQLite na bezplatném hostingu může při restartu přijít o soubor databáze. | Ztráta katalogu, hodnocení a knihoven | Trvalý disk a denní záloha (GT-S05), případně přechod na PostgreSQL (K-16). |
| Výkonové požadavky (GT-N01, GT-N02, GT-N05) zatím nejsou změřené. | Návrh nemusí unést větší katalog | Měření v Lighthouse a zátěžový test před nasazením (K-13). |
| Přihlášení závisí na jediné externí službě (Google). | Při výpadku se nelze přihlásit | Host může aplikaci dál používat s knihovnou v prohlížeči. |
| Sdílený katalog bez moderace (duplicity podobných názvů, nevhodné názvy). | Nižší kvalita katalogu | Kontrola duplicit bez ohledu na velikost písmen už je (GT-F03); moderace je otevřená otázka pro další iteraci. |
| Projekt dělá jeden člověk ve všech rolích Scrumu. | Chybí nezávislá kontrola | Definition of Done s testy, katalog s akceptačními kritérii a revize při každém LAB. |
| Knihovna hosta je jen v jednom prohlížeči. | Při smazání dat prohlížeče se ztratí | Po přihlášení se knihovna přenese na účet (GT-F08). |

### 5.5 Sebereflexe

Největší přínos syntézy byl v tom, že se dílčí výstupy musely začít navzájem odkazovat: požadavky z Iterace 0 dostaly měřitelná kritéria, kanban se navázal na katalog a doménový model se opravil podle skutečného uložení dat. Ukázalo se také, že nejslabším místem návrhu je provoz (nasazení, zálohy, výkon), ne funkčnost: funkční část je hotová a otestovaná, provozní požadavky jsou zatím jen specifikované. Pro další iteraci je proto prioritou nasazení s měřením výkonu (K-13, K-14), teprve potom rozšíření.
