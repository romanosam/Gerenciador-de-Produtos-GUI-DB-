"""
gerar_dados.py

Popula o banco com produtos de exemplo, útil para testar a interface.

Uso:
  python gerar_dados.py          # insere 10 produtos em produtos.db
  python gerar_dados.py 25       # insere 25 produtos
  python gerar_dados.py 25 meu.db
"""
import random
import sys

from AppBD import AppBD

ITENS = [
    "Teclado", "Mouse", "Monitor", "Headset", "Webcam", "Cabo HDMI",
    "Pen drive", "HD externo", "Mousepad", "Hub USB", "Roteador", "Nobreak",
]
VARIACOES = ["Básico", "Pro", "Gamer", "Compacto", "Premium"]


def gerar(db: AppBD, quantidade: int = 10, semente=None) -> int:
    """Insere `quantidade` produtos aleatórios e devolve quantos foram inseridos."""
    aleatorio = random.Random(semente)
    for _ in range(quantidade):
        nome = f"{aleatorio.choice(ITENS)} {aleatorio.choice(VARIACOES)}"
        preco = round(aleatorio.uniform(9.9, 999.9), 2)
        estoque = aleatorio.randint(0, 50)
        db.inserir_dados(nome, preco, estoque)
    return quantidade


def main(argv) -> None:
    quantidade = int(argv[1]) if len(argv) > 1 else 10
    caminho = argv[2] if len(argv) > 2 else "produtos.db"
    db = AppBD(caminho)
    inseridos = gerar(db, quantidade)
    db.close()
    print(f"{inseridos} produtos inseridos em {caminho}")


if __name__ == "__main__":
    main(sys.argv)
