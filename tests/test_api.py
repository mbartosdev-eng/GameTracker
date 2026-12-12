"""Testy backendu GameTrack. Spuštění: pip install pytest, pak `pytest` ve složce gametrack."""
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Když není nainstalované google-auth, nahradí se prázdnými moduly (testy ho nepotřebují).
try:
    import google.oauth2.id_token  # noqa: F401
except ImportError:
    for n in ["google", "google.auth", "google.auth.transport", "google.auth.transport.requests",
              "google.oauth2", "google.oauth2.id_token"]:
        sys.modules.setdefault(n, types.ModuleType(n))
    sys.modules["google.auth.transport"].requests = sys.modules["google.auth.transport.requests"]
    sys.modules["google.oauth2"].id_token = sys.modules["google.oauth2.id_token"]

import app as gt  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(gt, "DB_FILE", str(tmp_path / "test.db"))
    gt.app.config["TESTING"] = True
    return gt.app.test_client()


def login_as(client, sub="u1"):
    """Přihlášení bez Googlu: vloží uživatele rovnou do session."""
    with gt.db() as con:
        con.execute("INSERT OR IGNORE INTO users(sub,email,name,picture) VALUES(?,?,?,?)",
                    (sub, sub + "@x.cz", sub, ""))
    with client.session_transaction() as s:
        s["sub"] = sub


def first_game_id(client):
    return client.get("/api/catalog?q=Elden").get_json()[0]["id"]


# F2: vyhledávání
def test_katalog_ma_30_her(client):
    assert len(client.get("/api/catalog?q=").get_json()) == 30


def test_hledani_podle_nazvu(client):
    r = client.get("/api/catalog?q=elden").get_json()
    assert [g["title"] for g in r] == ["Elden Ring"]


def test_hledani_bez_vysledku(client):
    assert client.get("/api/catalog?q=neexistujiciHra123").get_json() == []


def test_hledani_se_znaky_like_se_neinterpretuje(client):
    assert client.get("/api/catalog?q=%25").status_code == 200


def test_hry_podle_ids(client):
    r = client.get("/api/catalog?ids=1,2,abc").get_json()
    assert sorted(g["id"] for g in r) == [1, 2]


# F3: přidání hry do katalogu
def test_pridani_hry_bez_prihlaseni_je_401(client):
    assert client.post("/api/catalog", json={"title": "Nova"}).status_code == 401


def test_pridani_hry_prihlaseny(client):
    login_as(client)
    r = client.post("/api/catalog", json={"title": "Moje hra", "genre": "RPG"})
    assert r.status_code == 200 and r.get_json()["title"] == "Moje hra"
    assert len(client.get("/api/catalog?q=").get_json()) == 31


def test_duplicitni_hra_se_nepridava(client):
    login_as(client)
    client.post("/api/catalog", json={"title": "elden ring"})
    assert len(client.get("/api/catalog?q=").get_json()) == 30


@pytest.mark.parametrize("title", ["", "   ", "x" * 81])
def test_neplatny_nazev_je_400(client, title):
    login_as(client)
    assert client.post("/api/catalog", json={"title": title}).status_code == 400


# F8: hodnocení
def test_hodnoceni_bez_prihlaseni_je_401(client):
    assert client.put("/api/rate", json={"game_id": 1, "rating": 5}).status_code == 401


def test_hodnoceni_a_prumer(client):
    gid = first_game_id(client)
    login_as(client, "a")
    client.put("/api/rate", json={"game_id": gid, "rating": 5})
    login_as(client, "b")
    client.put("/api/rate", json={"game_id": gid, "rating": 2})
    g = client.get(f"/api/catalog?ids={gid}").get_json()[0]
    assert g["avg"] == 3.5 and g["cnt"] == 2 and g["mine"] == 2


def test_zmena_hodnoceni_prepise_puvodni(client):
    gid = first_game_id(client)
    login_as(client)
    client.put("/api/rate", json={"game_id": gid, "rating": 1})
    client.put("/api/rate", json={"game_id": gid, "rating": 4})
    g = client.get(f"/api/catalog?ids={gid}").get_json()[0]
    assert g["cnt"] == 1 and g["avg"] == 4


def test_hodnoceni_0_smaze(client):
    gid = first_game_id(client)
    login_as(client)
    client.put("/api/rate", json={"game_id": gid, "rating": 3})
    client.put("/api/rate", json={"game_id": gid, "rating": 0})
    assert client.get(f"/api/catalog?ids={gid}").get_json()[0]["cnt"] == 0


@pytest.mark.parametrize("body", [{"game_id": 1, "rating": 6}, {"game_id": 1, "rating": -1},
                                  {"game_id": 1, "rating": "abc"}, {"rating": 3}, {}])
def test_neplatne_hodnoceni_je_400(client, body):
    login_as(client)
    assert client.put("/api/rate", json=body).status_code == 400


