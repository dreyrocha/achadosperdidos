import json
from datetime import datetime, date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from achados.modelo import ErroValidacao, data_brasileira, horario_brasileiro
from achados.persistencia import ArquivoJSON, ErroPersistencia
from achados.servico import Sistema


DEMO = Path(__file__).resolve().parents[1] / 'dados' / 'demonstracao.json'


class TestSistema(unittest.TestCase):
    def setUp(self):
        self.temporario = TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.caminho = Path(self.temporario.name) / 'registros.json'
        self.arquivo = ArquivoJSON(self.caminho)
        self.sistema = Sistema(self.arquivo, lambda: datetime(2026,11,26,15,30))

    def cadastrar(self, **campos):
        return self.sistema.cadastrar(descricao='Garrafa térmica azul', categoria='Garrafa',
                                      armazenamento='A1', **campos)

    def demo(self):
        self.sistema.carregar_demonstracao(DEMO)

    def test_primeiro_uso_cadastro_e_reinicio(self):
        self.assertEqual(self.sistema.consultar(), [])
        self.assertFalse(self.caminho.exists())
        primeiro = self.cadastrar()
        self.assertEqual(primeiro.codigo, 1)
        self.assertEqual(primeiro.entrada, datetime(2026,11,26,15,30))
        self.assertEqual(primeiro.situacao, 'disponível')
        self.sistema = Sistema(self.arquivo)
        self.assertEqual(self.sistema.obter(1).descricao, primeiro.descricao)
        self.assertEqual(self.cadastrar().codigo, 2)

    def test_consulta_garrafa_azul_sem_data(self):
        self.demo()
        objetos = self.sistema.consultar(descricao='GARRAFA', cor='aZuL')
        self.assertEqual([o.codigo for o in objetos], [1,3])
        self.assertEqual([o.codigo for o in self.sistema.consultar(descricao='garrafa', cor='azul', situacao='todos')], [1,7,3])
        self.assertEqual([o.codigo for o in self.sistema.consultar(descricao='garrafa', local_encontrado='BIBLIO', categoria='garrafa')], [1])
        self.assertEqual(self.sistema.consultar(descricao='inexistente'), [])

    def test_consulta_periodo_e_situacao(self):
        self.demo()
        encontrados = self.sistema.consultar(inicio=date(2026,11,20), fim=date(2026,11,23))
        self.assertEqual([o.codigo for o in encontrados], [2,1,4])
        self.assertEqual([o.codigo for o in self.sistema.consultar(inicio=date(2026,11,25))], [3])
        self.assertEqual([o.codigo for o in self.sistema.consultar(fim=date(2026,11,20))], [2])
        self.assertEqual([o.codigo for o in self.sistema.consultar(situacao='devolvido')], [5,7])
        with self.assertRaises(ErroValidacao):
            self.sistema.consultar(inicio=date(2026,11,25), fim=date(2026,11,20))
        with self.assertRaises(ErroValidacao):
            self.sistema.consultar(situacao='outra')

    def test_edicao_preserva_codigo_entrada_e_no(self):
        objeto = self.cadastrar()
        no = self.sistema.arvore.raiz
        entrada = objeto.entrada
        self.sistema.editar(1, descricao='  Garrafa corrigida  ', cor='Azul', data_encontrado=date(2026,11,21))
        self.assertIs(no.objetos.localizar(1), objeto)
        self.assertEqual(objeto.entrada, entrada)
        self.assertEqual(Sistema(self.arquivo).obter(1).descricao, 'Garrafa corrigida')
        with self.assertRaises(ErroValidacao):
            self.sistema.editar(1, entrada=datetime.now())

    def test_devolucao_e_historico(self):
        self.cadastrar()
        self.sistema.devolver(1)
        self.assertEqual(self.sistema.consultar(), [])
        self.assertEqual(self.sistema.consultar(situacao='devolvido')[0].codigo, 1)
        recarregado = Sistema(self.arquivo).obter(1)
        self.assertEqual(recarregado.devolucao, datetime(2026,11,26,15,30))
        with self.assertRaisesRegex(ErroValidacao, 'já foi'):
            self.sistema.devolver(1)

    def test_codigo_inexistente(self):
        for operacao in (lambda: self.sistema.obter(99), lambda: self.sistema.editar(99, cor='Azul'),
                          lambda: self.sistema.devolver(99)):
            with self.assertRaisesRegex(ErroValidacao, 'não encontrado'):
                operacao()

    def test_obrigatorios_e_datas_invalidas(self):
        for campo in ('descricao', 'categoria', 'armazenamento'):
            campos = dict(descricao='Objeto', categoria='Teste', armazenamento='A')
            campos[campo] = '   '
            with self.assertRaises(ErroValidacao):
                self.sistema.cadastrar(**campos)
        with self.assertRaises(ErroValidacao):
            self.sistema.cadastrar()
        for texto in ('31/02/2026', '2026-11-23', '1/1/2026'):
            with self.assertRaises(ErroValidacao):
                data_brasileira(texto)
        self.assertEqual(data_brasileira('23/11/2026'), date(2026,11,23))
        self.assertIsNone(data_brasileira(' '))
        with self.assertRaises(ErroValidacao):
            horario_brasileiro('25:10')
        self.assertEqual(horario_brasileiro('09:30').hour, 9)
        self.assertIsNone(horario_brasileiro(''))
        with self.assertRaises(ErroValidacao):
            self.cadastrar(data_encontrado=date(2026,11,27))
        self.assertEqual(self.sistema.proximo_codigo, 1)

    def test_demo_explicita_sem_duplicacao(self):
        self.demo()
        self.assertEqual(len(self.sistema.consultar(situacao='todos')), 7)
        conteudo = self.caminho.read_bytes()
        self.assertEqual(self.sistema.carregar_demonstracao(DEMO), 0)
        self.assertEqual(self.caminho.read_bytes(), conteudo)
        self.sistema = Sistema(self.arquivo)
        self.assertEqual(self.sistema.carregar_demonstracao(DEMO), 0)
        self.assertEqual(len(self.sistema.consultar(situacao='todos')), 7)
        self.assertEqual(self.cadastrar().codigo, 8)

    def test_json_invalido_preservado(self):
        for conteudo in ('{ quebrado', '[]', '{"versao":2}', '{"versao":1,"objetos":null}'):
            self.caminho.write_text(conteudo, encoding='utf-8')
            with self.assertRaises(ErroPersistencia):
                Sistema(self.arquivo)
            self.assertEqual(self.caminho.read_text(encoding='utf-8'), conteudo)

    def test_codigo_duplicado_no_json(self):
        dados = json.loads(DEMO.read_text(encoding='utf-8'))
        dados['objetos'].append(dados['objetos'][0])
        conteudo = json.dumps(dados)
        self.caminho.write_text(conteudo, encoding='utf-8')
        with self.assertRaisesRegex(ErroPersistencia, 'duplicado'):
            Sistema(self.arquivo)
        self.assertEqual(self.caminho.read_text(encoding='utf-8'), conteudo)

    def test_codigo_recuperado_mesmo_com_contador_desatualizado(self):
        self.demo()
        dados = json.loads(self.caminho.read_text(encoding='utf-8'))
        dados['proximo_codigo'] = 1
        self.caminho.write_text(json.dumps(dados), encoding='utf-8')
        self.sistema = Sistema(self.arquivo)
        self.assertEqual(self.cadastrar().codigo, 8)

    def test_falha_de_leitura(self):
        with patch.object(Path, 'read_text', side_effect=PermissionError('Sem acesso')):
            with self.assertRaises(ErroPersistencia):
                Sistema(self.arquivo)

    def test_falha_gravacao_preserva_json_e_desfaz_cadastro(self):
        self.cadastrar()
        anterior = self.caminho.read_bytes()
        with patch.object(Path, 'replace', side_effect=PermissionError('Sem acesso')):
            with self.assertRaises(ErroPersistencia):
                self.cadastrar()
        self.assertEqual(self.caminho.read_bytes(), anterior)
        self.assertEqual(self.sistema.proximo_codigo, 2)
        self.assertEqual([o.codigo for o in self.sistema.arvore.objetos()], [1])
        self.assertIsNone(self.sistema.arvore.raiz.objetos.fim.proximo)

    def test_falha_primeiro_cadastro_ou_nova_data(self):
        with patch.object(self.arquivo, 'salvar', side_effect=ErroPersistencia('Disco cheio')):
            with self.assertRaises(ErroPersistencia):
                self.cadastrar()
        self.assertIsNone(self.sistema.arvore.raiz)
        self.demo()
        with patch.object(self.arquivo, 'salvar', side_effect=ErroPersistencia('Disco cheio')):
            with self.assertRaises(ErroPersistencia):
                self.cadastrar()
        self.assertIsNone(self.sistema.arvore.localizar_data(date(2026,11,26)))
        self.assertEqual(len(list(self.sistema.arvore.objetos())), 7)

    def test_falha_edicao_e_devolucao_desfaz_mutacao(self):
        objeto = self.cadastrar()
        with patch.object(self.arquivo, 'salvar', side_effect=ErroPersistencia('Disco cheio')):
            with self.assertRaises(ErroPersistencia):
                self.sistema.editar(1, descricao='Outra descrição')
            with self.assertRaises(ErroPersistencia):
                self.sistema.devolver(1)
        self.assertEqual(objeto.descricao, 'Garrafa térmica azul')
        self.assertEqual(objeto.situacao, 'disponível')
        self.assertIsNone(objeto.devolucao)

    def test_falha_demo_preserva_base_vazia(self):
        with patch.object(self.arquivo, 'salvar', side_effect=ErroPersistencia('Disco cheio')):
            with self.assertRaises(ErroPersistencia):
                self.demo()
        self.assertIsNone(self.sistema.arvore.raiz)
        self.assertEqual(self.sistema.proximo_codigo, 1)

    def test_demo_acrescenta_sem_alterar_cadastros_e_remapeia_codigos(self):
        anterior = self.cadastrar().para_dict()
        self.assertEqual(self.sistema.carregar_demonstracao(DEMO), 7)
        self.assertEqual(self.sistema.obter(1).para_dict(), anterior)
        self.assertEqual(len(self.sistema.consultar(situacao='todos')), 8)
        self.assertEqual(self.sistema.obter(2).descricao, 'Garrafa térmica azul com tampa preta')
        self.assertEqual(self.sistema.obter(6).situacao, 'devolvido')
        self.sistema = Sistema(self.arquivo)
        self.assertEqual(self.sistema.carregar_demonstracao(DEMO), 0)
        self.assertEqual(self.cadastrar().codigo, 9)
        self.sistema.editar(2, descricao='Exemplo corrigido')
        self.assertTrue(Sistema(self.arquivo).arquivo.demonstracao_importada)

    def test_falha_demo_em_base_existente_preserva_tudo(self):
        objeto = self.cadastrar()
        conteudo = self.caminho.read_bytes()
        anterior = self.sistema.arvore
        with patch.object(self.arquivo, 'salvar', side_effect=ErroPersistencia('Disco cheio')):
            with self.assertRaises(ErroPersistencia):
                self.demo()
        self.assertIs(self.sistema.arvore, anterior)
        self.assertIs(self.sistema.obter(1), objeto)
        self.assertEqual(self.sistema.proximo_codigo, 2)
        self.assertFalse(self.arquivo.demonstracao_importada)
        self.assertEqual(self.caminho.read_bytes(), conteudo)
        self.assertEqual(self.sistema.carregar_demonstracao(DEMO), 7)

    def test_marcador_de_importacao_invalido(self):
        dados = json.loads(DEMO.read_text(encoding='utf-8'))
        dados['demonstracao_importada'] = 'sim'
        self.caminho.write_text(json.dumps(dados), encoding='utf-8')
        with self.assertRaises(ErroPersistencia):
            Sistema(self.arquivo)


if __name__ == '__main__':
    unittest.main()
