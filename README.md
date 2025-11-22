# Gerenciador de Produtos (GUI + DB)

Breve aplicação GUI em Tkinter que usa um adaptador leve (`AppBD`) para armazenar
produtos (id, nome, preço). O projeto foi organizado para funcionar com SQLite
local por padrão e pode ser adaptado para PostgreSQL quando variáveis de
ambiente forem fornecidas.

**Principais arquivos**
- `AppGUI.py` — interface gráfica (Tkinter). Executa o CRUD (criar, ler, editar, excluir).
- `AppBD.py` — adaptador de banco de dados (por padrão usa SQLite `produtos.db`).
- `cria_tabela.py` — cria a tabela `produtos`. Detecta Postgres via `PGHOST` ou usa SQLite.
- `gerar_dados.py` — (opcional) gerador de dados com Faker (ver notas).

**Requisitos**
- Python 3.8+ (testado em 3.13). Tkinter vem com CPython (Windows). 
- Virtualenv recomendado.

**Dependências Python**
- `Faker` — usado por `gerar_dados.py` (opcional).
- `psycopg2-binary` — opcional, só se for usar Postgres diretamente.

Um `requirements.txt` de exemplo acompanha o projeto.

**Configuração (PowerShell / Windows)**

1. Abra PowerShell na pasta do projeto:

```pwsh
cd "C:/Users/samuq/OneDrive/Área de Trabalho/Pynthon testes"
```

2. Crie e ative um venv (se ainda não existir):

```pwsh
python -m venv .venv
& "./.venv/Scripts/Activate.ps1"
```

3. Instale dependências (recomendado):

```pwsh
python -m pip install -r requirements.txt
```

**Criar a tabela**
- Para criar a tabela usando o banco SQLite local (padrão):

```pwsh
python cria_tabela.py
```

- Para forçar criação em um arquivo SQLite específico:

```pwsh
python cria_tabela.py --sqlite meus_produtos.db
```

- Para criar a tabela em um servidor PostgreSQL (exige `psycopg2-binary` e servidor ativo):

```pwsh
$env:PGHOST = '127.0.0.1'
$env:PGPORT = '5432'
$env:PGUSER = 'postgres'
$env:PGPASSWORD = 'senha123'
$env:PGDATABASE = 'postgres'
python cria_tabela.py
```

Ou execute via Docker (rápido para testar):

```pwsh
# Iniciar container Postgres (exemplo)
docker run --name pg-local -e POSTGRES_PASSWORD=senha123 -e POSTGRES_USER=postgres -e POSTGRES_DB=postgres -p 5432:5432 -d postgres:15

# Depois, criar tabela usando as variáveis de ambiente conforme acima
```

**Executar a GUI**

```pwsh
python AppGUI.py
```

Use os botões na interface para inserir/editar/excluir produtos.

**Gerar dados falsos**
- O arquivo `gerar_dados.py` usa `Faker` e atualmente espera um módulo `conectar.py`.
- Para popular rapidamente a tabela em SQLite, você pode executar o `AppBD.py` direto (ele insere amostras se a tabela estiver vazia):

```pwsh
python -c "from AppBD import AppBD; db=AppBD('produtos.db'); print(db.selecionar_dados()); db.close()"
```

Ou modifique `gerar_dados.py` para importar `AppBD` e chamar `inserir_dados(nome, preco)` em vez de `conectar`.

**Solução de problemas**
- Erro `ModuleNotFoundError: No module named 'psycopg2'`: instale `psycopg2-binary` ou use SQLite.
- Erro `OperationalError: connection to server at "127.0.0.1" ... Connection refused`: o Postgres não está em execução na máquina. Verifique serviços do Windows ou execute um container Docker.
- `docker: The term 'docker' is not recognized`: instale Docker Desktop e reinicie o PowerShell.

**Extensões possíveis**
- Adaptar `AppBD` para detectar automaticamente uma URL/DSN e conectar ao Postgres.
- Melhorar validação de entradas, adicionar pesquisa e paginação na GUI.

Se quiser, eu posso: criar uma versão de `gerar_dados.py` que usa `AppBD`, adicionar `requirements.txt` (já incluído) ou adaptar `AppBD` para usar Postgres quando for detectado um DSN.

---
Arquivo criado automaticamente pelo assistente. Sinta-se livre para editar e personalizar.
