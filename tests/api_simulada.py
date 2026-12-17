"""
API de mentira, na memória, com o mesmo contrato da API em Spring Boot
(rotas, status HTTP e erros no formato Problem Details). Usada só nos testes.
"""
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class _Tratador(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    @property
    def estado(self):
        return self.server.estado

    def _responder(self, status, corpo=None, tipo='application/json'):
        dados = json.dumps(corpo).encode() if corpo is not None else b''
        self.send_response(status)
        if dados:
            self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _problema(self, status, titulo, detalhe, erros=None):
        corpo = {'type': 'about:blank', 'title': titulo, 'status': status, 'detail': detalhe}
        if erros:
            corpo['erros'] = erros
        self._responder(status, corpo, 'application/problem+json')

    def _id(self):
        achado = re.fullmatch(r'/api/produtos/(\d+)', self.path)
        return int(achado.group(1)) if achado else None

    def _ler_valido(self):
        tamanho = int(self.headers.get('Content-Length') or 0)
        try:
            corpo = json.loads(self.rfile.read(tamanho) or b'null')
        except ValueError:
            corpo = None
        if not isinstance(corpo, dict):
            self._problema(400, 'Requisição inválida', 'Corpo da requisição ausente ou com formato inválido')
            return None
        erros = {}
        if not str(corpo.get('nome') or '').strip():
            erros['nome'] = 'O nome é obrigatório'
        if corpo.get('quantidade') is None:
            erros['quantidade'] = 'A quantidade é obrigatória'
        elif corpo['quantidade'] < 0:
            erros['quantidade'] = 'A quantidade não pode ser negativa'
        if corpo.get('preco') is None:
            erros['preco'] = 'O preço é obrigatório'
        elif corpo['preco'] < 0:
            erros['preco'] = 'O preço não pode ser negativo'
        if erros:
            self._problema(400, 'Dados inválidos', 'Há campos inválidos na requisição', erros)
            return None
        return {'nome': corpo['nome'], 'quantidade': corpo['quantidade'], 'preco': corpo['preco']}

    def _nao_encontrado(self, id_):
        self._problema(404, 'Recurso não encontrado', f'Produto não encontrado com id: {id_}')

    def do_GET(self):
        if self.path == '/api/produtos':
            return self._responder(200, list(self.estado['produtos'].values()))
        id_ = self._id()
        if id_ in self.estado['produtos']:
            return self._responder(200, self.estado['produtos'][id_])
        self._nao_encontrado(id_)

    def do_POST(self):
        if self.path != '/api/produtos':
            return self._problema(404, 'Não encontrado', self.path)
        dados = self._ler_valido()
        if dados is None:
            return
        self.estado['proximo'] += 1
        produto = {'id': self.estado['proximo'], **dados}
        self.estado['produtos'][produto['id']] = produto
        self._responder(201, produto)

    def do_PUT(self):
        id_ = self._id()
        if id_ not in self.estado['produtos']:
            return self._nao_encontrado(id_)
        dados = self._ler_valido()
        if dados is None:
            return
        self.estado['produtos'][id_] = {'id': id_, **dados}
        self._responder(200, self.estado['produtos'][id_])

    def do_DELETE(self):
        id_ = self._id()
        if self.estado['produtos'].pop(id_, None) is None:
            return self._nao_encontrado(id_)
        self._responder(204)


class ApiSimulada:
    """Sobe a API numa porta livre de localhost; use como gerenciador de contexto."""

    def __enter__(self):
        self.servidor = ThreadingHTTPServer(('127.0.0.1', 0), _Tratador)
        self.servidor.estado = {'produtos': {}, 'proximo': 0}
        self.url = f'http://127.0.0.1:{self.servidor.server_address[1]}'
        self.thread = threading.Thread(target=self.servidor.serve_forever, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.servidor.shutdown()
        self.servidor.server_close()
