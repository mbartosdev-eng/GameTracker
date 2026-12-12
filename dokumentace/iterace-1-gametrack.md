# Iterace 1: GameTrack

## 1. Zvolený přístup: waterfall vs. cyklický (iterativní)

| | Waterfall | Cyklický (Scrum) |
|---|---|---|
| Princip | Fáze za sebou: požadavky → návrh → implementace → testy → nasazení | Krátké cykly (sprinty), v každém vzniká funkční přírůstek |
| Změny požadavků | Drahé, vrací se k předchozím fázím | Běžné, řeší se v dalším sprintu |
| Zpětná vazba | Až na konci | Na konci každého sprintu |
| Vhodné když | Požadavky jsou pevné a známé předem | Požadavky se vyvíjejí, projekt jde dodávat po částech |

**Volba: cyklický přístup (Scrum, sprinty po 1 týdnu).**
Důvod: požadavky se během práce reálně měnily (původně Steam API, pak vlastní katalog s hodnocením a Google přihlášením), projekt dělám sám a MVP musí být hotové v rámci semestru (business požadavek 7). Waterfall by tuhle změnu směru neunesl bez přepracování celého návrhu.

---

## 2. Kanban

Sloupce: **Backlog → To Do → In Progress → Done**. Odkaz F# vede na funkční požadavek z Iterace 0.

### Done
| ID | Úkol | Požadavek | Priorita |
|---|---|---|---|
| K-01 | Návrh a vytvoření databáze (users, games, ratings) | F12, NF5 | Vysoká |
| K-02 | Vyhledávání her v katalogu podle názvu | F2 | Vysoká |
| K-03 | Přidání nové hry do sdíleného katalogu (jen přihlášený) | F3 | Střední |
| K-04 | Knihovna: přidat/odebrat hru, stav, progress, poznámka | F4–F7 | Vysoká |
| K-05 | Filtrování knihovny podle stavu | F9 | Střední |
| K-06 | Hodnocení her 1–5, průměr a počet hodnocení | F8 | Vysoká |
| K-07 | Přihlášení a odhlášení přes Google, ověření tokenu na serveru | F1, NF2 | Vysoká |
| K-08 | Nastavení: pozadí a zapnutí/vypnutí progressu, hodnocení, poznámek | F10, F11 | Střední |

### In Progress
| ID | Úkol | Požadavek | Priorita |
|---|---|---|---|
| K-09 | Dokumentace Iterace 1 (kanban, roadmapa, UML) | DoD | Vysoká |

### To Do
| ID | Úkol | Požadavek | Priorita |
|---|---|---|---|
| K-10 | Ruční testovací scénáře pro všech 5 funkcionalit | DoD | Vysoká |
| K-11 | Ověřit spuštění podle README na čistém počítači | NF4 | Vysoká |
| K-12 | Nahrát projekt na GitHub (commity po sprintech) | Verzování | Střední |

### Backlog
| ID | Úkol | Požadavek | Priorita |
|---|---|---|---|
| K-13 | Změřit odezvu stránek (cíl do 2 s) | NF3 | Střední |
| K-14 | Nasazení na hosting (gunicorn, perzistentní databáze) | NF4 | Nízká |
| K-15 | Řazení knihovny (podle hodnocení, progressu, názvu) | Rozšíření | Nízká |
| K-16 | Přepnutí databáze na PostgreSQL | NF5 | Nízká |
| K-17 | Steam API jako volitelné rozšíření | Rozšíření | Nízká |


---

## 3. Roadmapa

Termíny jsou orientační.

```mermaid
gantt
    title Roadmapa GameTrack
    dateFormat YYYY-MM-DD
    axisFormat %d.%m.
    section Hotovo
    Iterace 0 (požadavky, techstack)      :done, i0, 2026-10-05, 2026-10-17
    Vývoj MVP (K-01 až K-08)              :done, mvp, 2026-10-18, 2026-11-15
    section Sprint 1
    Dokumentace, UML (K-09)               :active, s1a, 2026-11-16, 2026-11-22
    Testovací scénáře (K-10)              :s1b, 2026-11-16, 2026-11-22
    section Sprint 2
    Ověření spuštění (K-11)               :s2a, 2026-11-23, 2026-11-29
    GitHub (K-12)                         :s2b, 2026-11-23, 2026-11-29
    section Sprint 3
    Měření odezvy (K-13)                  :s3a, 2026-11-30, 2026-12-06
    Nasazení (K-14)                       :s3b, 2026-11-30, 2026-12-06
    section Rozšíření
    Řazení knihovny, PostgreSQL, Steam    :ext, 2026-12-07, 2026-12-20
```

