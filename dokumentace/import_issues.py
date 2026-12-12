#!/usr/bin/env python3
"""Vytvoří štítky a issues na GitHubu z requirements.csv (nástroj gh).

Použití (nejdřív zkušební běh, nic nevytváří):
    python import_issues.py requirements.csv --repo UZIVATEL/gametrack
Ostré vytvoření:
    python import_issues.py requirements.csv --repo UZIVATEL/gametrack --create
Volitelně přidání do GitHub Projectu (číslo projektu a vlastník):
    ... --create --project 1 --owner UZIVATEL

Předpoklady: nainstalovaný GitHub CLI (https://cli.github.com), přihlášení `gh auth login`
(pro --project navíc `gh auth refresh -s project`).
"""
import argparse, csv, subprocess, sys

TYP = {"Uživatelský": "typ:uzivatelsky", "Funkční": "typ:funkcni", "Systémový": "typ:systemovy", "Nefunkční": "typ:nefunkcni"}
PRIO = {"Must": "prio:must", "Should": "prio:should", "Could": "prio:could", "Won't": "prio:wont"}
STAV = {"Návrh": "stav:navrh", "Schváleno": "stav:schvaleno", "V realizaci": "stav:v-realizaci",
        "Otestováno": "stav:otestovano", "Hotovo": "stav:hotovo"}
KOMP = {"UI modul": "komp:ui", "Lokální úložiště": "komp:lokalni-uloziste", "Auth klient": "komp:auth",
        "Auth modul": "komp:auth", "Katalog modul": "komp:katalog", "Hodnocení modul": "komp:hodnoceni",
        "Knihovna modul": "komp:knihovna", "Databáze": "komp:databaze", "Backend": "komp:backend",
        "Frontend": "komp:frontend", "Hosting": "komp:hosting", "Integrace (Steam Web API)": "komp:integrace"}
COLORS = {"typ": "1d76db", "prio": "b60205", "stav": "0e8a16", "komp": "5319e7"}


def run(cmd, create):
    if not create:
        print("DRY:", " ".join(cmd[:6]), "...")
        return "(zkušební běh)"
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("CHYBA:", r.stderr.strip(), file=sys.stderr)
        return ""
    return r.stdout.strip()


def labels_for(row):
    out = [TYP[row["Typ"]], PRIO[row["Priorita (MoSCoW)"]], STAV[row["Stav"]]]
    out += sorted({KOMP[k.strip()] for k in row["Komponenta"].split(",") if k.strip() in KOMP})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("--repo", required=True)
    ap.add_argument("--create", action="store_true", help="skutečně vytvořit (jinak jen výpis)")
    ap.add_argument("--project"); ap.add_argument("--owner")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.csv, encoding="utf-8-sig")))
    all_labels = sorted({l for r in rows for l in labels_for(r)})
    for l in all_labels:
        run(["gh", "label", "create", l, "--color", COLORS[l.split(":")[0]], "--force", "-R", a.repo], a.create)
    for r in rows:
        body = (f"**Typ:** {r['Typ']}  \n**Priorita (MoSCoW):** {r['Priorita (MoSCoW)']}  \n"
                f"**Komponenta:** {r['Komponenta']}  \n**Stav:** {r['Stav']}  \n**Vazba na business požadavek:** {r['Vazba na BR']}\n\n"
                f"## Popis\n{r['Popis']}\n\n## Akceptační kritéria / měřitelná hodnota\n{r['Akceptační kritéria']}\n\n"
                f"## Ověření\n{r['Ověření']}\n")
        cmd = ["gh", "issue", "create", "-R", a.repo, "--title", f"{r['ID']}: {r['Název']}", "--body", body]
        for l in labels_for(r):
            cmd += ["--label", l]
        url = run(cmd, a.create)
        print(r["ID"], url)
        if a.create and a.project and a.owner and url.startswith("http"):
            run(["gh", "project", "item-add", a.project, "--owner", a.owner, "--url", url], True)
    print("Hotovo." if a.create else "Zkušební běh dokončen, nic nebylo vytvořeno. Přidej --create.")


if __name__ == "__main__":
    main()
