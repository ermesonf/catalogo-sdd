def test_criar_produto_retorna_201_com_id(client):
    resposta = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["id"] is not None
    assert corpo["nome"] == "Caneta"
    assert corpo["ativo"] is True


def test_criar_produto_preco_zero_retorna_422(client):
    resposta = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 0, "estoque": 10}
    )

    assert resposta.status_code == 422


def test_criar_produto_preco_negativo_retorna_422(client):
    resposta = client.post(
        "/produtos", json={"nome": "Caneta", "preco": -1, "estoque": 10}
    )

    assert resposta.status_code == 422


def test_criar_produto_nome_de_um_caractere_retorna_422(client):
    resposta = client.post(
        "/produtos", json={"nome": "C", "preco": 1.5, "estoque": 10}
    )

    assert resposta.status_code == 422


def test_listar_produtos_retorna_200(client):
    client.post("/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10})

    resposta = client.get("/produtos")

    assert resposta.status_code == 200
    assert len(resposta.json()) == 1


def test_listar_produtos_filtra_por_ativo(client):
    criado = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    ).json()
    client.post("/produtos", json={"nome": "Lapis", "preco": 0.9, "estoque": 5})
    client.delete(f"/produtos/{criado['id']}")

    ativos = client.get("/produtos", params={"ativo": True}).json()
    inativos = client.get("/produtos", params={"ativo": False}).json()

    assert len(ativos) == 1
    assert ativos[0]["nome"] == "Lapis"
    assert len(inativos) == 1
    assert inativos[0]["nome"] == "Caneta"


def test_obter_produto_existente_retorna_200(client):
    criado = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    ).json()

    resposta = client.get(f"/produtos/{criado['id']}")

    assert resposta.status_code == 200
    assert resposta.json()["id"] == criado["id"]


def test_obter_produto_inexistente_retorna_404(client):
    resposta = client.get("/produtos/999")

    assert resposta.status_code == 404


def test_atualizar_produto_existente_retorna_200(client):
    criado = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    ).json()

    resposta = client.put(
        f"/produtos/{criado['id']}",
        json={"nome": "Caneta Azul", "preco": 2.0, "estoque": 20},
    )

    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Caneta Azul"


def test_atualizar_produto_inexistente_retorna_404(client):
    resposta = client.put(
        "/produtos/999", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    )

    assert resposta.status_code == 404


def test_atualizar_produto_dados_invalidos_retorna_422(client):
    criado = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    ).json()

    resposta = client.put(
        f"/produtos/{criado['id']}", json={"nome": "C", "preco": 0, "estoque": -1}
    )

    assert resposta.status_code == 422


def test_remover_produto_marca_como_inativo_e_nao_apaga(client, conn):
    criado = client.post(
        "/produtos", json={"nome": "Caneta", "preco": 1.5, "estoque": 10}
    ).json()

    resposta = client.delete(f"/produtos/{criado['id']}")

    assert resposta.status_code == 200
    assert resposta.json()["ativo"] is False
    linha = conn.execute(
        "SELECT * FROM produtos WHERE id = ?", (criado["id"],)
    ).fetchone()
    assert linha is not None


def test_remover_produto_inexistente_retorna_404(client):
    resposta = client.delete("/produtos/999")

    assert resposta.status_code == 404
