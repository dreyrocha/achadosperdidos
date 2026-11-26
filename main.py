"""Execute: python3 main.py. A pasta de dados independe do diretório atual."""
from pathlib import Path
import sys


def main():
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        print("Tkinter indisponível. Consulte a instalação no README.md.", file=sys.stderr)
        return 1
    from achados.interface import Aplicacao
    from achados.persistencia import ArquivoJSON, ErroPersistencia
    from achados.servico import Sistema
    try:
        raiz = tk.Tk()
    except tk.TclError as erro:
        print(f"Não foi possível abrir a interface gráfica: {erro}\n"
              "Execute em uma sessão desktop com suporte a Tkinter.", file=sys.stderr)
        return 1
    base = Path(__file__).resolve().parent
    try:
        sistema = Sistema(ArquivoJSON(base / "dados" / "registros.json"))
    except ErroPersistencia as erro:
        raiz.withdraw()
        messagebox.showerror("Falha ao carregar os registros", f"{erro}\n\n"
                             "A aplicação será encerrada para preservar o arquivo. "
                             "Faça uma cópia e corrija o arquivo antes de tentar novamente.", parent=raiz)
        raiz.destroy()
        return 1
    Aplicacao(raiz, sistema, base / "dados" / "demonstracao.json")
    raiz.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
