# Gerenciador de Produtos (GUI + banco de dados)

Aplicativo desktop em Python com interface gráfica Tkinter para controlar produtos e estoque. Funciona **sozinho, com SQLite local**, ou como **cliente desktop da [API REST em Spring Boot](https://github.com/romanosam/Projeto-API-para-Java)**, sem mudar uma linha da tela: os dois armazenamentos seguem a mesma interface (padrão *Adapter*).

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![CI](https://github.com/romanosam/Gerenciador-de-Produtos-GUI-DB-/actions/workflows/ci.yml/badge.svg)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

## Onde este projeto se encaixa

Ele faz parte de um pequeno sistema com **uma API e dois clientes**:

```text
                 ┌──────────────────────────────┐
                 │  Projeto-API-para-Java       │
                 │  Spring Boot · /api/produtos │
                 └──────────────┬───────────────┘
                     HTTP + JSON│
            ┌───────────────────┴───────────────────┐
┌───────────┴────────────┐              ┌───────────┴────────────┐
│ produtos-web           │              │ Gerenciador (este)     │
│ painel no navegador    │              │ app desktop Tkinter    │
└────────────────────────┘              └───────────┬────────────┘
                                                    │ sem API
                                             ┌──────┴──────┐
                                             │ SQLite local│
                                             └─────────────┘
```

Um teste de contrato no GitHub Actions sobe a API em Java de verdade e roda o app contra ela, então os dois projetos não se desencontram.

## Funcionalidades

- CRUD completo de produtos com **nome, quantidade em estoque e preço**.
- Busca pelo nome enquanto digita e ordenação clicando no cabeçalho das colunas.
- Resumo do estoque: produtos cadastrados, itens e valor total em reais.
- Preço aceita `12,50`, `12.50`, `1.234,56` e `R$ 12,50`; validação com as **mesmas regras da API** (nome até 120 caracteres, valores não negativos, 2 casas decimais).
- Confirmação antes de excluir.
- **Dois armazenamentos com a mesma interface:** `AppBD` (SQLite) e `AppAPI` (HTTP, só biblioteca padrão). Erros da API, como validação, 404 ou API fora do ar, aparecem como mensagem na tela.
- Bancos criados pela versão anterior ganham a coluna `quantidade` automaticamente, sem perder dados.
- Consultas SQL parametrizadas, sem concatenar texto do usuário.

## Como executar

Requisitos: Python 3.8 ou superior (testado no 3.13) com Tkinter. No Windows e no macOS o Tkinter já vem com o Python; no Ubuntu/Debian instale com `sudo apt install python3-tk`.

```bash
git clone https://github.com/romanosam/Gerenciador-de-Produtos-GUI-DB-.git
cd Gerenciador-de-Produtos-GUI-DB-
python AppGUI.py                               # SQLite local (produtos.db)
```

Para usar a API em Java como armazenamento, suba a API e aponte o app para ela:

```bash
# em outro terminal
git clone https://github.com/romanosam/Projeto-API-para-Java.git
cd Projeto-API-para-Java && mvn spring-boot:run

# de volta aqui
python AppGUI.py --api http://localhost:8080
# ou: PRODUTOS_API_URL=http://localhost:8080 python AppGUI.py
```

O título da janela mostra qual armazenamento está em uso.

Para começar com alguns produtos de exemplo, rode antes:

```bash
python gerar_dados.py          # insere 10 produtos em produtos.db
python gerar_dados.py 25       # ou escolha a quantidade
```

## Estrutura do projeto

| Arquivo | Papel |
| --- | --- |
| `AppGUI.py` | Interface gráfica (Tkinter); escolhe o armazenamento por `--api` ou `PRODUTOS_API_URL` |
| `AppBD.py` | Adaptador SQLite (`criar_tabela`, `selecionar_dados`, `inserir_dados`, `atualizar_dados`, `excluir_dados`) |
| `AppAPI.py` | Adaptador HTTP para a API em Java, com os mesmos métodos do `AppBD` |
| `validacao.py` | Regras do formulário e formatação em reais, sem depender do Tkinter |
| `cria_tabela.py` | Cria a tabela `produtos` em SQLite ou, se `PGHOST` estiver definido, em PostgreSQL |
| `gerar_dados.py` | Insere produtos de exemplo usando o `AppBD` |
| `tests/` | Testes automatizados (banco, API simulada, validação, scripts e contrato com a API real) |

A tela não tem SQL nem HTTP: para trocar o armazenamento, basta uma nova classe com os mesmos métodos.

## Banco de dados

A tabela `produtos` tem `id` (chave primária automática), `nome` (obrigatório), `preco` e `quantidade` (padrão 0).

O `cria_tabela.py` também cria a tabela em PostgreSQL, lendo as variáveis de ambiente `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` e `PGDATABASE` (exige `pip install -r requirements.txt`). A interface usa o SQLite do `AppBD` ou a API; para PostgreSQL de verdade, use a API em Java com o perfil `postgres`.

```bash
python cria_tabela.py                     # SQLite em produtos.db
python cria_tabela.py --sqlite outro.db   # SQLite em outro arquivo
python cria_tabela.py --drop              # recria a tabela (apaga os dados!)
```

## Testes

Os testes usam apenas a biblioteca padrão (`unittest`), bancos temporários e uma API simulada que roda na memória com o mesmo contrato da API em Java:

```bash
python -m unittest discover -s tests -t . -v
```

| Arquivo | O que cobre |
| --- | --- |
| `tests/test_appbd.py` | CRUD no SQLite e migração de bancos antigos |
| `tests/test_appapi.py` | `AppAPI` contra a API simulada: ciclo completo, erro 400 por campo, 404 e API fora do ar |
| `tests/test_validacao.py` | conversão de preço e quantidade, regras do formulário e formato em reais |
| `tests/test_scripts.py` | `cria_tabela.py` e `gerar_dados.py` |
| `tests/test_contrato_api_java.py` | o mesmo cliente contra a **API em Java real** (roda quando `PRODUTOS_API_URL_TESTE` está definido) |

No GitHub Actions, a cada push, os testes rodam em três versões do Python e um segundo job compila e sobe o `Projeto-API-para-Java` para rodar o teste de contrato.

## Próximos passos

- Empacotar como executável (PyInstaller) e publicar nas *Releases*.
- Autenticação quando a API passar a exigir login.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
