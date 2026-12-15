import tkinter as tk
from tkinter import ttk, messagebox
from AppBD import AppBD


class PrincipalBD:
    def __init__(self, root, db: AppBD):
        self.root = root
        self.db = db
        self.root.title("Gerenciador de Produtos")
        self.edicao_id = None  # None == modo 'novo', otherwise id em edição
        self.create_widgets()
        self.carregarDadosIniciais()

    def create_widgets(self):
        # Labels / entries
        self.lblcodigo = tk.Label(self.root, text="Código")
        self.lblcodigo.grid(row=0, column=0, sticky='w')
        self.txtcodigo = tk.Entry(self.root, width=30)
        self.txtcodigo.grid(row=0, column=1, sticky='w')
        self.txtcodigo.config(state='disabled')

        self.lblnome = tk.Label(self.root, text="Nome")
        self.lblnome.grid(row=1, column=0, sticky='w')
        self.txtnome = tk.Entry(self.root, width=30)
        self.txtnome.grid(row=1, column=1, sticky='w')

        self.lblpreco = tk.Label(self.root, text="Preço")
        self.lblpreco.grid(row=2, column=0, sticky='w')
        self.txtpreco = tk.Entry(self.root, width=30)
        self.txtpreco.grid(row=2, column=1, sticky='w')

        # Buttons
        self.btnnovo = tk.Button(self.root, text="Novo", command=self.novo)
        self.btnnovo.grid(row=3, column=0, pady=6)
        self.btnsalvar = tk.Button(self.root, text="Salvar", command=self.salvar)
        self.btnsalvar.grid(row=3, column=1, pady=6)

        self.btneditar = tk.Button(self.root, text="Editar", command=self.editar)
        self.btneditar.grid(row=4, column=0)
        self.btnexcluir = tk.Button(self.root, text="Excluir", command=self.excluir)
        self.btnexcluir.grid(row=4, column=1)
        self.btnlimpar = tk.Button(self.root, text="Limpar Campos", command=self.limpar_campos)
        self.btnlimpar.grid(row=5, column=0, columnspan=2, sticky='we')

        # Treeview
        self.tree = ttk.Treeview(self.root, columns=("id", "nome", "preco"), show='headings')
        self.tree.heading("id", text="Código")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("preco", text="Preço")
        self.tree.column("id", width=80)
        self.tree.column("nome", width=200)
        self.tree.column("preco", width=100)
        self.tree.grid(row=6, column=0, columnspan=2, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def carregarDadosIniciais(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        registros = self.db.selecionar_dados()
        for row in registros:
            self.tree.insert("", tk.END, values=row)

    def on_tree_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, 'values')
        # preencher campos
        self.txtcodigo.config(state='normal')
        self.txtcodigo.delete(0, tk.END)
        self.txtcodigo.insert(0, values[0])
        self.txtcodigo.config(state='disabled')
        self.txtnome.delete(0, tk.END)
        self.txtnome.insert(0, values[1])
        self.txtpreco.delete(0, tk.END)
        self.txtpreco.insert(0, values[2])

    def novo(self):
        self.edicao_id = None
        self.txtcodigo.config(state='normal')
        self.txtcodigo.delete(0, tk.END)
        self.txtcodigo.config(state='disabled')
        self.txtnome.delete(0, tk.END)
        self.txtpreco.delete(0, tk.END)

    def salvar(self):
        nome = self.txtnome.get().strip()
        preco_text = self.txtpreco.get().strip()
        if not nome or not preco_text:
            messagebox.showwarning('Aviso', 'Preencha nome e preço antes de salvar.')
            return
        try:
            preco = float(preco_text)
        except ValueError:
            messagebox.showerror('Erro', 'Preço inválido. Use um número, ex: 12.50')
            return
        if preco < 0:
            messagebox.showerror('Erro', 'O preço não pode ser negativo.')
            return

        if self.edicao_id is None:
            self.db.inserir_dados(nome, preco)
        else:
            self.db.atualizar_dados(int(self.edicao_id), nome, preco)
            self.edicao_id = None

        self.carregarDadosIniciais()
        self.limpar_campos()

    def editar(self):
        # enable editing of selected
        selected = self.tree.focus()
        if not selected:
            messagebox.showinfo('Info', 'Selecione um registro para editar.')
            return
        values = self.tree.item(selected, 'values')
        self.edicao_id = values[0]
        self.txtnome.focus_set()

    def excluir(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showinfo('Info', 'Selecione um registro para excluir.')
            return
        values = self.tree.item(selected, 'values')
        rid = values[0]
        self.db.excluir_dados(int(rid))
        self.carregarDadosIniciais()
        self.limpar_campos()

    def cancelar(self):
        self.edicao_id = None
        self.limpar_campos()

    def limpar_campos(self):
        self.txtcodigo.config(state='normal')
        self.txtcodigo.delete(0, tk.END)
        self.txtcodigo.config(state='disabled')
        self.txtnome.delete(0, tk.END)
        self.txtpreco.delete(0, tk.END)


if __name__ == '__main__':
    root = tk.Tk()
    db = AppBD('produtos.db')
    app = PrincipalBD(root, db)
    root.mainloop()
