# Gerenciador de Produtos (GUI + banco de dados)

Aplicativo desktop em Python com interface gráfica Tkinter para cadastrar, editar, listar e excluir produtos (código, nome e preço). O acesso ao banco fica isolado na classe `AppBD`, que usa SQLite, então não há nada para instalar além do próprio Python.

![Python](https://img.shields.io/badge/python-3.8%2B-3776AB)
![CI](https://github.com/romanosam/Gerenciador-de-Produtos-GUI-DB-/actions/workflows/ci.yml/badge.svg)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

## Funcionalidades

- CRUD completo de produtos: **Novo**, **Salvar**, **Editar**, **Excluir** e **Limpar campos**.
- Lista de produtos em uma tabela (`ttk.Treeview`); ao selecionar uma linha, os campos são preenchidos.
- Validação na tela: nome e preço obrigatórios, preço numérico e não negativo.
- Persistência em SQLite (`produtos.db`), criado automaticamente na primeira execução.
- Consultas SQL parametrizadas, sem concatenar texto do usuário.
- Script para popular o banco com produtos de exemplo e script para criar a tabela em SQLite ou PostgreSQL.

## Como executar

Requisitos: Python 3.8 ou superior (testado no 3.13) com Tkinter. No Windows e no macOS o Tkinter já vem com o Python; no Ubuntu/Debian instale com `sudo apt install python3-tk`.

```bash
git clone https://github.com/romanosam/Gerenciador-de-Produtos-GUI-DB-.git
cd Gerenciador-de-Produtos-GUI-DB-
python AppGUI.py
```

Para começar com alguns produtos de exemplo, rode antes:

```bash
python gerar_dados.py          # insere 10 produtos em produtos.db
python gerar_dados.py 25       # ou escolha a quantidade
```

## Estrutura do projeto

| Arquivo | Papel |
| --- | --- |
| `AppGUI.py` | Interface gráfica (Tkinter) e regras de validação da tela |
| `AppBD.py` | Adaptador de banco de dados em SQLite (`criar_tabela`, `selecionar_dados`, `inserir_dados`, `atualizar_dados`, `excluir_dados`) |
| `cria_tabela.py` | Cria a tabela `produtos` em SQLite ou, se `PGHOST` estiver definido, em PostgreSQL |
| `gerar_dados.py` | Insere produtos de exemplo usando o `AppBD` |
| `tests/` | Testes automatizados do banco e dos scripts |

A separação entre `AppGUI` e `AppBD` mantém a tela sem nenhum SQL: para trocar o banco, basta uma nova classe com os mesmos métodos.

## Banco de dados

A tabela `produtos` tem `id` (chave primária automática), `nome` (obrigatório) e `preco`.

O `cria_tabela.py` também cria a tabela em PostgreSQL, lendo as variáveis de ambiente `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` e `PGDATABASE` (exige `pip install -r requirements.txt`). A interface, por enquanto, usa apenas o SQLite do `AppBD`.

```bash
python cria_tabela.py                     # SQLite em produtos.db
python cria_tabela.py --sqlite outro.db   # SQLite em outro arquivo
python cria_tabela.py --drop              # recria a tabela (apaga os dados!)
```

## Testes

Os testes usam apenas a biblioteca padrão (`unittest`) e bancos temporários:

```bash
python -m unittest discover -s tests -t . -v
```

Eles rodam automaticamente no GitHub Actions a cada push, em várias versões do Python.

## Próximos passos

- Fazer o `AppBD` falar também com PostgreSQL, escolhendo o banco por variável de ambiente.
- Campo de busca e ordenação na tabela.
- Campo de quantidade em estoque.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
