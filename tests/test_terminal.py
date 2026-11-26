"""Importação pelo terminal sem Tkinter, usando apenas arquivos temporários."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import main
from achados.servico import Sistema
from achados.persistencia import ArquivoJSON


class TestTerminal(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        (self.base / 'dados').mkdir()
        origem = Path(__file__).resolve().parents[1] / 'dados' / 'demonstracao.json'
        (self.base / 'dados' / 'demonstracao.json').write_bytes(origem.read_bytes())
        self.caminho = self.base / 'dados' / 'registros.json'

    def executar(self, argumentos=None, confirmacao="LIMPAR"):
        saida, erro = StringIO(), StringIO()
        with patch.object(main, 'BASE', self.base), redirect_stdout(saida), redirect_stderr(erro), \
             patch.dict('sys.modules', {'tkinter': None, 'achados.interface': None}), \
             patch('builtins.input', return_value=confirmacao):
            codigo = main.main(argumentos if argumentos is not None else ['demo'])
        return codigo, saida.getvalue(), erro.getvalue()

    def test_importacao_sem_display_ou_tkinter_e_repeticao(self):
        codigo, saida, erro = self.executar()
        self.assertEqual(codigo, 0)
        self.assertIn('7 exemplos importados', saida)
        self.assertEqual(erro, '')
        conteudo = self.caminho.read_bytes()
        codigo, saida, _ = self.executar()
        self.assertEqual(codigo, 0)
        self.assertIn('já foi importada', saida)
        self.assertEqual(self.caminho.read_bytes(), conteudo)

    def test_importacao_preserva_cadastro_existente(self):
        sistema = Sistema(ArquivoJSON(self.caminho))
        registro = sistema.cadastrar(descricao='Registro do funcionário', categoria='Teste', armazenamento='A1')
        codigo, _, _ = self.executar()
        self.assertEqual(codigo, 0)
        novo = Sistema(ArquivoJSON(self.caminho))
        self.assertEqual(novo.obter(registro.codigo).para_dict(), registro.para_dict())
        self.assertEqual(len(novo.consultar(situacao='todos')), 8)

    def test_arquivo_invalido_retorna_erro_e_nao_sobrescreve(self):
        self.caminho.write_text('{ inválido', encoding='utf-8')
        conteudo = self.caminho.read_bytes()
        codigo, _, erro = self.executar()
        self.assertEqual(codigo, 1)
        self.assertIn('Importação não concluída', erro)
        self.assertEqual(self.caminho.read_bytes(), conteudo)

    def test_falha_gravacao_retorna_erro(self):
        with patch.object(Path, 'replace', side_effect=PermissionError('Sem acesso')):
            codigo, _, erro = self.executar()
        self.assertEqual(codigo, 1)
        self.assertIn('Não foi possível salvar', erro)
        self.assertFalse(self.caminho.exists())

    def test_limpar_remove_demo_e_cadastro_manual_e_permite_reimportar(self):
        self.executar()
        sistema = Sistema(ArquivoJSON(self.caminho))
        sistema.cadastrar(descricao='Registro manual', categoria='Teste', armazenamento='A1')
        exemplos = (self.base / 'dados' / 'demonstracao.json').read_bytes()
        codigo, saida, erro = self.executar(['limpar'])
        self.assertEqual(codigo, 0)
        self.assertEqual(erro, '')
        self.assertIn('Todos os registros foram apagados', saida)
        vazio = Sistema(ArquivoJSON(self.caminho))
        self.assertEqual(vazio.consultar(situacao='todos'), [])
        self.assertEqual(vazio.proximo_codigo, 1)
        self.assertFalse(vazio.arquivo.demonstracao_importada)
        self.assertEqual((self.base / 'dados' / 'demonstracao.json').read_bytes(), exemplos)
        self.assertEqual(self.executar()[0], 0)
        self.assertEqual(len(Sistema(ArquivoJSON(self.caminho)).consultar(situacao='todos')), 7)

    def test_limpar_cancelado_preserva_base(self):
        self.executar()
        conteudo = self.caminho.read_bytes()
        codigo, saida, _ = self.executar(['limpar'], confirmacao='não')
        self.assertEqual(codigo, 0)
        self.assertIn('cancelada', saida)
        self.assertEqual(self.caminho.read_bytes(), conteudo)

    def test_limpar_falha_de_gravacao_preserva_base(self):
        self.executar()
        conteudo = self.caminho.read_bytes()
        with patch.object(Path, 'replace', side_effect=PermissionError('Sem acesso')):
            codigo, _, erro = self.executar(['limpar'])
        self.assertEqual(codigo, 1)
        self.assertIn('Limpeza não concluída', erro)
        self.assertEqual(self.caminho.read_bytes(), conteudo)

    def test_limpar_arquivo_invalido_e_base_inexistente(self):
        self.assertEqual(self.executar(['limpar'])[0], 0)
        self.caminho.write_text('inválido', encoding='utf-8')
        self.assertEqual(self.executar(['limpar'])[0], 0)
        self.assertEqual(Sistema(ArquivoJSON(self.caminho)).consultar(), [])

    def test_comando_antigo_de_importacao_continua_funcionando(self):
        codigo, saida, _ = self.executar(['--importar-demonstracao'])
        self.assertEqual(codigo, 0)
        self.assertIn('7 exemplos importados', saida)