def test_hodnoceni_neexistujici_hry_je_404(client):
    login_as(client)
    assert client.put("/api/rate", json={"game_id": 9999, "rating": 3}).status_code == 404


# F1 + F12: přihlášení, session, knihovna
def test_me_bez_prihlaseni_je_401(client):
    assert client.get("/api/me").status_code == 401


def test_me_po_prihlaseni(client):
    login_as(client, "novak")
    assert client.get("/api/me").get_json()["name"] == "novak"


def test_login_s_neplatnym_tokenem(client, monkeypatch):
    monkeypatch.setattr(gt, "GOOGLE_CLIENT_ID", "id.apps.googleusercontent.com")
    def boom(*a, **k):
        raise ValueError("bad")
    monkeypatch.setattr(gt.id_token, "verify_oauth2_token", boom, raising=False)
    monkeypatch.setattr(gt.grequests, "Request", lambda: None, raising=False)
    assert client.post("/api/login", json={"credential": "x"}).status_code == 401


def test_login_bez_client_id_je_500(client, monkeypatch):
    monkeypatch.setattr(gt, "GOOGLE_CLIENT_ID", None)
    assert client.post("/api/login", json={"credential": "x"}).status_code == 500


def test_odhlaseni(client):
    login_as(client)
    client.post("/api/logout")
    assert client.get("/api/me").status_code == 401


def test_ulozeni_a_nacteni_knihovny(client):
    login_as(client)
    lib = [{"id": 1, "gid": 1, "title": "Elden Ring", "status": "playing", "progress": 40, "note": "dobré"}]
    assert client.put("/api/library", json=lib).status_code == 200
    assert client.get("/api/me").get_json()["library"] == lib


def test_knihovna_bez_prihlaseni_je_401(client):
    assert client.put("/api/library", json=[]).status_code == 401


def test_knihovna_musi_byt_seznam(client):
    login_as(client)
    assert client.put("/api/library", json={"a": 1}).status_code == 400


def test_knihovny_uzivatelu_jsou_oddelene(client):
    login_as(client, "a")
    client.put("/api/library", json=[{"id": 1}])
    login_as(client, "b")
    assert client.get("/api/me").get_json()["library"] == []


# Bezpečnost
def test_xss_v_nazvu_se_uklada_jako_text(client):
    login_as(client)
    r = client.post("/api/catalog", json={"title": "<script>alert(1)</script>"})
    assert r.get_json()["title"] == "<script>alert(1)</script>"  # escapuje až frontend (esc)


def test_sql_injection_v_hledani(client):
    r = client.get("/api/catalog", query_string={"q": "'; DROP TABLE games;--"})
    assert r.status_code == 200
    assert len(client.get("/api/catalog?q=").get_json()) == 30


# Přihlášení přes Google: ověření tokenu je nahrazené (mock), testuje se logika serveru
def fake_google(monkeypatch, info):
    monkeypatch.setattr(gt, "GOOGLE_CLIENT_ID", "id.apps.googleusercontent.com")
    monkeypatch.setattr(gt.id_token, "verify_oauth2_token", lambda *a, **k: info, raising=False)
    monkeypatch.setattr(gt.grequests, "Request", lambda: None, raising=False)


def test_login_platny_token_vytvori_uzivatele_a_session(client, monkeypatch):
    fake_google(monkeypatch, {"sub": "g1", "email": "a@x.cz", "name": "Matěj", "picture": "http://p"})
    r = client.post("/api/login", json={"credential": "platny"})
    assert r.status_code == 200 and r.get_json()["name"] == "Matěj"
    assert client.get("/api/me").get_json()["email"] == "a@x.cz"


def test_login_podruhe_nevytvori_duplicitu_a_zachova_knihovnu(client, monkeypatch):
    fake_google(monkeypatch, {"sub": "g1", "email": "a@x.cz", "name": "Stare jmeno"})
    client.post("/api/login", json={"credential": "t"})
    client.put("/api/library", json=[{"id": 1, "gid": 1}])
    client.post("/api/logout")
    fake_google(monkeypatch, {"sub": "g1", "email": "a@x.cz", "name": "Nove jmeno"})
    client.post("/api/login", json={"credential": "t"})
    me = client.get("/api/me").get_json()
    assert me["name"] == "Nove jmeno" and me["library"] == [{"id": 1, "gid": 1}]
    with gt.db() as con:
        assert con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1


def test_po_loginu_lze_hodnotit(client, monkeypatch):
    fake_google(monkeypatch, {"sub": "g2", "email": "b@x.cz", "name": "B"})
    client.post("/api/login", json={"credential": "t"})
    gid = first_game_id(client)
    assert client.put("/api/rate", json={"game_id": gid, "rating": 5}).status_code == 200


def test_config_vraci_client_id(client, monkeypatch):
    monkeypatch.setattr(gt, "GOOGLE_CLIENT_ID", "abc.apps.googleusercontent.com")
    assert client.get("/api/config").get_json()["clientId"] == "abc.apps.googleusercontent.com"
