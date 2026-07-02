from fastapi import APIRouter, Depends, HTTPException, Query

from app.db import get_db
from app.repository import atualizar, criar, listar, obter, remover
from app.schemas import ProdutoCreate, ProdutoOut, ProdutoUpdate

router = APIRouter(prefix="/produtos", tags=["produtos"])


@router.post("", response_model=ProdutoOut, status_code=201)
def criar_produto(dados: ProdutoCreate, conn=Depends(get_db)):
    return criar(conn, dados)


@router.get("", response_model=list[ProdutoOut])
def listar_produtos(ativo: bool | None = Query(default=None), conn=Depends(get_db)):
    return listar(conn, ativo)


@router.get("/{produto_id}", response_model=ProdutoOut)
def obter_produto(produto_id: int, conn=Depends(get_db)):
    produto = obter(conn, produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


@router.put("/{produto_id}", response_model=ProdutoOut)
def atualizar_produto(produto_id: int, dados: ProdutoUpdate, conn=Depends(get_db)):
    produto = atualizar(conn, produto_id, dados)
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


@router.delete("/{produto_id}", response_model=ProdutoOut)
def remover_produto(produto_id: int, conn=Depends(get_db)):
    produto = obter(conn, produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    remover(conn, produto_id)
    return obter(conn, produto_id)
