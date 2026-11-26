"""Fluxo gráfico integrado; ignorado quando não existe display acessível."""
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from achados.persistencia import ArquivoJSON
from achados.servico import Sistema


class TestInterface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import tkinter as tk
        except ImportError as erro:
            raise unittest.SkipTest(f'Tkinter indisponível: {erro}')
        try:
            cls.raiz = tk.Tk()
            cls.raiz.withdraw()
        except tk.TclError as erro:
            raise unittest.SkipTest(f'Interface gráfica indisponível: {erro}')

    @classmethod
    def tearDownClass(cls):
        cls.raiz.destroy()

    def test_fluxo_consulta_cadastro_correcao_devolucao(self):
        from achados.interface import Aplicacao
        with TemporaryDirectory() as pasta:
            arquivo = ArquivoJSON(Path(pasta) / 'registros.json')
            sistema = Sistema(arquivo, lambda: datetime(2026,11,26,16,30))
            demo = Path(__file__).resolve().parents[1] / 'dados' / 'demonstracao.json'
            app = Aplicacao(self.raiz, sistema, demo)
            self.raiz.update_idletasks()
            self.assertEqual(len(app.abas.tabs()), 3)
            self.assertIn('Nenhum objeto', app.resultado.get())
            with patch('achados.interface.messagebox.showinfo'), \
                 patch('achados.interface.messagebox.showerror') as erro, \
                 patch('achados.interface.messagebox.askyesno', return_value=True):
                app.carregar_demo()
                app.filtros['descricao'].set('GARRAFA')
                app.filtros['cor'].set('azul')
                app.pesquisar()
                self.assertEqual(app.tabela.get_children(), ('1', '3'))
                app.filtros['inicio'].set('31/02/2026')
                app.pesquisar()
                erro.assert_called_once()
                erro.reset_mock()
                app.limpar()
                app.tabela.selection_set('1')
                app.abrir_detalhes()
                self.assertEqual(app.codigo_selecionado, 1)
                app.campos_edicao['armazenamento'].set('Gaveta C2')
                app.editar()
                self.assertEqual(sistema.obter(1).armazenamento, 'Gaveta C2')
                app.devolver()
                self.assertEqual(sistema.obter(1).situacao, 'devolvido')
                self.assertEqual(str(app.botao_devolver['state']), 'disabled')
                app.campos_cadastro['descricao'].set('Estojo verde')
                app.campos_cadastro['categoria'].set('Material escolar')
                app.campos_cadastro['armazenamento'].set('B1')
                app.cadastrar()
                self.assertEqual(app.codigo_selecionado, 8)
                self.assertEqual(Sistema(arquivo).obter(8).descricao, 'Estojo verde')
                erro.assert_not_called()
            for widget in self.raiz.winfo_children():
                widget.destroy()
