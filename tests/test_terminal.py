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

    def executar(self):
        saida, erro = StringIO(), StringIO()
        with patch.object(main, 'BASE', self.base), redirect_stdout(saida), redirect_stderr(erro), \
             patch.dict('sys.modules', {'tkinter': None, 'achados.interface': None}):
            codigo = main.main(['--importar-demonstracao'])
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
