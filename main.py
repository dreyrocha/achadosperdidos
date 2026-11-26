"""Interface: python3 main.py. Exemplos: python3 main.py --importar-demonstracao."""
import argparse
from pathlib import Path
import sys
from achados.modelo import ErroValidacao
from achados.persistencia import ArquivoJSON, ErroPersistencia
from achados.servico import Sistema


BASE = Path(__file__).resolve().parent


def main(argumentos=None):
    parser = argparse.ArgumentParser(description="Sistema interno de achados e perdidos.")
    parser.add_argument("--importar-demonstracao", action="store_true",
                        help="acrescenta os exemplos à base uma única vez, sem abrir a interface")
    opcoes = parser.parse_args(argumentos)
    caminho = BASE / "dados" / "registros.json"
    if opcoes.importar_demonstracao:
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
    Aplicacao(raiz, sistema)
    raiz.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
