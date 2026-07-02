# Plano de Implementação: Catálogo de Produtos

> Baseado em `specs/01-catalogo-produtos.md` e nos princípios de `.cursor/rules/constituicao.mdc`.
> Este documento é apenas planejamento — nenhum código será escrito nesta etapa.

## 1. Estrutura de pastas e arquivos

```
catalogo-sdd/
├── app/
│   ├── __init__.py
│   ├── main.py              # cria a instância FastAPI e inclui os routers
│   ├── db.py                 # conexão sqlite3 e criação da tabela "produtos"
│   ├── schemas.py             # modelos Pydantic: ProdutoCreate, ProdutoUpdate, ProdutoOut
│   ├── repository.py          # camada de acesso a dados (única a falar com o sqlite3)
│   └── routers/
│       ├── __init__.py
│       └── produtos.py        # endpoints HTTP de /produtos
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # fixtures: banco sqlite temporário + TestClient
│   ├── test_criar_produto.py
│   ├── test_listar_produtos.py
│   ├── test_obter_produto.py
│   ├── test_atualizar_produto.py
│   └── test_remover_produto.py
├── requirements.txt            # fastapi, uvicorn, pytest, httpx
└── specs/
    ├── 01-catalogo-produtos.md
    └── 02-plano.md             # este arquivo
```

**Justificativa das escolhas** (alinhadas à constituição):
- `db.py` isola o único ponto que abre conexão sqlite3 (sem ORM).
- `repository.py` é a única camada que executa SQL; `routers/produtos.py` nunca acessa o banco diretamente.
- `schemas.py` concentra toda validação Pydantic de entrada/saída.
- Sem hierarquia de classes: repositório e schemas usam funções e modelos simples, como pedido pelo `skill-endpoint.mdc`.
- `main.py` na raiz (já existente, gerado pelo uv) deixa de ser o ponto de entrada da API; a aplicação FastAPI passa a ser `app.main:app`, executada via `uvicorn app.main:app`.

## 2. Ordem das tarefas (da fundação ao topo)

1. **Dependências** — declarar `fastapi`, `uvicorn`, `pytest` e `httpx` (necessário para o `TestClient`) em `requirements.txt`.
2. **Banco de dados (`app/db.py`)** — função de conexão sqlite3 e função de inicialização que cria a tabela `produtos` (colunas equivalentes aos campos da entidade: id, nome, preco, estoque, ativo) caso não exista.
3. **Schemas (`app/schemas.py`)** — modelos Pydantic:
   - `ProdutoCreate`: nome (2–120 chars), preco (> 0), estoque (>= 0).
   - `ProdutoUpdate`: mesmos campos de `ProdutoCreate` (nome, preco, estoque), para o PUT.
   - `ProdutoOut`: id, nome, preco, estoque, ativo.
4. **Repositório (`app/repository.py`)** — funções puras que recebem/retornam schemas e falam com `db.py`:
   - `criar(dados: ProdutoCreate) -> ProdutoOut`
   - `listar(ativo: bool | None) -> list[ProdutoOut]`
   - `obter(produto_id: int) -> ProdutoOut | None`
   - `atualizar(produto_id: int, dados: ProdutoUpdate) -> ProdutoOut | None`
   - `remover(produto_id: int) -> bool` (faz update lógico de `ativo = false`, nunca `DELETE`)
5. **Rotas (`app/routers/produtos.py`)** — endpoints finos que só chamam o repositório e traduzem "não encontrado" em `HTTPException(404)`, seguindo o exemplo de `skill-endpoint.mdc`:
   - `POST /produtos` → 201
   - `GET /produtos` (com filtro opcional `?ativo=`) → 200
   - `GET /produtos/{id}` → 200 ou 404
   - `PUT /produtos/{id}` → 200 ou 404
   - `DELETE /produtos/{id}` → 200 ou 404 (remoção lógica)
6. **Aplicação (`app/main.py`)** — instancia o `FastAPI()`, chama a inicialização do banco e inclui o router de produtos.
7. **Testes (`tests/`)** — escritos por último em relação ao código de produção, mas cobrindo cada tarefa acima incrementalmente (ver seção 3). Usam um banco sqlite isolado por teste (arquivo temporário ou `:memory:`) via fixture em `conftest.py`, para não depender de estado entre execuções.

## 3. Testes por critério de aceitação

| Arquivo | Caso de teste | Critério de aceitação coberto |
|---|---|---|
| `test_criar_produto.py` | `test_criar_produto_sucesso` | POST retorna 201 com id gerado e demais campos corretos |
| `test_criar_produto.py` | `test_criar_produto_preco_zero_retorna_422` | "Criar produto com preço zero ou negativo retorna 422" |
| `test_criar_produto.py` | `test_criar_produto_preco_negativo_retorna_422` | idem (variação negativa) |
| `test_criar_produto.py` | `test_criar_produto_nome_curto_retorna_422` | "Criar produto com nome de 1 caractere retorna 422" |
| `test_criar_produto.py` | `test_criar_produto_estoque_negativo_retorna_422` | Regra da entidade (estoque >= 0), consistência de validação |
| `test_listar_produtos.py` | `test_listar_todos_produtos` | GET /produtos retorna lista com status 200 |
| `test_listar_produtos.py` | `test_listar_produtos_filtrando_por_ativo` | Filtro opcional `?ativo=true|false` funciona |
| `test_obter_produto.py` | `test_obter_produto_existente` | GET /produtos/{id} retorna o produto correto |
| `test_obter_produto.py` | `test_obter_produto_inexistente_retorna_404` | "Buscar um id inexistente retorna 404, nunca 500" |
| `test_atualizar_produto.py` | `test_atualizar_produto_existente` | PUT atualiza nome, preco, estoque e retorna 200 |
| `test_atualizar_produto.py` | `test_atualizar_produto_inexistente_retorna_404` | "Se não existir, 404" (regra de atualização) |
| `test_atualizar_produto.py` | `test_atualizar_produto_dados_invalidos_retorna_422` | Validação Pydantic reaplicada na atualização |
| `test_remover_produto.py` | `test_remover_produto_marca_como_inativo` | "DELETE não apaga a linha; apenas marca como inativo" (verifica no banco que a linha continua existindo com `ativo=false`) |
| `test_remover_produto.py` | `test_remover_produto_inexistente_retorna_404` | "Se não existir, 404" (regra de remoção) |

Cobertura cruzada: como nenhum teste espera status 500 em nenhum cenário (inválido, inexistente ou sucesso), o conjunto acima também comprova, por construção, o critério geral "Erros esperados retornam códigos HTTP apropriados, nunca 500".

## 4. Fora de escopo neste plano
- Autenticação/autorização (não mencionada na especificação).
- Paginação da listagem (não pedida; pode ser proposta depois, se necessário).
- Persistência além de SQLite local (fora da constituição do projeto).

---
Aguardando aprovação deste plano antes de iniciar a implementação.
