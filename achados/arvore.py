"""Árvore binária de busca sem balanceamento, indexada por date."""
from datetime import date
from typing import Optional

from .lista import ListaEncadeada
from .modelo import ErroValidacao


# --- PRINCIPAL NÓ DE DATA E SUA LISTA DE OBJETOS ---
class NoData:
    def __init__(self, data, pai=None):
        self.data = data
        self.objetos = ListaEncadeada()
        self.esquerdo: Optional["NoData"] = None
        self.direito: Optional["NoData"] = None
        # O pai permite percurso iterativo sem pilha auxiliar nem recursão.
        self.pai = pai


# --- PRINCIPAL BUSCA E INSERÇÃO NA ÁRVORE ---
class ArvoreDatas:
    def __init__(self):
        self.raiz = None

    def localizar_data(self, data):
        atual = self.raiz
        while atual is not None:
            if data == atual.data:
                return atual
            atual = atual.esquerdo if data < atual.data else atual.direito
        return None

    def localizar_codigo(self, codigo):
        # Sem índice extra: percorre a árvore e busca nas listas encadeadas.
        for no in self.intervalo():
            objeto = no.objetos.localizar(codigo)
            if objeto is not None:
                return objeto
        return None

    def inserir(self, objeto):
        if self.localizar_codigo(objeto.codigo) is not None:
            raise ErroValidacao(f"Código duplicado: {objeto.codigo}.")
        data = objeto.entrada.date()
        if self.raiz is None:
            self.raiz = NoData(data)
        atual = self.raiz
        assert atual is not None
        while data != atual.data:
            if data < atual.data:
                assert atual is not None
                if atual.esquerdo is None:
                    atual.esquerdo = NoData(data, atual)
                atual = atual.esquerdo
            else:
                assert atual is not None
                if atual.direito is None:
                    atual.direito = NoData(data, atual)
                atual = atual.direito
        atual.objetos.inserir(objeto)
        return atual

    # --- PRINCIPAL PERCURSO DA ÁRVORE POR DATA ---
    @staticmethod
    def _sucessor(no):
        if no.direito is not None:
            no = no.direito
            while no.esquerdo is not None:
                no = no.esquerdo
            return no
        while no.pai is not None and no is no.pai.direito:
            no = no.pai
        return no.pai

    def intervalo(self, inicio=None, fim=None):
        """Produz nós em ordem; limites opcionais e inclusivos."""
        for limite in (inicio, fim):
            if limite is not None and type(limite) is not date:
                raise ErroValidacao("Os limites do período devem ser datas.")
        if inicio and fim and inicio > fim:
            raise ErroValidacao("A data inicial não pode ser posterior à final.")
        atual, primeiro = self.raiz, None
        # Procura a menor data >= início, podando ramos anteriores ao período.
        while atual is not None:
            if inicio is None or atual.data >= inicio:
                primeiro = atual
                atual = atual.esquerdo
            else:
                atual = atual.direito
        atual = primeiro
        while atual is not None and (fim is None or atual.data <= fim):
            yield atual
            atual = self._sucessor(atual)

    def objetos(self):
        for no in self.intervalo():
            yield from no.objetos
