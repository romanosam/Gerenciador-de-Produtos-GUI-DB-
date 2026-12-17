import unittest

from validacao import (ErroValidacao, converter_preco, converter_quantidade,
                       formatar_reais, validar_formulario)


class ConverterPrecoTest(unittest.TestCase):
    def test_formatos_aceitos(self):
        for texto, esperado in [("12.50", 12.5), ("12,50", 12.5), ("1.234,56", 1234.56),
                                ("R$ 12,50", 12.5), ("0", 0.0)]:
            with self.subTest(texto=texto):
                self.assertEqual(converter_preco(texto), esperado)

    def test_rejeita_valores_invalidos(self):
        for texto in ["", "abc", "-1", "1,234", "nan", "inf"]:
            with self.subTest(texto=texto):
                with self.assertRaises(ErroValidacao):
                    converter_preco(texto)


class ConverterQuantidadeTest(unittest.TestCase):
    def test_vazio_vira_zero(self):
        self.assertEqual(converter_quantidade(" "), 0)

    def test_rejeita_negativo_e_fracao(self):
        for texto in ["-3", "2.5", "dez"]:
            with self.subTest(texto=texto):
                with self.assertRaises(ErroValidacao):
                    converter_quantidade(texto)


class ValidarFormularioTest(unittest.TestCase):
    def test_devolve_valores_convertidos(self):
        self.assertEqual(validar_formulario("  Mouse ", "40,90", "3"), ("Mouse", 40.9, 3))

    def test_nome_obrigatorio_e_com_limite(self):
        with self.assertRaises(ErroValidacao):
            validar_formulario("   ", "1", "1")
        with self.assertRaises(ErroValidacao):
            validar_formulario("x" * 121, "1", "1")


class FormatarReaisTest(unittest.TestCase):
    def test_formato_brasileiro(self):
        self.assertEqual(formatar_reais(12345.5), "R$ 12.345,50")
        self.assertEqual(formatar_reais(0), "R$ 0,00")


if __name__ == "__main__":
    unittest.main()
