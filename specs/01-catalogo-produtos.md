# Especificação: Catálogo de Produtos

## Objetivo
Permitir o gerenciamento de um catálogo de produtos via API REST.
## Entidade: Produto
- `id`: inteiro, gerado pelo sistema, único.
- `nome`: texto, obrigatório, entre 2 e 120 caracteres.
- `preco`: decimal, obrigatório, maior que zero.
- `estoque`: inteiro, obrigatório, maior ou igual a zero.
- `ativo`: booleano, padrão verdadeiro.
## Operações
1. **Criar produto**: POST /produtos
   - Recebe nome, preco, estoque. Retorna o produto criado com id. Status 201.
2. **Listar produtos**: GET /produtos
   - Aceita filtro opcional `?ativo=true|false`. Retorna lista. Status 200.
3. **Obter produto**: GET /produtos/{id}
   - Retorna o produto. Se não existir, status 404.
4. **Atualizar produto**: PUT /produtos/{id}
   - Atualiza nome, preco, estoque. Se não existir, 404.
5. **Remover produto**: DELETE /produtos/{id}
   - Remoção lógica: marca `ativo = false`. Se não existir, 404.
## Critérios de aceitação
- Criar produto com preço zero ou negativo retorna 422.
- Criar produto com nome de 1 caractere retorna 422.
- Buscar um id inexistente retorna 404, nunca 500.
- DELETE não apaga a linha; apenas marca como inativo.
- Há testes cobrindo cada critério acima.