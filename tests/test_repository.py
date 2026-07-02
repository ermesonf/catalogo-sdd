from app.repository import atualizar, criar, listar, obter, remover
from app.schemas import ProdutoCreate, ProdutoUpdate


def test_criar_produto_gera_id_e_ativo_verdadeiro(conn):
    produto = criar(conn, ProdutoCreate(nome="Caneta", preco=1.5, estoque=10))

    assert produto.id is not None
    assert produto.nome == "Caneta"
    assert produto.preco == 1.5
    assert produto.estoque == 10
    assert produto.ativo is True


def test_listar_retorna_todos_os_produtos(conn):
    criar(conn, ProdutoCreate(nome="Caneta", preco=1.5, estoque=10))
    criar(conn, ProdutoCreate(nome="Lapis", preco=0.9, estoque=5))

    produtos = listar(conn)

    assert len(produtos) == 2


def test_listar_filtra_por_ativo(conn):
    produto1 = criar(conn, ProdutoCreate(nome="Caneta", preco=1.5, estoque=10))
    criar(conn, ProdutoCreate(nome="Lapis", preco=0.9, estoque=5))
    remover(conn, produto1.id)

    ativos = listar(conn, ativo=True)
    inativos = listar(conn, ativo=False)

    assert len(ativos) == 1
    assert ativos[0].nome == "Lapis"
    assert len(inativos) == 1
    assert inativos[0].nome == "Caneta"


def test_obter_produto_existente(conn):
    criado = criar(conn, ProdutoCreate(nome="Caneta", preco=1.5, estoque=10))

    produto = obter(conn, criado.id)

    assert produto is not None
    assert produto.id == criado.id


def test_obter_produto_inexistente_retorna_none(conn):
    produto = obter(conn, 999)

    assert produto is None


def test_atualizar_produto_existente(conn):
    criado = criar(conn, ProdutoCreate(nome="Caneta", preco=1.5, estoque=10))

    atualizado = atualizar(
        conn, criado.id, ProdutoUpdate(nome="Caneta Azul", preco=2.0, estoque=20)
    )

    assert atualizado.nome == "Caneta Azul"
    assert atualizado.preco == 2.0
    assert atualizado.estoque == 20


def test_atualizar_produto_inexistente_retorna_none(conn):
    resultado = atualizar(
        conn, 999, ProdutoUpdate(nome="Caneta", preco=1.5, estoque=10)
    )

    assert resultado is None


def test_remover_marca_produto_como_inativo_sem_apagar_linha(conn):
    criado = criar(conn, ProdutoCreate(nome="Caneta", preco=1.5, estoque=10))

    resultado = remover(conn, criado.id)

    linha = conn.execute(
        "SELECT * FROM produtos WHERE id = ?", (criado.id,)
    ).fetchone()
    assert resultado is True
    assert linha is not None
    assert linha["ativo"] == 0


def test_remover_produto_inexistente_retorna_false(conn):
    resultado = remover(conn, 999)

    assert resultado is False
