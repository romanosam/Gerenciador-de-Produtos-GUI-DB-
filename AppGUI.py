"""
Interface gráfica (Tkinter) do Gerenciador de Produtos.

Funciona com dois armazenamentos, escolhidos na hora de abrir:

  python AppGUI.py                              # SQLite local (produtos.db)
  python AppGUI.py --api http://localhost:8080  # API REST em Java
  PRODUTOS_API_URL=http://localhost:8080 python AppGUI.py

A tela só conhece a interface comum de AppBD e AppAPI, então não tem SQL
nem HTTP aqui dentro.
"""
import argparse
import os
import tkinter as tk
from tkinter import ttk, messagebox

from AppAPI import AppAPI, ErroAPI
from AppBD import AppBD
from validacao import ErroValidacao, formatar_reais, validar_formulario


class PrincipalBD:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title(f"Gerenciador de Produtos · {getattr(db, 'descricao', 'SQLite local')}")
        self.edicao_id = None  # None == modo 'novo'; senão, id em edição
        self.registros = []
        self.create_widgets()
        self.carregarDadosIniciais()

    def create_widgets(self):
        form = ttk.Frame(self.root, padding=8)
        form.grid(row=0, column=0, sticky='we')

        campos = [("Código", 'txtcodigo'), ("Nome", 'txtnome'),
                  ("Quantidade", 'txtquantidade'), ("Preço", 'txtpreco')]
        for linha, (rotulo, atributo) in enumerate(campos):
            ttk.Label(form, text=rotulo).grid(row=linha, column=0, sticky='w', pady=2)
            entrada = ttk.Entry(form, width=36)
            entrada.grid(row=linha, column=1, sticky='w', pady=2)
            setattr(self, atributo, entrada)
        self.txtcodigo.config(state='disabled')

        botoes = ttk.Frame(self.root, padding=(8, 0))
        botoes.grid(row=1, column=0, sticky='we')
        for coluna, (texto, comando) in enumerate([
            ("Novo", self.novo), ("Salvar", self.salvar), ("Editar", self.editar),
            ("Excluir", self.excluir), ("Limpar campos", self.limpar_campos),
        ]):
            ttk.Button(botoes, text=texto, command=comando).grid(row=0, column=coluna, padx=2)

        busca = ttk.Frame(self.root, padding=8)
        busca.grid(row=2, column=0, sticky='we')
        ttk.Label(busca, text="Buscar").grid(row=0, column=0, sticky='w')
        self.txtbusca = ttk.Entry(busca, width=36)
        self.txtbusca.grid(row=0, column=1, sticky='w', padx=4)
        self.txtbusca.bind("<KeyRelease>", lambda _evento: self.preencher_tabela())

        self.tree = ttk.Treeview(self.root, columns=("id", "nome", "quantidade", "preco"), show='headings')
        for coluna, titulo, largura in [("id", "Código", 70), ("nome", "Nome", 220),
                                        ("quantidade", "Qtd.", 70), ("preco", "Preço", 110)]:
            self.tree.heading(coluna, text=titulo, command=lambda c=coluna: self.ordenar_por(c))
            self.tree.column(coluna, width=largura, anchor='e' if coluna != 'nome' else 'w')
        self.tree.grid(row=3, column=0, padx=8, sticky='nsew')
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        self.lblresumo = ttk.Label(self.root, padding=8)
        self.lblresumo.grid(row=4, column=0, sticky='w')
        self.root.rowconfigure(3, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.ordem = ("id", False)

    # Dados ---------------------------------------------------------------

    def executar(self, acao, *args):
        """Chama o armazenamento e devolve (deu_certo, resultado).

        Erros da API (fora do ar, validação, 404) viram uma mensagem na tela
        em vez de derrubar o programa.
        """
        try:
            return True, acao(*args)
        except ErroAPI as erro:
            messagebox.showerror('Erro na API', str(erro))
            return False, None

    def carregarDadosIniciais(self):
        ok, registros = self.executar(self.db.selecionar_dados)
        self.registros = registros if ok else []
        self.preencher_tabela()

    def preencher_tabela(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        termo = self.txtbusca.get().strip().casefold()
        coluna, reverso = self.ordem
        indice = ("id", "nome", "quantidade", "preco").index(coluna)
        visiveis = [r for r in self.registros if termo in r[1].casefold()]
        visiveis.sort(key=lambda r: r[indice].casefold() if isinstance(r[indice], str) else r[indice],
                      reverse=reverso)
        for id_, nome, quantidade, preco in visiveis:
            self.tree.insert("", tk.END, iid=str(id_), values=(id_, nome, quantidade, formatar_reais(preco)))
        total_itens = sum(r[2] for r in self.registros)
        valor = sum(r[2] * r[3] for r in self.registros)
        self.lblresumo.config(
            text=f"{len(self.registros)} produtos · {total_itens} itens em estoque · "
                 f"valor em estoque {formatar_reais(valor)}")

    def ordenar_por(self, coluna):
        atual, reverso = self.ordem
        self.ordem = (coluna, not reverso if atual == coluna else False)
        self.preencher_tabela()

    def registro_selecionado(self):
        selecionado = self.tree.focus()
        if not selecionado:
            return None
        return next((r for r in self.registros if str(r[0]) == selecionado), None)

    def on_tree_select(self, event):
        registro = self.registro_selecionado()
        if registro is None:
            return
        id_, nome, quantidade, preco = registro
        self._preencher(self.txtcodigo, id_)
        self._preencher(self.txtnome, nome)
        self._preencher(self.txtquantidade, quantidade)
        self._preencher(self.txtpreco, f'{preco:.2f}'.replace('.', ','))

    # Ações dos botões ----------------------------------------------------

    def novo(self):
        self.edicao_id = None
        self.limpar_campos()
        self.txtnome.focus_set()

    def salvar(self):
        try:
            nome, preco, quantidade = validar_formulario(
                self.txtnome.get(), self.txtpreco.get(), self.txtquantidade.get())
        except ErroValidacao as erro:
            messagebox.showwarning('Aviso', str(erro))
            return

        if self.edicao_id is None:
            ok, _ = self.executar(self.db.inserir_dados, nome, preco, quantidade)
        else:
            ok, _ = self.executar(self.db.atualizar_dados, int(self.edicao_id), nome, preco, quantidade)
        if not ok:
            return
        self.edicao_id = None
        self.carregarDadosIniciais()
        self.limpar_campos()

    def editar(self):
        registro = self.registro_selecionado()
        if registro is None:
            messagebox.showinfo('Info', 'Selecione um registro para editar.')
            return
        self.edicao_id = registro[0]
        self.txtnome.focus_set()

    def excluir(self):
        registro = self.registro_selecionado()
        if registro is None:
            messagebox.showinfo('Info', 'Selecione um registro para excluir.')
            return
        if not messagebox.askyesno('Confirmar', f'Excluir "{registro[1]}"?'):
            return
        self.executar(self.db.excluir_dados, int(registro[0]))
        self.carregarDadosIniciais()
        self.limpar_campos()

    def limpar_campos(self):
        for campo in (self.txtcodigo, self.txtnome, self.txtquantidade, self.txtpreco):
            self._preencher(campo, '')

    @staticmethod
    def _preencher(campo, valor):
        desabilitado = str(campo.cget('state')) == 'disabled'
        if desabilitado:
            campo.config(state='normal')
        campo.delete(0, tk.END)
        campo.insert(0, valor)
        if desabilitado:
            campo.config(state='disabled')


def criar_armazenamento(url_api=None, caminho_db='produtos.db'):
    """Escolhe o adaptador: API se houver URL, senão SQLite local."""
    url_api = url_api or os.getenv('PRODUTOS_API_URL')
    return AppAPI(url_api) if url_api else AppBD(caminho_db)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Gerenciador de Produtos')
    parser.add_argument('--api', metavar='URL', help='usa a API REST em vez do SQLite (ex.: http://localhost:8080)')
    parser.add_argument('--db', default='produtos.db', help='arquivo SQLite (padrão: produtos.db)')
    args = parser.parse_args()

    root = tk.Tk()
    app = PrincipalBD(root, criar_armazenamento(args.api, args.db))
    root.mainloop()
