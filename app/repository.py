import sqlite3

from app.schemas import ProdutoCreate, ProdutoOut, ProdutoUpdate


def _linha_para_produto(linha: sqlite3.Row) -> ProdutoOut:
    return ProdutoOut(
        id=linha["id"],
        nome=linha["nome"],
        preco=linha["preco"],
        estoque=linha["estoque"],
        ativo=bool(linha["ativo"]),
    )


def criar(conn: sqlite3.Connection, dados: ProdutoCreate) -> ProdutoOut:
    cursor = conn.execute(
        "INSERT INTO produtos (nome, preco, estoque, ativo) VALUES (?, ?, ?, ?)",
        (dados.nome, dados.preco, dados.estoque, True),
    )
    conn.commit()
    return obter(conn, cursor.lastrowid)


def listar(conn: sqlite3.Connection, ativo: bool | None = None) -> list[ProdutoOut]:
    if ativo is None:
        linhas = conn.execute("SELECT * FROM produtos").fetchall()
    else:
        linhas = conn.execute(
            "SELECT * FROM produtos WHERE ativo = ?", (ativo,)
        ).fetchall()
    return [_linha_para_produto(linha) for linha in linhas]


def obter(conn: sqlite3.Connection, produto_id: int) -> ProdutoOut | None:
    linha = conn.execute(
        "SELECT * FROM produtos WHERE id = ?", (produto_id,)
    ).fetchone()
    if linha is None:
        return None
    return _linha_para_produto(linha)


def atualizar(
    conn: sqlite3.Connection, produto_id: int, dados: ProdutoUpdate
) -> ProdutoOut | None:
    if obter(conn, produto_id) is None:
        return None
    conn.execute(
        "UPDATE produtos SET nome = ?, preco = ?, estoque = ? WHERE id = ?",
        (dados.nome, dados.preco, dados.estoque, produto_id),
    )
    conn.commit()
    return obter(conn, produto_id)


def remover(conn: sqlite3.Connection, produto_id: int) -> bool:
    if obter(conn, produto_id) is None:
        return False
    conn.execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))
    conn.commit()
    return True
