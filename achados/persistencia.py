"""JSON não é um mecanismo de consulta; só salva e recupera registros."""
import json
from pathlib import Path
from .arvore import ArvoreDatas
from .modelo import Objeto


class ErroPersistencia(Exception):
    pass


class ArquivoJSON:
    def __init__(self, caminho):
        self.caminho = Path(caminho)
        self.demonstracao_importada = False

    # --- PRINCIPAL LEITURA DO JSON ---
    def carregar(self):
        arvore = ArvoreDatas()
        try:
            texto = self.caminho.read_text(encoding="utf-8")
        except FileNotFoundError:
            return arvore, 1
        except (OSError, UnicodeError) as erro:
            raise ErroPersistencia(f"Não foi possível ler {self.caminho}: {erro}") from erro
        try:
            dados = json.loads(texto)
            # --- VALIDAÇÃO DO FORMATO E DOS CONTROLES DO ARQUIVO ---
            if not isinstance(dados, dict) or dados.get("versao") != 1:
                raise ValueError("Formato ou versão de arquivo inválido.")
            if not isinstance(dados.get("objetos"), list):
                raise ValueError("O campo objetos deve ser uma lista JSON.")
            proximo = dados.get("proximo_codigo")
            if type(proximo) is not int or proximo < 1:
                raise ValueError("Controle de códigos inválido.")
            importada = dados.get("demonstracao_importada", False)
            if type(importada) is not bool:
                raise ValueError("Controle de importação da demonstração inválido.")
            # --- PRINCIPAL RECONSTRUÇÃO DA ÁRVORE E DAS LISTAS ---
            maior = 0
            for registro in dados["objetos"]:
                objeto = Objeto.de_dict(registro)
                arvore.inserir(objeto)  # Rejeita duplicatas, sem índice hash auxiliar.
                maior = max(maior, objeto.codigo)
            self.demonstracao_importada = importada
            return arvore, max(proximo, maior + 1)
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as erro:
            raise ErroPersistencia(
                f"Arquivo inválido: {self.caminho}. Nenhum dado foi alterado. {erro}"
            ) from erro

    # --- PRINCIPAL CONVERSÃO DOS REGISTROS PARA JSON ---
    def salvar(self, arvore, proximo_codigo):
        dados = {"versao": 1, "proximo_codigo": proximo_codigo,
                 "demonstracao_importada": self.demonstracao_importada,
                 "objetos": [objeto.para_dict() for objeto in arvore.objetos()]}
        # --- GRAVAÇÃO COM PROTEÇÃO DO ARQUIVO ORIGINAL ---
        temporario = self.caminho.with_name(self.caminho.name + ".tmp")
        try:
            self.caminho.parent.mkdir(parents=True, exist_ok=True)
            temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
            # Substitui somente depois de escrever: uma falha preserva o arquivo anterior.
            temporario.replace(self.caminho)
        except (OSError, UnicodeError) as erro:
            raise ErroPersistencia(f"Não foi possível salvar {self.caminho}: {erro}") from erro
