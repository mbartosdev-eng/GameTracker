# Iterace 0

## Název
GameTrack

## Stručný popis
Webová aplikace pro správu herní knihovny se sdíleným katalogem her. Hráč hledá hry v katalogu, přidává je do své knihovny a sleduje stav, progress, poznámky a hodnocení. Hry hodnotí přihlášení hráči a u každé je vidět průměr komunity. Vzhled (pozadí) a zobrazené údaje si hráč nastaví sám.

---

## Business požadavky

1. Aplikace poskytne hráči jedno místo pro přehled všech jeho her.
2. Hráč bude moct sledovat svůj postup (stav, progress), psát poznámky a hodnotit hry.
3. Hráč se bude moct rychle rozhodnout, co hrát dál (filtrování knihovny, hodnocení ostatních hráčů).
4. Aplikace bude mít sdílený katalog her, který společně rozšiřují a hodnotí hráči.
5. Hráč si přizpůsobí vzhled aplikace a to, které údaje o hrách chce vidět.
6. Přihlášení bude jednoduché a bezpečné, bez vlastních hesel (účet Google).
7. Projekt půjde dodávat po iteracích, MVP musí být dokončitelné v rámci semestru.

---

## Systémové požadavky

### Funkční požadavky
1. Uživatel se může přihlásit a odhlásit přes účet Google.
2. Kdokoli může vyhledat hru v katalogu podle názvu.
3. Přihlášený hráč může přidat novou hru do sdíleného katalogu.
4. Uživatel může přidat hru z katalogu do své knihovny a odebrat ji.
5. Uživatel může u hry nastavit stav (chci hrát / rozehráno / dohráno / odloženo).
6. Uživatel může nastavit progress 0–100 %.
7. Uživatel může ke hře napsat poznámku.
8. Přihlášený hráč může hru ohodnotit (1–5), u hry se zobrazí průměr hráčů a počet hodnocení.
9. Uživatel může filtrovat knihovnu podle stavu.
10. Uživatel může v nastavení změnit pozadí aplikace.
11. Uživatel může v nastavení zapnout nebo vypnout zobrazení progressu, hodnocení a poznámek.
12. Knihovna přihlášeného hráče se ukládá na serveru, knihovna hosta jen v jeho prohlížeči.

### Nefunkční požadavky
1. Použitelnost: responzivní web, ovládání bez návodu.
2. Bezpečnost: Google token se ověřuje na serveru, přihlášení drží podepsaná session, vstupy se validují, hodnotit a přidávat do katalogu smí jen přihlášený.
3. Výkon: odezva stránek do 2 s při běžném použití.
4. Spustitelnost: projekt jde spustit podle README.
5. Rozšiřitelnost: databázi jde přepnout na PostgreSQL, katalog a hodnocení jsou oddělené tabulky.

---

## Zvolený techstack

### Jazyk
- Backend: Python (jen standardní knihovna, databáze SQLite)
- Frontend: HTML, CSS, JavaScript
- Přihlášení: Google Identity Services

### Dokumentování
- Obsidian (Markdown)
- UML diagramy: draw.io

### Scrum přístup
Projekt dělám sám, role Product Owner, Scrum Master i vývojář zastávám já.
- **Product backlog:** seznam požadavků seřazený podle priority
- **Sprinty:** 1 týden; na začátku vyberu položky z backlogu, na konci ukážu funkční výsledek a udělám krátkou retrospektivu
- **Definition of Done:** funkce funguje, je uložená v Gitu a popsaná v dokumentaci

### Verzování
Git + GitHub
