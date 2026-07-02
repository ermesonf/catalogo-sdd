from fastapi.testclient import TestClient

from app.db import get_connection, get_db, init_db
from app.main import app


def test_startup_cria_tabela_produtos_no_banco_padrao(tmp_path, monkeypatch):
    db_path = tmp_path / "catalogo_teste.db"
    monkeypatch.setattr("app.main.get_connection", lambda: get_connection(str(db_path)))

    with TestClient(app):
        pass

    conn = get_connection(str(db_path))
    tabelas = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='produtos'"
    ).fetchall()
    conn.close()

    assert len(tabelas) == 1


def test_app_expoe_rotas_de_produtos_fim_a_fim(conn):
    app.dependency_overrides[get_db] = lambda: conn
    try:
        with TestClient(app) as client:
            resposta = client.post(
                "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
            )
            assert resposta.status_code == 201

            produto_id = resposta.json()["id"]
            resposta = client.get(f"/produtos/{produto_id}")
            assert resposta.status_code == 200

            resposta = client.get("/produtos/999")
            assert resposta.status_code == 404
    finally:
        app.dependency_overrides.clear()
