"""Três áreas ttk. Treeview é apenas a tabela visual, não a estrutura central."""
import tkinter as tk
from tkinter import ttk, messagebox
from .modelo import ErroValidacao, data_brasileira, horario_brasileiro
from .persistencia import ErroPersistencia


CAMPOS = (
    ("descricao", "Descrição *"), ("categoria", "Categoria *"),
    ("armazenamento", "Local de armazenamento no setor *"),
    ("cor", "Cor (opcional)"), ("local_encontrado", "Local encontrado (opcional)"),
    ("data_encontrado", "Data encontrado — DD/MM/AAAA (opcional)"),
    ("hora_encontrado", "Horário encontrado — HH:MM (opcional)"),
)


def formatar(valor, formato):
    return valor.strftime(formato) if valor else "Não informado"


class Aplicacao:
    def __init__(self, raiz, sistema, demonstracao):
        self.raiz, self.sistema, self.demonstracao = raiz, sistema, demonstracao
        self.codigo_selecionado = None
        raiz.title("Achados e perdidos • Faculdade")
        raiz.geometry("1100x760")
        raiz.minsize(920, 680)
        ttk.Label(raiz, text="Achados e perdidos", font=("TkDefaultFont", 18, "bold")).pack(
            anchor="w", padx=20, pady=(16, 4))
        ttk.Label(raiz, text="Uso interno do setor • Registro, consulta e devolução").pack(
            anchor="w", padx=20, pady=(0, 12))
        self.abas = ttk.Notebook(raiz)
        self.abas.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.consulta = ttk.Frame(self.abas, padding=12)
        self.cadastro = ttk.Frame(self.abas, padding=12)
        self.detalhes = ttk.Frame(self.abas, padding=12)
        for quadro, titulo in ((self.consulta, "Consulta e resultados"),
                                (self.cadastro, "Cadastro"), (self.detalhes, "Detalhes e devolução")):
            self.abas.add(quadro, text=titulo)
        self._montar_consulta()
        self.campos_cadastro = self._formulario(self.cadastro)
        ttk.Button(self.cadastro, text="Cadastrar objeto", command=self.cadastrar).pack(anchor="w", pady=12)
        self.resumo = tk.StringVar(value="Selecione um objeto na consulta para abrir os detalhes.")
        ttk.Label(self.detalhes, textvariable=self.resumo, wraplength=850).pack(anchor="w", pady=(0, 12))
        self.campos_edicao = self._formulario(self.detalhes)
        acoes = ttk.Frame(self.detalhes)
        acoes.pack(anchor="w", pady=12)
        self.botao_salvar = ttk.Button(acoes, text="Salvar correções", command=self.editar, state="disabled")
        self.botao_salvar.pack(side="left")
        self.botao_devolver = ttk.Button(acoes, text="Registrar devolução", command=self.devolver, state="disabled")
        self.botao_devolver.pack(side="left", padx=8)
        ttk.Label(self.detalhes, text="A propriedade deve ser conferida presencialmente pelo funcionário.").pack(anchor="w")
        self.pesquisar()

    def _formulario(self, pai):
        quadro = ttk.Frame(pai)
        quadro.pack(fill="x")
        quadro.columnconfigure(1, weight=1)
        campos = {}
        for linha, (nome, rotulo) in enumerate(CAMPOS):
            ttk.Label(quadro, text=rotulo).grid(row=linha, column=0, sticky="w", pady=7, padx=(0, 16))
            campos[nome] = tk.StringVar()
            ttk.Entry(quadro, textvariable=campos[nome]).grid(row=linha, column=1, sticky="ew", pady=7)
        ttk.Label(pai, text="* Obrigatório. Entrada no setor e código são gerados automaticamente.").pack(anchor="w", pady=8)
        return campos

    def _montar_consulta(self):
        filtros = ttk.LabelFrame(self.consulta, text="Filtros opcionais", padding=10)
        filtros.pack(fill="x")
        self.filtros = {}
        rotulos = (("descricao", "Trecho da descrição"), ("categoria", "Categoria"),
                   ("cor", "Cor"), ("local_encontrado", "Local encontrado"),
                   ("inicio", "Entrada no setor: de (DD/MM/AAAA)"),
                   ("fim", "Entrada no setor: até (DD/MM/AAAA)"))
        for indice, (nome, titulo) in enumerate(rotulos):
            linha, coluna = divmod(indice, 2)
            self.filtros[nome] = tk.StringVar()
            ttk.Label(filtros, text=titulo).grid(row=linha * 2, column=coluna, sticky="w", padx=5)
            ttk.Entry(filtros, textvariable=self.filtros[nome]).grid(
                row=linha * 2 + 1, column=coluna, sticky="ew", padx=5, pady=(2, 8))
            filtros.columnconfigure(coluna, weight=1)
        self.situacao = tk.StringVar(value="Disponíveis")
        ttk.Label(filtros, text="Situação").grid(row=6, column=0, sticky="w", padx=5)
        ttk.Combobox(filtros, textvariable=self.situacao, state="readonly",
                     values=("Disponíveis", "Devolvidos", "Todos")).grid(row=7, column=0, sticky="w", padx=5)
        ttk.Label(self.consulta, text=("O período se refere à ENTRADA NO SETOR, não à perda. "
                  "Se não souber a data, deixe em branco ou amplie o período."),
                  wraplength=960).pack(anchor="w", pady=10)
        acoes = ttk.Frame(self.consulta)
        acoes.pack(fill="x", pady=(0, 10))
        for titulo, comando in (("Pesquisar", self.pesquisar), ("Limpar filtros", self.limpar),
                                ("Novo cadastro", lambda: self.abas.select(self.cadastro)),
                                ("Carregar demonstração", self.carregar_demo)):
            ttk.Button(acoes, text=titulo, command=comando).pack(side="left", padx=(0, 8))
        tabela = ttk.Frame(self.consulta)
        tabela.pack(fill="both", expand=True)
        colunas = ("codigo", "descricao", "categoria", "cor", "entrada", "situacao")
        self.tabela = ttk.Treeview(tabela, columns=colunas, show="headings", selectmode="browse", height=8)
        for nome, titulo, largura in zip(colunas, ("Código", "Descrição", "Categoria", "Cor", "Entrada no setor", "Situação"),
                                         (70, 250, 130, 90, 155, 100)):
            self.tabela.heading(nome, text=titulo)
            self.tabela.column(nome, width=largura, minwidth=60)
        vertical = ttk.Scrollbar(tabela, orient="vertical", command=self.tabela.yview)
        horizontal = ttk.Scrollbar(tabela, orient="horizontal", command=self.tabela.xview)
        self.tabela.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tabela.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        tabela.rowconfigure(0, weight=1)
        tabela.columnconfigure(0, weight=1)
        self.tabela.bind("<Double-1>", self.abrir_detalhes)
        self.tabela.bind("<Return>", self.abrir_detalhes)
        rodape = ttk.Frame(self.consulta)
        rodape.pack(fill="x", pady=(10, 0))
        ttk.Button(rodape, text="Abrir detalhes do selecionado", command=self.abrir_detalhes).pack(side="left")
        self.resultado = tk.StringVar()
        ttk.Label(rodape, textvariable=self.resultado).pack(side="left", padx=12)

    def _executar(self, acao):
        try:
            return acao()
        except (ErroValidacao, ErroPersistencia) as erro:
            messagebox.showerror("Não foi possível concluir", str(erro), parent=self.raiz)
            return None

    def pesquisar(self):
        def acao():
            filtros = {nome: variavel.get() for nome, variavel in self.filtros.items()}
            filtros["inicio"] = data_brasileira(filtros["inicio"])
            filtros["fim"] = data_brasileira(filtros["fim"])
            filtros["situacao"] = {"Disponíveis": "disponível", "Devolvidos": "devolvido", "Todos": "todos"}[self.situacao.get()]
            objetos = self.sistema.consultar(**filtros)
            for item in self.tabela.get_children():
                self.tabela.delete(item)
            for objeto in objetos:
                self.tabela.insert("", "end", iid=str(objeto.codigo), values=(
                    objeto.codigo, objeto.descricao, objeto.categoria, objeto.cor or "—",
                    formatar(objeto.entrada, "%d/%m/%Y %H:%M"), objeto.situacao))
            self.resultado.set(f"{len(objetos)} objeto(s) encontrado(s)." if objetos else
                               "Nenhum objeto encontrado com os filtros informados.")
        self._executar(acao)

    def limpar(self):
        for variavel in self.filtros.values():
            variavel.set("")
        self.situacao.set("Disponíveis")
        self.pesquisar()

    @staticmethod
    def _ler_formulario(campos):
        valores = {nome: variavel.get() for nome, variavel in campos.items()}
        valores["data_encontrado"] = data_brasileira(valores["data_encontrado"])
        valores["hora_encontrado"] = horario_brasileiro(valores["hora_encontrado"])
        return valores

    def cadastrar(self):
        def acao():
            objeto = self.sistema.cadastrar(**self._ler_formulario(self.campos_cadastro))
            for variavel in self.campos_cadastro.values():
                variavel.set("")
            self.limpar()
            self._mostrar_objeto(objeto)
            messagebox.showinfo("Cadastro concluído", f"Objeto cadastrado com código {objeto.codigo}.", parent=self.raiz)
        self._executar(acao)

    def abrir_detalhes(self, evento=None):
        selecao = self.tabela.selection()
        if not selecao:
            messagebox.showinfo("Selecione um objeto", "Selecione uma linha nos resultados.", parent=self.raiz)
            return
        self._executar(lambda: self._mostrar_objeto(self.sistema.obter(int(selecao[0]))))

    def _mostrar_objeto(self, objeto):
        self.codigo_selecionado = objeto.codigo
        self.resumo.set(f"Código: {objeto.codigo} | Entrada fixa: {formatar(objeto.entrada, '%d/%m/%Y %H:%M:%S')}\n"
                        f"Situação: {objeto.situacao} | Devolução: {formatar(objeto.devolucao, '%d/%m/%Y %H:%M:%S')}")
        for nome, variavel in self.campos_edicao.items():
            valor = getattr(objeto, nome)
            if nome == "data_encontrado":
                valor = valor.strftime("%d/%m/%Y") if valor else ""
            elif nome == "hora_encontrado":
                valor = valor.strftime("%H:%M") if valor else ""
            variavel.set(valor)
        self.botao_salvar.configure(state="normal")
        self.botao_devolver.configure(state="normal" if objeto.situacao == "disponível" else "disabled")
        self.abas.select(self.detalhes)

    def editar(self):
        def acao():
            objeto = self.sistema.editar(self.codigo_selecionado, **self._ler_formulario(self.campos_edicao))
            self._mostrar_objeto(objeto)
            self.pesquisar()
            messagebox.showinfo("Correção salva", "Dados do objeto atualizados.", parent=self.raiz)
        self._executar(acao)

    def devolver(self):
        def acao():
            if not messagebox.askyesno("Registrar devolução", "A propriedade foi conferida presencialmente?\n"
                                      "Confirma a devolução do objeto selecionado?", parent=self.raiz):
                return
            objeto = self.sistema.devolver(self.codigo_selecionado)
            self._mostrar_objeto(objeto)
            self.pesquisar()
            messagebox.showinfo("Devolução registrada", "Registro preservado no histórico.", parent=self.raiz)
        self._executar(acao)

    def carregar_demo(self):
        def acao():
            self.sistema.carregar_demonstracao(self.demonstracao)
            self.limpar()
            self.abas.select(self.consulta)
            messagebox.showinfo("Demonstração carregada", "Dados fictícios carregados. Pesquise por garrafa azul.", parent=self.raiz)
        self._executar(acao)
