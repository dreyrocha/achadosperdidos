"""Regras de uso: a interface nunca consulta o arquivo JSON diretamente."""
from dataclasses import replace
from datetime import datetime
from .arvore import ArvoreDatas
from .modelo import Objeto, ErroValidacao
from .persistencia import ArquivoJSON


class Sistema:
    CAMPOS_EDITAVEIS = ("descricao", "categoria", "armazenamento", "cor",
                        "local_encontrado", "data_encontrado", "hora_encontrado")

    # --- PRINCIPAL CARREGAMENTO E LOCALIZAÇÃO DOS OBJETOS ---
    def __init__(self, arquivo, relogio=datetime.now):
        self.arquivo = arquivo
        self.relogio = relogio
        self.arvore, self.proximo_codigo = arquivo.carregar()

    def obter(self, codigo):
        objeto = self.arvore.localizar_codigo(codigo)
        if objeto is None:
            raise ErroValidacao(f"Objeto de código {codigo} não encontrado.")
        return objeto

    # --- PRINCIPAL CADASTRO NA ÁRVORE E NA LISTA ---
    def cadastrar(self, **campos):
        self._validar_campos(campos)
        if any(campo not in campos for campo in ("descricao", "categoria", "armazenamento")):
            raise ErroValidacao("Preencha descrição, categoria e local de armazenamento.")
        objeto = Objeto(codigo=self.proximo_codigo, entrada=self.relogio(), **campos)
        no_anterior = self.arvore.localizar_data(objeto.entrada.date())
        fim_anterior = no_anterior.objetos.fim if no_anterior else None
        no = self.arvore.inserir(objeto)
        self.proximo_codigo += 1
        try:
            self.arquivo.salvar(self.arvore, self.proximo_codigo)
        except Exception:
            # --- PROTEÇÃO CONTRA FALHA NA GRAVAÇÃO DO CADASTRO ---
            self.proximo_codigo -= 1
            if fim_anterior is not None:
                fim_anterior.proximo = None
                no.objetos.fim = fim_anterior
            elif no_anterior is not None:
                no.objetos.inicio = no.objetos.fim = None
            elif no.pai is None:
                self.arvore.raiz = None
            elif no.pai.esquerdo is no:
                no.pai.esquerdo = None
            else:
                no.pai.direito = None
            raise
        return objeto

    # --- VALIDAÇÃO DOS CAMPOS EDITÁVEIS ---
    def _validar_campos(self, campos):
        if any(campo not in self.CAMPOS_EDITAVEIS for campo in campos):
            raise ErroValidacao("Código, entrada e situação não são campos editáveis.")

    # --- ATUALIZAÇÃO COM PROTEÇÃO CONTRA FALHA DE GRAVAÇÃO ---
    def _atualizar(self, atual, novo):
        # A validação ocorre na cópia antes de modificar o objeto ligado à lista.
        anteriores = vars(atual).copy()
        vars(atual).update(vars(novo))
        try:
            self.arquivo.salvar(self.arvore, self.proximo_codigo)
        except Exception:
            vars(atual).update(anteriores)
            raise
        return atual

    # --- PRINCIPAL CORREÇÃO E DEVOLUÇÃO ---
    def editar(self, codigo, **campos):
        self._validar_campos(campos)
        atual = self.obter(codigo)
        return self._atualizar(atual, replace(atual, **campos))

    def devolver(self, codigo):
        atual = self.obter(codigo)
        if atual.situacao == "devolvido":
            raise ErroValidacao("Este objeto já foi devolvido.")
        novo = replace(atual, situacao="devolvido", devolucao=self.relogio())
        return self._atualizar(atual, novo)

    # --- PRINCIPAL CONSULTA NA ÁRVORE E NAS LISTAS ---
    def consultar(self, descricao="", categoria="", cor="", local_encontrado="",
                  inicio=None, fim=None, situacao="disponível"):
        if situacao not in ("disponível", "devolvido", "todos"):
            raise ErroValidacao("Situação de consulta inválida.")
        filtros = (("descricao", descricao), ("categoria", categoria),
                   ("cor", cor), ("local_encontrado", local_encontrado))
        resultados = []  # Resultado temporário para a tabela, não é o armazenamento.
        for no in self.arvore.intervalo(inicio, fim):
            for objeto in no.objetos:
                if situacao != "todos" and objeto.situacao != situacao:
                    continue
                if all(texto.strip().casefold() in getattr(objeto, campo).casefold()
                       for campo, texto in filtros):
                    resultados.append(objeto)
        return resultados

    # --- IMPORTAÇÃO DOS DADOS DE DEMONSTRAÇÃO ---
    def carregar_demonstracao(self, caminho):
        """Acrescenta os exemplos uma única vez, preservando a base existente."""
        if self.arquivo.demonstracao_importada:
            return 0
        exemplos, _ = ArquivoJSON(caminho).carregar()
        if exemplos.raiz is None:
            raise ErroValidacao("Arquivo de demonstração ausente ou vazio.")

        # Monta outra árvore para conseguir desfazer o lote inteiro se o disco falhar.
        # Os registros existentes são preservados, sem mudar seus códigos ou dados.
        nova_arvore = ArvoreDatas()
        for objeto in self.arvore.objetos():
            nova_arvore.inserir(objeto)
        deslocamento = self.proximo_codigo - 1
        proximo, quantidade = self.proximo_codigo, 0
        for exemplo in exemplos.objetos():
            novo = replace(exemplo, codigo=exemplo.codigo + deslocamento)
            nova_arvore.inserir(novo)
            proximo = max(proximo, novo.codigo + 1)
            quantidade += 1

        anterior, codigo_anterior = self.arvore, self.proximo_codigo
        self.arvore, self.proximo_codigo = nova_arvore, proximo
        self.arquivo.demonstracao_importada = True
        try:
            self.arquivo.salvar(self.arvore, self.proximo_codigo)
        except Exception:
            self.arvore, self.proximo_codigo = anterior, codigo_anterior
            self.arquivo.demonstracao_importada = False
            raise
        return quantidade
