import socket
import unittest

from AppAPI import AppAPI, ErroAPI
from tests.api_simulada import ApiSimulada


class AppAPITest(unittest.TestCase):
    def setUp(self):
        self.api = ApiSimulada().__enter__()
        self.db = AppAPI(self.api.url, tempo_limite=2)

    def tearDown(self):
        self.api.__exit__(None, None, None)

    def test_ciclo_completo_com_a_mesma_interface_do_appbd(self):
        self.db.criar_tabela()
        self.assertEqual(self.db.selecionar_dados(), [])
        id_ = self.db.inserir_dados("Teclado", 120.5, 3)
        self.assertEqual(self.db.selecionar_dados(), [(id_, "Teclado", 3, 120.5)])
        self.db.atualizar_dados(id_, "Teclado Gamer", 199.9, 5)
        self.assertEqual(self.db.selecionar_dados(), [(id_, "Teclado Gamer", 5, 199.9)])
        self.db.excluir_dados(id_)
        self.assertEqual(self.db.selecionar_dados(), [])

    def test_listagem_vem_ordenada_por_id(self):
        a = self.db.inserir_dados("A", 1.0)
        b = self.db.inserir_dados("B", 2.0)
        self.assertEqual([linha[0] for linha in self.db.selecionar_dados()], [a, b])

    def test_aceita_barra_no_fim_da_url(self):
        db = AppAPI(self.api.url + '/')
        db.inserir_dados("Mouse", 40.0)
        self.assertEqual(len(db.selecionar_dados()), 1)

    def test_erro_de_validacao_traz_os_campos(self):
        with self.assertRaises(ErroAPI) as contexto:
            self.db.inserir_dados("", 10.0)
        erro = contexto.exception
        self.assertEqual(erro.status, 400)
        self.assertIn("nome", erro.erros)
        self.assertIn("O nome é obrigatório", str(erro))

    def test_produto_inexistente_vira_404_com_mensagem_da_api(self):
        with self.assertRaises(ErroAPI) as contexto:
            self.db.excluir_dados(999)
        self.assertEqual(contexto.exception.status, 404)
        self.assertIn("999", str(contexto.exception))


class AppAPIForaDoArTest(unittest.TestCase):
    def test_api_fora_do_ar_gera_mensagem_amigavel(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            porta = s.getsockname()[1]
        db = AppAPI(f'http://127.0.0.1:{porta}', tempo_limite=1)
        with self.assertRaises(ErroAPI) as contexto:
            db.selecionar_dados()
        self.assertIsNone(contexto.exception.status)
        self.assertIn("Não foi possível conectar", str(contexto.exception))


if __name__ == "__main__":
    unittest.main()
