import pytest
from pydantic import ValidationError

from app.schemas import ProdutoCreate, ProdutoOut, ProdutoUpdate


def test_produto_create_aceita_dados_validos():
    produto = ProdutoCreate(nome="Caneta", preco=1.5, estoque=10)

    assert produto.nome == "Caneta"
    assert produto.preco == 1.5
    assert produto.estoque == 10


def test_produto_create_rejeita_preco_zero():
    with pytest.raises(ValidationError):
        ProdutoCreate(nome="Caneta", preco=0, estoque=10)


def test_produto_create_rejeita_preco_negativo():
    with pytest.raises(ValidationError):
        ProdutoCreate(nome="Caneta", preco=-1, estoque=10)


def test_produto_create_rejeita_nome_de_um_caractere():
    with pytest.raises(ValidationError):
        ProdutoCreate(nome="C", preco=1.5, estoque=10)


def test_produto_create_rejeita_estoque_negativo():
    with pytest.raises(ValidationError):
        ProdutoCreate(nome="Caneta", preco=1.5, estoque=-1)


def test_produto_create_aceita_estoque_zero():
    produto = ProdutoCreate(nome="Caneta", preco=1.5, estoque=0)

    assert produto.estoque == 0


def test_produto_update_aplica_mesmas_regras_de_produto_create():
    with pytest.raises(ValidationError):
        ProdutoUpdate(nome="C", preco=0, estoque=-1)


def test_produto_out_tem_ativo_verdadeiro_por_padrao():
    produto = ProdutoOut(id=1, nome="Caneta", preco=1.5, estoque=10)

    assert produto.ativo is True
