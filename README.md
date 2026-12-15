# Gerenciador de Produtos (GUI + DB)

Aplicação desktop em **Python** com interface gráfica em **Tkinter** para cadastro de produtos (código, nome e preço), com persistência em **SQLite**. Implementa um CRUD completo: criar, listar, editar e excluir produtos.

## ✨ Funcionalidades

- Cadastro de produtos com nome e preço
- Listagem em tabela (`ttk.Treeview`)
- Edição e exclusão de registros selecionados
- Banco SQLite criado automaticamente na primeira execução
- Script opcional para criar a tabela em **PostgreSQL**

## 🛠️ Tecnologias

- Python 3.8+ (testado no 3.13)
- Tkinter (interface gráfica)
- SQLite (`sqlite3`, biblioteca padrão)
- PostgreSQL via `psycopg2` (opcional)

## 📁 Estrutura

| Arquivo | Descrição |
|---|---|
| `AppGUI.py` | Interface gráfica e ponto de entrada da aplicação |
| `AppBD.py` | Camada de acesso a dados (CRUD em SQLite) |
| `cria_tabela.py` | Cria a tabela `produtos` em SQLite ou PostgreSQL |
| `requirements.txt` | Dependência opcional para PostgreSQL |

## 🚀 Como executar

1. Clone o repositório:

   ```bash
   git clone https://github.com/romanosam/Gerenciador-de-Produtos-GUI-DB-.git
   cd Gerenciador-de-Produtos-GUI-DB-
   ```

2. (Opcional) Crie um ambiente virtual:

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux / macOS
   source .venv/bin/activate
   ```

3. Execute a aplicação:

   ```bash
   python AppGUI.py
   ```

O arquivo `produtos.db` é criado automaticamente na pasta do projeto. O app usa apenas a biblioteca padrão do Python, então não é preciso instalar dependências para rodar com SQLite.

> No Linux, pode ser necessário instalar o Tkinter separadamente (ex.: `sudo apt install python3-tk`).

### Popular com dados de exemplo

Para inserir 5 produtos de exemplo quando a tabela estiver vazia:

```bash
python AppBD.py
```

## 🐘 Usando PostgreSQL (opcional)

O script `cria_tabela.py` cria a tabela em PostgreSQL quando a variável `PGHOST` está definida; caso contrário, usa SQLite.

```bash
pip install -r requirements.txt

# Linux / macOS
export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres PGPASSWORD=sua_senha PGDATABASE=postgres
python cria_tabela.py
```

No PowerShell, defina as variáveis com `$env:PGHOST = '127.0.0.1'` (e assim por diante).

Para testar rapidamente com Docker:

```bash
docker run --name pg-local -e POSTGRES_PASSWORD=sua_senha -p 5432:5432 -d postgres:15
```

Outras opções do script:

```bash
python cria_tabela.py --sqlite meus_produtos.db   # força um arquivo SQLite específico
python cria_tabela.py --drop                      # apaga e recria a tabela (remove os dados)
```

> A interface gráfica (`AppGUI.py`) usa SQLite. O suporte a PostgreSQL está, por enquanto, apenas no script de criação da tabela.

## 🔧 Solução de problemas

- **`ModuleNotFoundError: No module named 'psycopg2'`**: rode `pip install -r requirements.txt` ou use SQLite.
- **`Connection refused` ao usar PostgreSQL**: verifique se o servidor está em execução (ou suba o container Docker acima).

## 🗺️ Próximos passos

- Adaptar `AppBD` para conectar ao PostgreSQL quando houver configuração
- Validação de entradas, busca e paginação na interface
- Testes automatizados para a camada de dados
