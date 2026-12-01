"""Lista simplesmente encadeada: cada nó conhece apenas seu sucessor."""
from dataclasses import dataclass
from .modelo import Objeto


# --- PRINCIPAL NÓ DA LISTA ---
@dataclass
class NoObjeto:
    objeto: Objeto
    proximo: 'NoObjeto | None' = None


# --- PRINCIPAL INSERÇÃO E PERCURSO DA LISTA ENCADEADA ---
class ListaEncadeada:
    def __init__(self):
        self.inicio = None
        self.fim = None

    def inserir(self, objeto):
        novo = NoObjeto(objeto)
        if self.fim is None:
            self.inicio = novo
        else:
            self.fim.proximo = novo
        self.fim = novo  # Referência ao fim torna o acréscimo O(1).

    def __iter__(self):
        atual = self.inicio
        while atual is not None:
            yield atual.objeto
            atual = atual.proximo

    def localizar(self, codigo):
        atual = self.inicio
        while atual is not None:
            if atual.objeto.codigo == codigo:
                return atual.objeto
            atual = atual.proximo
        return None
