"""Três áreas ttk. Treeview apresenta dados; a árvore de busca está em arvore.py."""
import tkinter as tk
from tkinter import ttk, messagebox
from .modelo import ErroValidacao, data_brasileira, horario_brasileiro
from .persistencia import ErroPersistencia


CAMPOS = (
    ("descricao", "Descrição"), ("categoria", "Categoria"),
    ("armazenamento", "Local de armazenamento no setor"),
    ("cor", "Cor (opcional)"), ("local_encontrado", "Local onde foi encontrado (opcional)"),
    ("data_encontrado", "Data do encontro (opcional · DD/MM/AAAA)"),
    ("hora_encontrado", "Horário do encontro (opcional · HH:MM)"),
)


def formatar(valor, formato):
    return valor.strftime(formato) if valor else "Não informado"


def configurar_estilo(raiz):
    """Preserva o tema nativo: somente espaçamento e hierarquia de texto."""
    estilo = ttk.Style(raiz)
    estilo.configure("Titulo.TLabel", font=("TkDefaultFont", 16, "bold"))
    estilo.configure("Secao.TLabel", font=("TkDefaultFont", 11, "bold"))
    estilo.configure("TButton", padding=(8, 4))
    estilo.configure("TNotebook.Tab", padding=(12, 6))
    estilo.configure("Treeview", rowheight=25)


