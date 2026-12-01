"""Terminal: python3 main.py [abrir | demo | limpar]. Sem comando, abre a interface."""
import argparse
from pathlib import Path
import sys
from achados.arvore import ArvoreDatas
from achados.modelo import ErroValidacao
from achados.persistencia import ArquivoJSON, ErroPersistencia
from achados.servico import Sistema


BASE = Path(__file__).resolve().parent


def main(argumentos=None):
    # --- PRINCIPAL COMANDOS DO TERMINAL ---
    parser = argparse.ArgumentParser(description="Sistema interno de achados e perdidos.")
    parser.add_argument("comando", nargs="?", default="abrir", choices=("abrir", "demo", "limpar"),
                        help="abrir: inicia o sistema; demo: importa exemplos; limpar: apaga todos os registros")
    # Compatibilidade com o comando de importação documentado nas versões anteriores.
    parser.add_argument("--importar-demonstracao", action="store_true", help=argparse.SUPPRESS)
    opcoes = parser.parse_args(argumentos)
    if opcoes.importar_demonstracao and opcoes.comando != "abrir":
        parser.error("Use apenas um comando por vez.")
    caminho = BASE / "dados" / "registros.json"
    # --- LIMPEZA DA BASE COM CONFIRMAÇÃO ---
    if opcoes.comando == "limpar":
        print("Feche o aplicativo antes de continuar.")
        print(f"Arquivo: {caminho}")
        print("Esta ação apaga TODOS os registros: exemplos, cadastros manuais e histórico de devoluções.")
        try:
            confirmacao = input("Digite LIMPAR para confirmar: ")
        except (EOFError, KeyboardInterrupt):
            print("\nLimpeza cancelada. Nenhum registro foi alterado.")
            return 1
        if confirmacao.strip() != "LIMPAR":
            print("Limpeza cancelada. Nenhum registro foi alterado.")
            return 0
        try:
            # Reinicia a base e o marcador, mantendo intacto o arquivo de exemplos.
            ArquivoJSON(caminho).salvar(ArvoreDatas(), 1)
        except ErroPersistencia as erro:
            print(f"Limpeza não concluída: {erro}", file=sys.stderr)
            return 1
        print("Base limpa. Todos os registros foram apagados e os códigos reiniciados em 1.")
        print("Use python3 main.py demo para importar os exemplos novamente.")
        return 0
    # --- PRINCIPAL IMPORTAÇÃO DA DEMONSTRAÇÃO ---
    if opcoes.comando == "demo" or opcoes.importar_demonstracao:
        # Este caminho funciona sem Tkinter e sem display. Feche a interface antes.
        try:
            sistema = Sistema(ArquivoJSON(caminho))
            quantidade = sistema.carregar_demonstracao(BASE / "dados" / "demonstracao.json")
        except (ErroValidacao, ErroPersistencia) as erro:
            print(f"Importação não concluída: {erro}", file=sys.stderr)
            return 1
        if quantidade:
            print(f"{quantidade} exemplos importados. Os cadastros existentes foram preservados.")
        else:
            print("A demonstração já foi importada. Nenhum registro foi acrescentado.")
        print("Abra o aplicativo, acesse Consulta e resultados e escolha Todos para ver disponíveis e devolvidos.")
        return 0

    # --- INICIALIZAÇÃO GRÁFICA E TRATAMENTO DE FALHAS ---
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        print("Tkinter indisponível. Consulte a instalação no README.md.", file=sys.stderr)
        return 1
    from achados.interface import Aplicacao
    try:
        raiz = tk.Tk()
    except tk.TclError as erro:
        print(f"Não foi possível abrir a interface gráfica: {erro}\n"
              "Execute em uma sessão desktop com suporte a Tkinter.", file=sys.stderr)
        return 1
    try:
        sistema = Sistema(ArquivoJSON(caminho))
    except ErroPersistencia as erro:
        raiz.withdraw()
        messagebox.showerror("Falha ao carregar os registros", f"{erro}\n\n"
                             "A aplicação será encerrada para preservar o arquivo. "
                             "Faça uma cópia e corrija o arquivo antes de tentar novamente.", parent=raiz)
        raiz.destroy()
        return 1
    # --- PRINCIPAL EXECUÇÃO DA INTERFACE ---
    Aplicacao(raiz, sistema)
    raiz.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
