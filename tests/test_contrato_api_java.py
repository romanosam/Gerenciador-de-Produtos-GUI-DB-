"""
Teste de contrato contra a API em Java de verdade.

Só roda quando PRODUTOS_API_URL_TESTE aponta para uma API no ar, por exemplo:

  PRODUTOS_API_URL_TESTE=http://localhost:8080 python -m unittest tests.test_contrato_api_java

No GitHub Actions, o job "contrato" sobe o Projeto-API-para-Java e roda este teste,
garantindo que o app desktop e a API continuam falando a mesma língua.
"""
import os
import unittest

from AppAPI import AppAPI, ErroAPI

URL = os.getenv('PRODUTOS_API_URL_TESTE')


@unittest.skipUnless(URL, 'defina PRODUTOS_API_URL_TESTE para testar contra a API real')
class ContratoApiJavaTest(unittest.TestCase):
    def setUp(self):
        self.db = AppAPI(URL)

    def test_ciclo_completo(self):
        id_ = self.db.inserir_dados('Contrato desktop', 10.5, 2)
        try:
            self.assertIn((id_, 'Contrato desktop', 2, 10.5), self.db.selecionar_dados())
            self.db.atualizar_dados(id_, 'Contrato desktop v2', 11.0, 4)
            self.assertIn((id_, 'Contrato desktop v2', 4, 11.0), self.db.selecionar_dados())
        finally:
            self.db.excluir_dados(id_)
        self.assertNotIn(id_, [linha[0] for linha in self.db.selecionar_dados()])

    def test_validacao_devolve_erros_por_campo(self):
        with self.assertRaises(ErroAPI) as contexto:
            self.db.inserir_dados('', -1, -1)
        self.assertEqual(contexto.exception.status, 400)
        self.assertEqual(set(contexto.exception.erros), {'nome', 'preco', 'quantidade'})

    def test_produto_inexistente(self):
        with self.assertRaises(ErroAPI) as contexto:
            self.db.atualizar_dados(987654321, 'X', 1, 1)
        self.assertEqual(contexto.exception.status, 404)


if __name__ == '__main__':
    unittest.main()