class Aplicacao:
    def __init__(self, raiz, sistema, demonstracao):
        self.raiz, self.sistema, self.demonstracao = raiz, sistema, demonstracao
        self.codigo_selecionado = None
        raiz.title("Achados e perdidos • Faculdade")
        raiz.geometry("1100x780")
        raiz.minsize(920, 700)
        configurar_estilo(raiz)
        cabecalho = ttk.Frame(raiz, padding=(20, 14, 20, 8))
        cabecalho.pack(fill="x")
        ttk.Label(cabecalho, text="Achados e perdidos", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(cabecalho, text="Setor da faculdade · Cadastre, localize e registre devoluções.",
                  ).pack(anchor="w", pady=(3, 0))
        self.demo_quadro = ttk.Frame(raiz, padding=(8, 6))
        ttk.Label(self.demo_quadro, text="Base vazia. Cadastre um objeto ou explore 7 exemplos fictícios.",
                  ).pack(side="left", padx=(0, 12))
        ttk.Button(self.demo_quadro, text="Carregar dados de demonstração", command=self.carregar_demo).pack(side="right")
        # Feedback persistente evita interromper o trabalho com diálogos de sucesso.
        self.aviso = tk.StringVar(value="As alterações são salvas automaticamente.")
        ttk.Label(raiz, textvariable=self.aviso, wraplength=860,
                  padding=(20, 8)).pack(side="bottom", fill="x")
        self.abas = ttk.Notebook(raiz)
        self.abas.pack(fill="both", expand=True, padx=16, pady=(6, 0))
        self._atualizar_primeiro_uso()
        self.cadastro = ttk.Frame(self.abas, padding=16)
        self.consulta = ttk.Frame(self.abas, padding=16)
        self.detalhes = ttk.Frame(self.abas, padding=16)
        for quadro, titulo in ((self.cadastro, "Cadastro de objeto"),
                                (self.consulta, "Consulta e resultados"), (self.detalhes, "Detalhes e devolução")):
            self.abas.add(quadro, text=titulo)
        self._montar_cadastro()
        self._montar_consulta()
        self._montar_detalhes()
        self.abas.tab(self.detalhes, state="disabled")
        self.pesquisar()
        self.abas.select(self.cadastro)

    def _atualizar_primeiro_uso(self):
        if self.sistema.arvore.raiz is None:
            self.demo_quadro.pack(fill="x", padx=20, pady=(0, 6), before=self.abas)
        else:
            self.demo_quadro.pack_forget()

    @staticmethod
    def _titulo(pai, titulo, ajuda):
        ttk.Label(pai, text=titulo, style="Secao.TLabel").pack(anchor="w")
        ttk.Label(pai, text=ajuda, wraplength=840).pack(anchor="w", pady=(4, 12))

    @staticmethod
    def _campo(quadro, campos, nome, rotulo, linha, coluna=0, colunas=1):
        celula = ttk.Frame(quadro)
        celula.grid(row=linha, column=coluna, columnspan=colunas, sticky="ew", padx=6, pady=4)
        ttk.Label(celula, text=rotulo).pack(anchor="w", pady=(0, 3))
        entrada = ttk.Entry(celula, textvariable=campos[nome], width=12)
        entrada.pack(fill="x")
        return entrada

    @staticmethod
    def _alternar(quadro, variavel):
        if variavel.get():
            quadro.pack(fill="x", pady=(4, 0))
        else:
            quadro.pack_forget()

    def _formulario(self, pai, recolhivel=False):
        campos = {nome: tk.StringVar() for nome, _ in CAMPOS}
        essencial = ttk.LabelFrame(pai, text="Dados obrigatórios", padding=8)
        essencial.pack(fill="x")
        for coluna in range(2):
            essencial.columnconfigure(coluna, weight=1)
        self._campo(essencial, campos, "descricao", "Descrição", 0, colunas=2)
        self._campo(essencial, campos, "categoria", "Categoria", 1)
        self._campo(essencial, campos, "armazenamento", "Local de armazenamento no setor", 1, 1)
        area_opcional = ttk.Frame(pai)
        area_opcional.pack(fill="x", pady=(10, 0))
        opcionais = ttk.LabelFrame(area_opcional, text="Características e informações do encontro", padding=8)
        for coluna in range(2):
            opcionais.columnconfigure(coluna, weight=1)
        for indice, (nome, rotulo) in enumerate(CAMPOS[3:]):
            linha, coluna = divmod(indice, 2)
            self._campo(opcionais, campos, nome, rotulo, linha, coluna)
        if recolhivel:
            self.mostrar_opcionais = tk.BooleanVar(value=False)
            self.opcionais_cadastro = opcionais
            ttk.Checkbutton(area_opcional, text="Informações opcionais: cor, local, data e horário",
                            variable=self.mostrar_opcionais,
                            command=lambda: self._alternar(opcionais, self.mostrar_opcionais)).pack(anchor="w")
        else:
            opcionais.pack(fill="x")
        return campos

    def _montar_cadastro(self):
        self._titulo(self.cadastro, "Registrar objeto recebido",
                     "Preencha os 3 campos. Código e entrada são automáticos.")
        self.campos_cadastro = self._formulario(self.cadastro, recolhivel=True)
        ttk.Label(self.cadastro, text="A data de entrada no setor fica fixa. As informações do encontro são opcionais.",
                  ).pack(anchor="w", pady=10)
        acoes = ttk.Frame(self.cadastro)
        acoes.pack(fill="x", pady=4)
        ttk.Button(acoes, text="Cadastrar objeto", command=self.cadastrar).pack(side="left")
        ttk.Button(acoes, text="Ir para consulta", command=lambda: self.abas.select(self.consulta)).pack(side="left", padx=10)

    def _montar_consulta(self):
        self._titulo(self.consulta, "Localizar um objeto",
                     "Use apenas os filtros que souber. Sem período, todas as datas são consultadas.")
        self.filtros = {nome: tk.StringVar() for nome in ("descricao", "cor", "categoria", "local_encontrado", "inicio", "fim")}
        basicos = ttk.Frame(self.consulta)
        basicos.pack(fill="x")
        basicos.columnconfigure(0, weight=3)
        basicos.columnconfigure(1, weight=1)
        self._campo(basicos, self.filtros, "descricao", "Trecho da descrição", 0)
        self._campo(basicos, self.filtros, "cor", "Cor", 0, 1)
        situacao = ttk.Frame(basicos)
        situacao.grid(row=0, column=2, sticky="ew", padx=6, pady=4)
        ttk.Label(situacao, text="Situação").pack(anchor="w", pady=(0, 3))
        self.situacao = tk.StringVar(value="Disponíveis")
        ttk.Combobox(situacao, textvariable=self.situacao, state="readonly", width=15,
                     values=("Disponíveis", "Devolvidos", "Todos")).pack(fill="x")
        self.mostrar_filtros = tk.BooleanVar(value=False)
        acoes = ttk.Frame(self.consulta)
        acoes.pack(fill="x", pady=8)
        ttk.Button(acoes, text="Pesquisar", command=self.pesquisar).pack(side="left")
        ttk.Button(acoes, text="Limpar filtros", command=self.limpar).pack(side="left", padx=8)
        self.area_filtros = ttk.Frame(self.consulta)
        self.area_filtros.pack(fill="x")
        ttk.Checkbutton(acoes, text="Mais filtros: categoria, local e período",
                        variable=self.mostrar_filtros,
                        command=lambda: self._alternar(self.filtros_extras, self.mostrar_filtros)).pack(side="left", padx=12)
        self.filtros_extras = ttk.LabelFrame(self.area_filtros, text="Filtros adicionais (todos opcionais)", padding=6)
        for coluna in range(4):
            self.filtros_extras.columnconfigure(coluna, weight=1)
        for indice, (nome, titulo) in enumerate((("categoria", "Categoria"), ("local_encontrado", "Local encontrado"),
                    ("inicio", "Entrada no setor: de (DD/MM/AAAA)"), ("fim", "Entrada no setor: até (DD/MM/AAAA)"))):
            self._campo(self.filtros_extras, self.filtros, nome, titulo, 0, indice)
        ttk.Label(self.filtros_extras, text="A entrada no setor pode ser posterior à perda. Deixe as datas vazias ou amplie o período.",
                  ).grid(row=2, column=0, columnspan=4, sticky="w", padx=6, pady=4)
        self.resumo_filtros = tk.StringVar()
        ttk.Label(self.consulta, textvariable=self.resumo_filtros, wraplength=840).pack(anchor="w", pady=(0, 5))
        self.resultado = tk.StringVar()
        ttk.Label(self.consulta, textvariable=self.resultado).pack(anchor="w", pady=(0, 6))
        tabela = ttk.Frame(self.consulta)
        tabela.pack(fill="both", expand=True)
        colunas = ("codigo", "descricao", "categoria", "cor", "entrada", "situacao")
        self.tabela = ttk.Treeview(tabela, columns=colunas, show="headings", selectmode="browse", height=5)
        for nome, titulo, largura in zip(colunas, ("Código", "Descrição", "Categoria", "Cor", "Entrada no setor", "Situação"),
                                         (65, 270, 120, 80, 150, 95)):
            self.tabela.heading(nome, text=titulo)
            self.tabela.column(nome, width=largura, minwidth=55)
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
        self.tabela.bind("<<TreeviewSelect>>", self._selecionar_resultado)
        # Vincular aos campos permite pesquisar com Enter sem afetar os formulários.
        for quadro in (basicos, self.filtros_extras):
            self._vincular_enter(quadro)
        rodape = ttk.Frame(self.consulta)
        rodape.pack(fill="x", pady=(10, 0))
        self.botao_detalhes = ttk.Button(rodape, text="Abrir detalhes", command=self.abrir_detalhes, state="disabled")
        self.botao_detalhes.pack(side="left")
        ttk.Label(rodape, text="Selecione uma linha. Também pode usar duplo clique ou Enter.",
                  ).pack(side="left", padx=12)

    def _vincular_enter(self, quadro):
        for filho in quadro.winfo_children():
            if isinstance(filho, (ttk.Entry, ttk.Combobox)):
                filho.bind("<Return>", lambda evento: self.pesquisar())
            else:
                self._vincular_enter(filho)

    def _montar_detalhes(self):
        self.resumo = tk.StringVar()
        ttk.Label(self.detalhes, textvariable=self.resumo, style="Secao.TLabel", wraplength=840).pack(anchor="w", pady=(0, 10))
        self.campos_edicao = self._formulario(self.detalhes)
        acoes = ttk.Frame(self.detalhes)
        acoes.pack(fill="x", pady=(12, 8))
        self.botao_salvar = ttk.Button(acoes, text="Salvar correções", command=self.editar, state="disabled")
        self.botao_salvar.pack(side="left")
        ttk.Button(acoes, text="Voltar à consulta", command=lambda: self.abas.select(self.consulta)).pack(side="left", padx=10)
        self.botao_devolver = ttk.Button(acoes, text="Registrar devolução", command=self.devolver, state="disabled")
        self.botao_devolver.pack(side="right")
        ttk.Label(self.detalhes, text="Confira a propriedade presencialmente antes da devolução.",
                  ).pack(anchor="w")

    def _selecionar_resultado(self, evento=None):
        self.botao_detalhes.configure(state="normal" if self.tabela.selection() else "disabled")

    def _executar(self, acao):
        try:
            return acao()
        except (ErroValidacao, ErroPersistencia) as erro:
            self.aviso.set("Operação não concluída. Confira a mensagem e tente novamente.")
            messagebox.showerror("Não foi possível concluir", str(erro), parent=self.raiz)
            return None

    def pesquisar(self):
        def acao():
            textos = {nome: variavel.get().strip() for nome, variavel in self.filtros.items()}
            filtros = dict(textos)
            filtros["inicio"] = data_brasileira(textos["inicio"])
            filtros["fim"] = data_brasileira(textos["fim"])
            filtros["situacao"] = {"Disponíveis": "disponível", "Devolvidos": "devolvido", "Todos": "todos"}[self.situacao.get()]
            objetos = self.sistema.consultar(**filtros)
            for item in self.tabela.get_children():
                self.tabela.delete(item)
            for objeto in objetos:
                self.tabela.insert("", "end", iid=str(objeto.codigo), values=(
                    objeto.codigo, objeto.descricao, objeto.categoria, objeto.cor or "—",
                    formatar(objeto.entrada, "%d/%m/%Y %H:%M"), objeto.situacao))
            if self.sistema.arvore.raiz is None:
                self.resultado.set("Nenhum objeto cadastrado. Use Cadastro ou carregue os exemplos no aviso de primeiro uso.")
            else:
                self.resultado.set(f"{len(objetos)} objeto(s) encontrado(s)." if objetos else
                                   "Nenhum objeto encontrado. Tente menos características ou amplie o período de entrada.")
            resumo = [self.situacao.get()]
            for campo, rotulo in (("descricao", "Descrição"), ("cor", "Cor"), ("categoria", "Categoria"), ("local_encontrado", "Local")):
                if textos[campo]:
                    resumo.append(f"{rotulo}: {textos[campo]}")
            if textos["inicio"] or textos["fim"]:
                resumo.append(f"Entrada: {textos['inicio'] or 'sem início'} a {textos['fim'] or 'sem fim'}")
            else:
                resumo.append("Todas as datas de entrada")
            self.resumo_filtros.set(" · ".join(resumo))
            self._selecionar_resultado()
        self._executar(acao)

    def limpar(self):
        for variavel in self.filtros.values():
            variavel.set("")
        self.situacao.set("Disponíveis")
        self.mostrar_filtros.set(False)
        self._alternar(self.filtros_extras, self.mostrar_filtros)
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
            self.mostrar_opcionais.set(False)
            self._alternar(self.opcionais_cadastro, self.mostrar_opcionais)
            self._atualizar_primeiro_uso()
            self.limpar()
            self._mostrar_objeto(objeto)
            self.aviso.set(f"Objeto {objeto.codigo} cadastrado e salvo. Você pode conferir os detalhes ou cadastrar outro.")
        self._executar(acao)

    def abrir_detalhes(self, evento=None):
        selecao = self.tabela.selection()
        if not selecao:
            return
        self._executar(lambda: self._mostrar_objeto(self.sistema.obter(int(selecao[0]))))

    def _mostrar_objeto(self, objeto):
        self.codigo_selecionado = objeto.codigo
        self.resumo.set(f"Objeto {objeto.codigo} · {objeto.situacao.capitalize()}\n"
                        f"Entrada fixa: {formatar(objeto.entrada, '%d/%m/%Y %H:%M:%S')} · "
                        f"Devolução: {formatar(objeto.devolucao, '%d/%m/%Y %H:%M:%S')}")
        for nome, variavel in self.campos_edicao.items():
            valor = getattr(objeto, nome)
            if nome == "data_encontrado":
                valor = valor.strftime("%d/%m/%Y") if valor else ""
            elif nome == "hora_encontrado":
                valor = valor.strftime("%H:%M") if valor else ""
            variavel.set(valor)
        self.botao_salvar.configure(state="normal")
        self.botao_devolver.configure(state="normal" if objeto.situacao == "disponível" else "disabled")
        self.abas.tab(self.detalhes, state="normal")
        self.abas.select(self.detalhes)

    def editar(self):
        def acao():
            objeto = self.sistema.editar(self.codigo_selecionado, **self._ler_formulario(self.campos_edicao))
            self._mostrar_objeto(objeto)
            self.pesquisar()
            self.aviso.set(f"Correções do objeto {objeto.codigo} salvas. A entrada no setor foi preservada.")
        self._executar(acao)

    def devolver(self):
        def acao():
            if not messagebox.askyesno("Registrar devolução", f"Objeto {self.codigo_selecionado}\n"
                                      "A propriedade foi conferida presencialmente?\nConfirma a devolução?", parent=self.raiz):
                return
            objeto = self.sistema.devolver(self.codigo_selecionado)
            self._mostrar_objeto(objeto)
            self.pesquisar()
            self.aviso.set(f"Devolução do objeto {objeto.codigo} salva. Para consultar o histórico, escolha Devolvidos ou Todos.")
        self._executar(acao)

    def carregar_demo(self):
        def acao():
            self.sistema.carregar_demonstracao(self.demonstracao)
            self._atualizar_primeiro_uso()
            self.limpar()
            self.situacao.set("Todos")
            self.pesquisar()
            self.abas.select(self.consulta)
            self.aviso.set("Exemplos carregados e salvos: 7 objetos, incluindo 2 devolvidos. Experimente buscar garrafa e cor azul.")
        self._executar(acao)
