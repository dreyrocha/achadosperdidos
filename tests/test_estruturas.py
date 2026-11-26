import unittest
from datetime import datetime, date, timedelta
from achados.arvore import ArvoreDatas
from achados.lista import ListaEncadeada
from achados.modelo import Objeto, ErroValidacao


def objeto(codigo, dia=23, **campos):
    return Objeto(codigo, datetime(2026, 11, dia, 16),
                  campos.pop('descricao', 'Garrafa azul'),
                  campos.pop('categoria', 'Garrafa'), 'Prateleira A', **campos)


class TestLista(unittest.TestCase):
    def test_inicio_fim_proximo_e_localizacao(self):
        lista = ListaEncadeada()
        self.assertIsNone(lista.localizar(1))
        self.assertEqual(list(lista), [])
        primeiro, segundo = objeto(1), objeto(2)
        lista.inserir(primeiro)
        self.assertIs(lista.inicio, lista.fim)
        lista.inserir(segundo)
        self.assertIs(lista.inicio.proximo, lista.fim)
        self.assertIsNone(lista.fim.proximo)
        self.assertEqual(list(lista), [primeiro, segundo])
        self.assertIs(lista.localizar(2), segundo)
        lista.localizar(2).descricao = 'Descrição corrigida'
        self.assertEqual(lista.fim.objeto.descricao, 'Descrição corrigida')


class TestArvore(unittest.TestCase):
    def setUp(self):
        self.arvore = ArvoreDatas()
        for codigo, dia in enumerate((23, 20, 25, 23, 24), 1):
            self.arvore.inserir(objeto(codigo, dia))

    def test_filhos_e_datas_repetidas(self):
        raiz = self.arvore.raiz
        self.assertEqual(raiz.data, date(2026, 11, 23))
        self.assertEqual(raiz.esquerdo.data.day, 20)
        self.assertEqual(raiz.direito.data.day, 25)
        self.assertIs(raiz.esquerdo.pai, raiz)
        self.assertEqual([o.codigo for o in raiz.objetos], [1, 4])
        self.assertEqual(len(list(self.arvore.intervalo())), 4)

    def test_intervalo_inclusivo_e_data_especifica(self):
        self.assertEqual([n.data.day for n in self.arvore.intervalo(date(2026,11,23), date(2026,11,25))], [23,24,25])
        self.assertEqual([n.data.day for n in self.arvore.intervalo(date(2026,11,23), date(2026,11,23))], [23])
        self.assertIsNone(self.arvore.localizar_data(date(2026,11,22)))
        self.assertIs(self.arvore.localizar_data(date(2026,11,23)), self.arvore.raiz)

    def test_limites_abertos_e_fora_da_arvore(self):
        self.assertEqual([n.data.day for n in self.arvore.intervalo(fim=date(2026,11,23))], [20,23])
        self.assertEqual([n.data.day for n in self.arvore.intervalo(inicio=date(2026,11,24))], [24,25])
        self.assertEqual(list(self.arvore.intervalo(inicio=date(2026,11,26))), [])
        self.assertEqual(list(self.arvore.intervalo(fim=date(2026,11,19))), [])

    def test_codigo_duplicado_inclusive_em_outra_data(self):
        with self.assertRaisesRegex(ErroValidacao, 'duplicado'):
            self.arvore.inserir(objeto(1, 26))
        self.assertEqual(len(list(self.arvore.objetos())), 5)

    def test_vazia_e_codigo_inexistente(self):
        vazia = ArvoreDatas()
        self.assertEqual(list(vazia.intervalo()), [])
        self.assertIsNone(vazia.localizar_data(date.today()))
        self.assertIsNone(vazia.localizar_codigo(99))
        self.assertIsNone(self.arvore.localizar_codigo(99))

    def test_periodo_invertido_e_tipo_invalido(self):
        with self.assertRaises(ErroValidacao):
            list(self.arvore.intervalo(date(2026,11,25), date(2026,11,20)))
        with self.assertRaises(ErroValidacao):
            list(self.arvore.intervalo('23/11/2026'))

    def test_arvore_degenerada_sem_limite_de_recursao(self):
        arvore = ArvoreDatas()
        inicio = date(2020, 1, 1)
        for i in range(1100):
            entrada = datetime.combine(inicio + timedelta(days=i), datetime.min.time())
            arvore.inserir(Objeto(i+1, entrada, 'Objeto', 'Teste', 'A'))
        self.assertEqual(len(list(arvore.objetos())), 1100)
        self.assertIsNotNone(arvore.localizar_data(inicio + timedelta(days=1099)))
        self.assertIsNone(arvore.raiz.esquerdo)


if __name__ == '__main__':
    unittest.main()
