import json
import os
import sqlite3

from flask import Flask, jsonify, request, send_from_directory, session
from google.auth.transport import requests as grequests
from google.oauth2 import id_token

app = Flask(__name__, static_folder="static", static_url_path="")
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
app.secret_key = os.environ.get("SECRET_KEY", "zmen-me-v-produkci")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
DB_FILE = os.environ.get("DB_FILE", "gametrack.db")

SEED = [
    ("Elden Ring", "Action RPG"), ("Dark Souls III", "Action RPG"), ("Bloodborne", "Action RPG"),
    ("Sekiro: Shadows Die Twice", "Action"), ("Hollow Knight", "Metroidvania"), ("Hades", "Roguelike"),
    ("Hades II", "Roguelike"), ("Dead Cells", "Roguelike"), ("Slay the Spire", "Karetní roguelike"),
    ("The Witcher 3: Wild Hunt", "RPG"), ("Cyberpunk 2077", "RPG"), ("Baldur's Gate 3", "RPG"),
    ("Disco Elysium", "RPG"), ("Undertale", "RPG"), ("Stardew Valley", "Simulace"),
    ("Terraria", "Sandbox"), ("Minecraft", "Sandbox"), ("Celeste", "Platformer"),
    ("Cuphead", "Platformer"), ("Portal 2", "Puzzle"), ("Half-Life 2", "Střílečka"),
    ("Counter-Strike 2", "Střílečka"), ("Dota 2", "MOBA"), ("Factorio", "Strategie"),
    ("Civilization VI", "Strategie"), ("Red Dead Redemption 2", "Akční adventura"),
    ("God of War", "Akční adventura"), ("Outer Wilds", "Adventura"),
    ("Monster Hunter: World", "Action RPG"), ("Hogwarts Legacy", "Action RPG"),
]


def db():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS users(
            sub TEXT PRIMARY KEY, email TEXT, name TEXT, picture TEXT, library TEXT DEFAULT '[]');
        CREATE TABLE IF NOT EXISTS games(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE COLLATE NOCASE, genre TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS ratings(
            sub TEXT, game_id INTEGER, rating INTEGER CHECK(rating BETWEEN 1 AND 5),
            PRIMARY KEY(sub, game_id));
        """
    )
    if con.execute("SELECT COUNT(*) FROM games").fetchone()[0] == 0:
        con.executemany("INSERT INTO games(title, genre) VALUES(?, ?)", SEED)
        con.commit()
    return con


def game_rows(con, where="1=1", params=()):
    """Hry z katalogu s průměrem hodnocení, počtem hodnocení a hodnocením přihlášeného."""
    sub = session.get("sub", "")
    sql = f"""
        SELECT g.id, g.title, g.genre, ROUND(AVG(r.rating), 1) AS avg, COUNT(r.rating) AS cnt,
               MAX(CASE WHEN r.sub = ? THEN r.rating END) AS mine
        FROM games g LEFT JOIN ratings r ON r.game_id = g.id
        WHERE {where} GROUP BY g.id ORDER BY cnt DESC, g.title LIMIT 50"""
    return [dict(r) for r in con.execute(sql, (sub, *params)).fetchall()]


def user_json(row):
    return {"email": row["email"], "name": row["name"], "picture": row["picture"],
            "library": json.loads(row["library"] or "[]")}


def need_login():
    return None if "sub" in session else (jsonify(error="Nejdřív se přihlas přes Google"), 401)


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/catalog")
def catalog():
    ids = request.args.get("ids")
    with db() as con:
        if ids:
            nums = [int(i) for i in ids.split(",") if i.strip().isdigit()][:200]
            marks = ",".join("?" * len(nums)) or "NULL"
            return jsonify(game_rows(con, f"g.id IN ({marks})", nums))
        q = request.args.get("q", "").replace("%", "").replace("_", "").strip()
        return jsonify(game_rows(con, "g.title LIKE ?", (f"%{q}%",)))


@app.post("/api/catalog")
def add_game():
    if (r := need_login()):
        return r
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    genre = str(data.get("genre", "")).strip()[:40]
    if not 1 <= len(title) <= 80:
        return jsonify(error="Název hry musí mít 1 až 80 znaků"), 400
    with db() as con:
        con.execute("INSERT OR IGNORE INTO games(title, genre) VALUES(?, ?)", (title, genre))
        return jsonify(game_rows(con, "g.title = ?", (title,))[0])


@app.put("/api/rate")
def rate():
    if (r := need_login()):
        return r
    data = request.get_json(silent=True) or {}
    try:
        gid, value = int(data["game_id"]), int(data["rating"])
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Neplatná data"), 400
    if not 0 <= value <= 5:
        return jsonify(error="Hodnocení musí být 0 až 5"), 400
    with db() as con:
        if not con.execute("SELECT 1 FROM games WHERE id=?", (gid,)).fetchone():
            return jsonify(error="Hra neexistuje"), 404
        if value == 0:
            con.execute("DELETE FROM ratings WHERE sub=? AND game_id=?", (session["sub"], gid))
        else:
            con.execute("INSERT OR REPLACE INTO ratings(sub, game_id, rating) VALUES(?,?,?)",
                        (session["sub"], gid, value))
    return jsonify(ok=True)


@app.get("/api/config")
def config():
    return jsonify(clientId=GOOGLE_CLIENT_ID)


@app.post("/api/login")
def login():
    if not GOOGLE_CLIENT_ID:
        return jsonify(error="Na serveru chybí GOOGLE_CLIENT_ID"), 500
    credential = (request.get_json(silent=True) or {}).get("credential", "")
    try:
        info = id_token.verify_oauth2_token(credential, grequests.Request(), GOOGLE_CLIENT_ID)
    except ValueError:
        return jsonify(error="Neplatný Google token"), 401
    with db() as con:
        con.execute(
            "INSERT INTO users(sub, email, name, picture) VALUES(?,?,?,?) ON CONFLICT(sub) DO UPDATE "
            "SET email=excluded.email, name=excluded.name, picture=excluded.picture",
            (info["sub"], info.get("email", ""), info.get("name", ""), info.get("picture", "")))
        row = con.execute("SELECT * FROM users WHERE sub=?", (info["sub"],)).fetchone()
    session["sub"] = info["sub"]
    return jsonify(user_json(row))


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/me")
def me():
    if (r := need_login()):
        return r
    with db() as con:
        row = con.execute("SELECT * FROM users WHERE sub=?", (session["sub"],)).fetchone()
    if row is None:
        session.clear()
        return jsonify(error="Nepřihlášen"), 401
    return jsonify(user_json(row))


@app.put("/api/library")
def save_library():
    if (r := need_login()):
        return r
    lib = request.get_json(silent=True)
    if not isinstance(lib, list) or len(request.data) > 1_000_000:
        return jsonify(error="Neplatná data"), 400
    with db() as con:
        con.execute("UPDATE users SET library=? WHERE sub=?", (json.dumps(lib), session["sub"]))
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True)
