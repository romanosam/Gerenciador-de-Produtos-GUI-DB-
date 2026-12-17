"""
Regras de validação do formulário, sem nenhuma dependência de interface.

Ficam separadas do Tkinter para poderem ser testadas sozinhas e seguem as
mesmas regras da API em Java (nome obrigatório até 120 caracteres, preço e
quantidade não negativos, preço com até 2 casas decimais).
"""
from decimal import Decimal, InvalidOperation
from typing import Tuple

NOME_MAXIMO = 120


class ErroValidacao(ValueError):
    pass


def converter_preco(texto: str) -> float:
    """Aceita '12.50', '12,50', '1.234,56' e 'R$ 12,50'."""
    limpo = texto.replace('R$', '').replace(' ', '').strip()
    if not limpo:
        raise ErroValidacao('Informe o preço.')
    if ',' in limpo:
        limpo = limpo.replace('.', '').replace(',', '.')
    try:
        valor = Decimal(limpo)
    except InvalidOperation:
        raise ErroValidacao('Preço inválido. Use um número, ex.: 12,50') from None
    if not valor.is_finite():
        raise ErroValidacao('Preço inválido. Use um número, ex.: 12,50')
    if valor < 0:
        raise ErroValidacao('O preço não pode ser negativo.')
    if valor != valor.quantize(Decimal('0.01')):
        raise ErroValidacao('O preço aceita no máximo 2 casas decimais.')
    return float(valor)


def converter_quantidade(texto: str) -> int:
    limpo = texto.strip()
    if not limpo:
        return 0
    if not limpo.lstrip('-').isdigit():
        raise ErroValidacao('A quantidade deve ser um número inteiro, ex.: 10')
    quantidade = int(limpo)
    if quantidade < 0:
        raise ErroValidacao('A quantidade não pode ser negativa.')
    return quantidade


def validar_formulario(nome: str, preco: str, quantidade: str) -> Tuple[str, float, int]:
    """Devolve (nome, preco, quantidade) já convertidos ou levanta ErroValidacao."""
    nome = nome.strip()
    if not nome:
        raise ErroValidacao('Informe o nome do produto.')
    if len(nome) > NOME_MAXIMO:
        raise ErroValidacao(f'O nome deve ter no máximo {NOME_MAXIMO} caracteres.')
    return nome, converter_preco(preco), converter_quantidade(quantidade)


def formatar_reais(valor: float) -> str:
    """12345.5 -> 'R$ 12.345,50'"""
    texto = f'{valor:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')
    return f'R$ {texto}'