Postup: každý sprint začíná výběrem úkolů z backlogu, končí ukázkou funkčního výsledku a krátkou retrospektivou (viz Scrum v Iteraci 0).

---

## 4. Základní třídy (UML)

Návrh odpovídá databázi a datům v aplikaci: `User`, `Game`, `Rating` jsou tabulky na serveru, `LibraryEntry` se ukládá jako JSON v tabulce `users` (host ho má v prohlížeči) a `Settings` zůstává jen v prohlížeči (`localStorage`).

```mermaid
classDiagram
    class User {
        +String sub
        +String email
        +String name
        +String picture
        +login(googleToken)
        +logout()
        +saveLibrary(entries)
    }
    class Game {
        +int id
        +String title
        +String genre
        +search(query)$
        +add(title, genre)$
        +averageRating() float
        +ratingCount() int
    }
    class Rating {
        +String userSub
        +int gameId
        +int value
        +rate(user, game, value)
        +remove(user, game)
    }
    class LibraryEntry {
        +int id
        +int gameId
        +String status
        +int progress
        +String note
        +setStatus(status)
        +setProgress(percent)
        +setNote(text)
    }
    class Settings {
        +String background
        +bool showProgress
        +bool showRating
        +bool showNote
        +setBackground(theme)
        +toggle(option)
    }

    User "1" --> "0..*" LibraryEntry : má v knihovně
    User "1" --> "0..*" Rating : hodnotí
    Game "1" --> "0..*" Rating : má hodnocení
    Game "1" <-- "0..*" LibraryEntry : odkazuje na
    User "1" --> "1" Settings : nastavuje
```

Hodnoty `status`: `want` (chci hrát), `playing` (rozehráno), `done` (dohráno), `hold` (odloženo). `progress` je 0–100, `value` hodnocení 1–5.

---

## 5. Funkcionality a jejich workflow

### Přehled funkcionalit

| # | Funkcionalita | Třídy | Endpointy |
|---|---|---|---|
| 1 | Přihlášení přes Google | User | `POST /api/login`, `POST /api/logout`, `GET /api/me` |
| 2 | Vyhledání a přidání hry do katalogu | Game | `GET /api/catalog`, `POST /api/catalog` |
| 3 | Správa knihovny (stav, progress, poznámka, filtr) | User, LibraryEntry | `PUT /api/library` |
| 4 | Hodnocení hry a průměr hráčů | Rating, Game | `PUT /api/rate` |
| 5 | Nastavení vzhledu a zobrazených údajů | Settings | jen prohlížeč |

### Workflow hráče

```mermaid
flowchart TD
    A[Otevře aplikaci] --> B{Přihlášen?}
    B -- Ne --> C[Host: knihovna v prohlížeči]
    B -- Ano --> D[Knihovna na serveru]
    C --> E[Vyhledá hru v katalogu]
    D --> E
    E --> F{Hra nalezena?}
    F -- Ano --> G[Přidá do knihovny]
    F -- Ne --> H{Přihlášen?}
    H -- Ano --> I[Přidá hru do katalogu] --> G
    H -- Ne --> J[Přihlásí se přes Google] --> I
    G --> K[Nastaví stav, progress, poznámku]
    K --> L{Přihlášen?}
    L -- Ano --> M[Ohodnotí hru 1–5]
    L -- Ne --> N[Hodnocení vyžaduje přihlášení]
    M --> O[Zobrazí se průměr hráčů]
    K --> P[Filtruje knihovnu podle stavu]
```

### Workflow hodnocení (sekvenčně)

```mermaid
sequenceDiagram
    actor Hráč
    participant FE as Frontend (script.js)
    participant BE as Backend (app.py)
    participant DB as SQLite
    Hráč->>FE: klikne na hvězdičky (1–5)
    FE->>BE: PUT /api/rate {game_id, rating}
    BE->>BE: ověří session a rozsah 0–5
    BE->>DB: uloží / přepíše / smaže hodnocení
    BE->>DB: spočítá průměr a počet
    BE-->>FE: průměr, počet hodnocení
    FE-->>Hráč: aktualizuje ★ průměr (počet×)
```
