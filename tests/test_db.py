from app.db import get_connection, init_db


def test_init_db_cria_tabela_produtos():
    conn = get_connection(":memory:")
    init_db(conn)

    tabelas = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='produtos'"
    ).fetchall()

    assert len(tabelas) == 1


def test_init_db_cria_colunas_esperadas():
    conn = get_connection(":memory:")
    init_db(conn)

    colunas = {linha["name"] for linha in conn.execute("PRAGMA table_info(produtos)")}

    assert colunas == {"id", "nome", "preco", "estoque", "ativo"}


def test_init_db_e_idempotente():
    conn = get_connection(":memory:")
    init_db(conn)
    init_db(conn)  # não deve levantar erro ao rodar novamente

    tabelas = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='produtos'"
    ).fetchall()

    assert len(tabelas) == 1
