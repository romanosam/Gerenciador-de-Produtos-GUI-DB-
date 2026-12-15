import os
import tempfile
import unittest

from AppBD import AppBD


class AppBDTest(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.pasta.name, "teste.db")
        self.db = AppBD(self.caminho)

    def tearDown(self):
        self.db.close()
        self.pasta.cleanup()

    def test_tabela_comeca_vazia(self):
        self.assertEqual(self.db.selecionar_dados(), [])

    def test_inserir_devolve_id_e_aparece_na_listagem(self):
        novo_id = self.db.inserir_dados("Teclado", 120.5)
        self.assertEqual(self.db.selecionar_dados(), [(novo_id, "Teclado", 120.5)])

    def test_listagem_vem_ordenada_por_id(self):
        primeiro = self.db.inserir_dados("A", 1.0)
        segundo = self.db.inserir_dados("B", 2.0)
        ids = [linha[0] for linha in self.db.selecionar_dados()]
        self.assertEqual(ids, [primeiro, segundo])

    def test_atualizar_altera_nome_e_preco(self):
        produto_id = self.db.inserir_dados("Mouse", 40.0)
        self.db.atualizar_dados(produto_id, "Mouse Gamer", 99.9)
        self.assertEqual(self.db.selecionar_dados(), [(produto_id, "Mouse Gamer", 99.9)])

    def test_excluir_remove_apenas_o_produto_escolhido(self):
        manter = self.db.inserir_dados("Monitor", 800.0)
        apagar = self.db.inserir_dados("Webcam", 150.0)
        self.db.excluir_dados(apagar)
        self.assertEqual(self.db.selecionar_dados(), [(manter, "Monitor", 800.0)])

    def test_dados_persistem_apos_reabrir_o_arquivo(self):
        self.db.inserir_dados("Headset", 200.0)
        self.db.close()
        self.db = AppBD(self.caminho)
        self.assertEqual([linha[1:] for linha in self.db.selecionar_dados()], [("Headset", 200.0)])

    def test_nome_e_obrigatorio(self):
        import sqlite3

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.inserir_dados(None, 10.0)

    def test_consultas_sao_parametrizadas(self):
        nome_malicioso = "x'); DROP TABLE produtos; --"
        self.db.inserir_dados(nome_malicioso, 1.0)
        self.assertEqual(self.db.selecionar_dados()[0][1], nome_malicioso)


if __name__ == "__main__":
    unittest.main()
