import os
import sqlite3
import tempfile
import unittest

import cria_tabela
import gerar_dados
from AppBD import AppBD


class CriaTabelaTest(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.pasta.name, "tabela.db")

    def tearDown(self):
        self.pasta.cleanup()

    def colunas(self):
        conn = sqlite3.connect(self.caminho)
        try:
            return [linha[1] for linha in conn.execute("PRAGMA table_info(produtos)")]
        finally:
            conn.close()

    def test_cria_tabela_com_as_colunas_esperadas(self):
        cria_tabela.create_in_sqlite(self.caminho)
        self.assertEqual(self.colunas(), ["id", "nome", "preco", "quantidade"])

    def test_pode_ser_executado_duas_vezes_sem_apagar_dados(self):
        cria_tabela.create_in_sqlite(self.caminho)
        conn = sqlite3.connect(self.caminho)
        conn.execute("INSERT INTO produtos (nome, preco) VALUES ('X', 1)")
        conn.commit()
        conn.close()
        cria_tabela.create_in_sqlite(self.caminho)
        conn = sqlite3.connect(self.caminho)
        total = conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
        conn.close()
        self.assertEqual(total, 1)

    def test_drop_apaga_os_dados(self):
        cria_tabela.create_in_sqlite(self.caminho)
        conn = sqlite3.connect(self.caminho)
        conn.execute("INSERT INTO produtos (nome, preco) VALUES ('X', 1)")
        conn.commit()
        conn.close()
        cria_tabela.create_in_sqlite(self.caminho, drop=True)
        conn = sqlite3.connect(self.caminho)
        total = conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
        conn.close()
        self.assertEqual(total, 0)


class GerarDadosTest(unittest.TestCase):
    def test_insere_a_quantidade_pedida_com_precos_validos(self):
        with tempfile.TemporaryDirectory() as pasta:
            db = AppBD(os.path.join(pasta, "dados.db"))
            inseridos = gerar_dados.gerar(db, 7, semente=1)
            linhas = db.selecionar_dados()
            db.close()
        self.assertEqual(inseridos, 7)
        self.assertEqual(len(linhas), 7)
        self.assertTrue(all(preco > 0 and estoque >= 0 for _, _, estoque, preco in linhas))

    def test_mesma_semente_gera_os_mesmos_dados(self):
        with tempfile.TemporaryDirectory() as pasta:
            a = AppBD(os.path.join(pasta, "a.db"))
            b = AppBD(os.path.join(pasta, "b.db"))
            gerar_dados.gerar(a, 5, semente=42)
            gerar_dados.gerar(b, 5, semente=42)
            iguais = a.selecionar_dados() == b.selecionar_dados()
            a.close()
            b.close()
        self.assertTrue(iguais)


if __name__ == "__main__":
    unittest.main()
