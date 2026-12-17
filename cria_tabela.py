"""
cria_tabela.py

Creates the `produtos` table for the AppGUI / AppBD application.

Behavior:
- If Postgres connection environment variables are present (PGHOST), the script
  will attempt to create the table in Postgres using psycopg2.
- Otherwise it will create the table in a local SQLite database file (default
  `produtos.db`).

Usage:
  python cria_tabela.py           # create in sqlite (default)
  PGHOST=... python cria_tabela.py  # create in Postgres using env vars
  python cria_tabela.py --drop    # drop then create (dangerous: deletes data)

Environment vars for Postgres (optional):
  PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE

"""
import os
import argparse
import sys


PG_DDL = """
CREATE TABLE IF NOT EXISTS produtos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    preco NUMERIC(10,2) NOT NULL,
    quantidade INTEGER NOT NULL DEFAULT 0
);
"""

SQLITE_DDL = """
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    preco REAL NOT NULL,
    quantidade INTEGER NOT NULL DEFAULT 0
);
"""


def using_postgres() -> bool:
    return bool(os.getenv('PGHOST'))


def create_in_sqlite(db_path: str, drop: bool = False) -> None:
    import sqlite3

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    if drop:
        cur.execute('DROP TABLE IF EXISTS produtos')
        conn.commit()
        print('[sqlite] tabela produtos removida (drop)')
    cur.execute(SQLITE_DDL)
    conn.commit()
    conn.close()
    print(f'[sqlite] tabela produtos criada em {db_path}')


def create_in_postgres(drop: bool = False) -> None:
    try:
        import psycopg2
    except Exception as e:
        print('Erro: psycopg2 não instalado no ambiente. Instale com: pip install psycopg2-binary')
        raise

    conn_info = dict(
        host=os.getenv('PGHOST', '127.0.0.1'),
        port=os.getenv('PGPORT', '5432'),
        user=os.getenv('PGUSER', 'postgres'),
        password=os.getenv('PGPASSWORD', ''),
        dbname=os.getenv('PGDATABASE', 'postgres'),
    )

    dsn = "host={host} port={port} dbname={dbname} user={user} password={password}".format(**conn_info)
    conn = psycopg2.connect(dsn)
    cur = conn.cursor()
    if drop:
        cur.execute('DROP TABLE IF EXISTS produtos CASCADE;')
        conn.commit()
        print('[pg] tabela produtos removida (drop)')
    cur.execute(PG_DDL)
    conn.commit()
    cur.close()
    conn.close()
    print('[pg] tabela produtos criada (Postgres)')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--drop', action='store_true', help='Drop table before creating')
    parser.add_argument('--sqlite', help='Force SQLite path (overrides PG detection)')
    args = parser.parse_args()

    if args.sqlite:
        create_in_sqlite(args.sqlite, drop=args.drop)
        return

    if using_postgres():
        try:
            create_in_postgres(drop=args.drop)
        except Exception as e:
            print('Falha ao criar tabela no Postgres:', e)
            sys.exit(2)
    else:
        db_path = 'produtos.db'
        create_in_sqlite(db_path, drop=args.drop)


if __name__ == '__main__':
    main()
