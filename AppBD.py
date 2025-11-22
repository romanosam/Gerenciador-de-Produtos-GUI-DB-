"""
AppBD

Lightweight database adapter class used by the GUI.
This implementation uses SQLite when given a file path (e.g. 'produtos.db').
It provides the methods the GUI expects: criar_tabela, selecionar_dados,
inserir_dados, atualizar_dados, excluir_dados, close.
"""
import sqlite3
from typing import List, Tuple


class AppBD:
    def __init__(self, db_path: str = 'produtos.db'):
        """Open (or create) an SQLite database file and prepare the table."""
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cur = self.conn.cursor()
        self.criar_tabela()

    def criar_tabela(self) -> None:
        """Create the `produtos` table if it doesn't exist."""
        sql = '''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco REAL NOT NULL
        );
        '''
        self.cur.execute(sql)
        self.conn.commit()

    def selecionar_dados(self) -> List[Tuple]:
        """Return all rows from produtos as a list of tuples (id, nome, preco)."""
        self.cur.execute('SELECT id, nome, preco FROM produtos ORDER BY id')
        rows = self.cur.fetchall()
        return [(r['id'], r['nome'], r['preco']) for r in rows]

    def inserir_dados(self, nome: str, preco: float) -> int:
        """Insert a new produto and return the inserted row id."""
        self.cur.execute('INSERT INTO produtos (nome, preco) VALUES (?, ?)', (nome, preco))
        self.conn.commit()
        return self.cur.lastrowid

    def atualizar_dados(self, id: int, nome: str, preco: float) -> None:
        self.cur.execute('UPDATE produtos SET nome = ?, preco = ? WHERE id = ?', (nome, preco, id))
        self.conn.commit()

    def excluir_dados(self, id: int) -> None:
        self.cur.execute('DELETE FROM produtos WHERE id = ?', (id,))
        self.conn.commit()

    def close(self) -> None:
        self.cur.close()
        self.conn.close()


if __name__ == '__main__':
    db = AppBD('produtos.db')
    print('DB ready — produtos table exists')
    # Insert sample data if table empty
    if not db.selecionar_dados():
        for i in range(5):
            db.inserir_dados(f'Produto {i+1}', round((i+1) * 3.5, 2))
        print('Inserted sample rows')
    print(db.selecionar_dados())