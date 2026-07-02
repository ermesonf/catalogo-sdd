from pydantic import BaseModel, Field


class ProdutoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    preco: float = Field(gt=0)
    estoque: int = Field(ge=0)


class ProdutoUpdate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    preco: float = Field(gt=0)
    estoque: int = Field(ge=0)


class ProdutoOut(BaseModel):
    id: int
    nome: str
    preco: float
    estoque: int
    ativo: bool = True
