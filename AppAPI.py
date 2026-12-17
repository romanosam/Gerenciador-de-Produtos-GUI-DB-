"""
AppAPI

Adaptador que guarda os produtos na API REST em Spring Boot
(https://github.com/romanosam/Projeto-API-para-Java) em vez do SQLite.

Tem os mesmos métodos do `AppBD`, então a interface funciona igual com
qualquer um dos dois. Usa só a biblioteca padrão (urllib), sem dependências.

Contrato usado:
  GET    /api/produtos          -> 200 [{id, nome, quantidade, preco}]
  POST   /api/produtos          -> 201 {id, ...}
  PUT    /api/produtos/{id}     -> 200 {id, ...}
  DELETE /api/produtos/{id}     -> 204
  Erros  -> Problem Details (RFC 9457): {"title", "status", "detail", "erros": {"campo": "mensagem"}}
"""
import json
import urllib.error
import urllib.request
from typing import List, Optional

from AppBD import Produto


class ErroAPI(Exception):
    """Falha ao falar com a API, com uma mensagem pronta para mostrar na tela."""

    def __init__(self, mensagem: str, status: Optional[int] = None, erros: Optional[dict] = None):
        super().__init__(mensagem)
        self.status = status
        self.erros = erros or {}

    def __str__(self) -> str:
        texto = self.args[0]
        if self.erros:
            detalhes = '\n'.join(f'- {campo}: {msg}' for campo, msg in self.erros.items())
            texto = f'{texto}\n{detalhes}'
        return texto


class AppAPI:
    def __init__(self, url_base: str = 'http://localhost:8080', tempo_limite: float = 5.0):
        self.url_base = url_base.rstrip('/')
        self.tempo_limite = tempo_limite
        self.descricao = f'API em {self.url_base}'

    # Mesma interface do AppBD -------------------------------------------

    def criar_tabela(self) -> None:
        """Na API o banco é responsabilidade do servidor: só confere se ela responde."""
        self._requisitar('GET', '/api/produtos')

    def selecionar_dados(self) -> List[Produto]:
        produtos = self._requisitar('GET', '/api/produtos') or []
        return [self._para_tupla(p) for p in sorted(produtos, key=lambda p: p['id'])]

    def inserir_dados(self, nome: str, preco: float, quantidade: int = 0) -> int:
        criado = self._requisitar('POST', '/api/produtos', self._corpo(nome, preco, quantidade))
        return int(criado['id'])

    def atualizar_dados(self, id: int, nome: str, preco: float, quantidade: int = 0) -> None:
        self._requisitar('PUT', f'/api/produtos/{int(id)}', self._corpo(nome, preco, quantidade))

    def excluir_dados(self, id: int) -> None:
        self._requisitar('DELETE', f'/api/produtos/{int(id)}')

    def close(self) -> None:
        """Nada a fechar: cada chamada abre e fecha a própria conexão."""

    # Detalhes de HTTP ----------------------------------------------------

    @staticmethod
    def _corpo(nome: str, preco: float, quantidade: int) -> dict:
        return {'nome': nome, 'preco': round(float(preco), 2), 'quantidade': int(quantidade)}

    @staticmethod
    def _para_tupla(produto: dict) -> Produto:
        return (
            int(produto['id']),
            produto['nome'],
            int(produto.get('quantidade') or 0),
            float(produto['preco']),
        )

    def _requisitar(self, metodo: str, caminho: str, corpo: Optional[dict] = None):
        dados = json.dumps(corpo).encode('utf-8') if corpo is not None else None
        pedido = urllib.request.Request(
            self.url_base + caminho,
            data=dados,
            method=metodo,
            headers={'Accept': 'application/json', 'Content-Type': 'application/json'},
        )
        try:
            with urllib.request.urlopen(pedido, timeout=self.tempo_limite) as resposta:
                conteudo = resposta.read()
                return json.loads(conteudo) if conteudo else None
        except urllib.error.HTTPError as erro:
            raise self._erro_http(erro) from None
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as erro:
            raise ErroAPI(
                f'Não foi possível conectar à API em {self.url_base}. '
                'Verifique se ela está rodando (mvn spring-boot:run).'
            ) from erro

    @staticmethod
    def _erro_http(erro: urllib.error.HTTPError) -> ErroAPI:
        try:
            corpo = json.loads(erro.read() or b'{}')
        except ValueError:
            corpo = {}
        if not isinstance(corpo, dict):
            corpo = {}
        mensagem = corpo.get('detail') or corpo.get('title') or f'A API respondeu com erro {erro.code}.'
        erros = corpo.get('erros') if isinstance(corpo.get('erros'), dict) else None
        return ErroAPI(mensagem, status=erro.code, erros=erros)
