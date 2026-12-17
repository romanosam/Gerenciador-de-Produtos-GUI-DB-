"""
AppBD

Adaptador de banco de dados local (SQLite) usado pela interface.

Expõe os mesmos métodos que o `AppAPI`, então a tela não sabe (nem precisa
saber) se os produtos estão num arquivo local ou na API REST em Java:
criar_tabela, selecionar_dados, inserir_dados, atualizar_dados,
excluir_dados e close.

Cada produto é devolvido como a tupla (id, nome, quantidade, preco).
"""
import sqlite3
from typing import List, Tuple

Produto = Tuple[int, str, int, float]


class AppBD:
    descricao = "SQLite local"

    def __init__(self, db_path: str = 'produtos.db'):
        """Abre (ou cria) o arquivo SQLite e prepara a tabela."""
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cur = self.conn.cursor()
        self.criar_tabela()

    def criar_tabela(self) -> None:
        """Cria a tabela `produtos` e acrescenta `quantidade` em bancos antigos."""
        self.cur.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            quantidade INTEGER NOT NULL DEFAULT 0
        );
        ''')
        colunas = {linha['name'] for linha in self.cur.execute('PRAGMA table_info(produtos)')}
        if 'quantidade' not in colunas:
            # Migração de bancos criados pela versão anterior, que não tinha estoque.
            self.cur.execute('ALTER TABLE produtos ADD COLUMN quantidade INTEGER NOT NULL DEFAULT 0')
        self.conn.commit()

    def selecionar_dados(self) -> List[Produto]:
        """Devolve todos os produtos como tuplas (id, nome, quantidade, preco)."""
        self.cur.execute('SELECT id, nome, quantidade, preco FROM produtos ORDER BY id')
        return [(r['id'], r['nome'], r['quantidade'], r['preco']) for r in self.cur.fetchall()]

    def inserir_dados(self, nome: str, preco: float, quantidade: int = 0) -> int:
        """Insere um produto e devolve o id gerado."""
        self.cur.execute(
            'INSERT INTO produtos (nome, preco, quantidade) VALUES (?, ?, ?)',
            (nome, preco, quantidade),
        )
        self.conn.commit()
        return self.cur.lastrowid

    def atualizar_dados(self, id: int, nome: str, preco: float, quantidade: int = 0) -> None:
        self.cur.execute(
            'UPDATE produtos SET nome = ?, preco = ?, quantidade = ? WHERE id = ?',
            (nome, preco, quantidade, id),
        )
        self.conn.commit()

    def excluir_dados(self, id: int) -> None:
        self.cur.execute('DELETE FROM produtos WHERE id = ?', (id,))
        self.conn.commit()

    def close(self) -> None:
        self.cur.close()
        self.conn.close()


if __name__ == '__main__':
    db = AppBD('produtos.db')
    print('Banco pronto: a tabela produtos existe')
    if not db.selecionar_dados():
        for i in range(5):
            db.inserir_dados(f'Produto {i+1}', round((i+1) * 3.5, 2), (i + 1) * 10)
        print('Produtos de exemplo inseridos')
    print(db.selecionar_dados())
