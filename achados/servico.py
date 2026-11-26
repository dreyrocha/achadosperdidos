"""Regras de uso: a interface nunca consulta o arquivo JSON diretamente."""
from dataclasses import replace
from datetime import datetime
from .modelo import Objeto, ErroValidacao
from .persistencia import ArquivoJSON


class Sistema:
    CAMPOS_EDITAVEIS = ("descricao", "categoria", "armazenamento", "cor",
                        "local_encontrado", "data_encontrado", "hora_encontrado")

    def __init__(self, arquivo, relogio=datetime.now):
        self.arquivo = arquivo
        self.relogio = relogio
        self.arvore, self.proximo_codigo = arquivo.carregar()

    def obter(self, codigo):
        objeto = self.arvore.localizar_codigo(codigo)
        if objeto is None:
            raise ErroValidacao(f"Objeto de código {codigo} não encontrado.")
        return objeto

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
            # Desfaz apenas a inclusão que não foi salva. Não há exclusão pelo usuário.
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

    def _validar_campos(self, campos):
        if any(campo not in self.CAMPOS_EDITAVEIS for campo in campos):
            raise ErroValidacao("Código, entrada e situação não são campos editáveis.")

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

    def carregar_demonstracao(self, caminho):
        # Só em base vazia: evita duplicar exemplos e misturar códigos existentes.
        if self.arvore.raiz is not None:
            raise ErroValidacao("A demonstração só pode ser carregada em uma base vazia.")
        nova_arvore, novo_codigo = ArquivoJSON(caminho).carregar()
        if nova_arvore.raiz is None:
            raise ErroValidacao("Arquivo de demonstração ausente ou vazio.")
        anterior, codigo_anterior = self.arvore, self.proximo_codigo
        self.arvore, self.proximo_codigo = nova_arvore, novo_codigo
        try:
            self.arquivo.salvar(self.arvore, self.proximo_codigo)
        except Exception:
            self.arvore, self.proximo_codigo = anterior, codigo_anterior
            raise
