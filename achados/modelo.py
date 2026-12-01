"""Dados e validações compartilhadas pela interface e pela persistência."""
from dataclasses import dataclass
from datetime import date, datetime, time


# --- VALIDAÇÃO E CONVERSÃO DE DATAS E HORÁRIOS ---
class ErroValidacao(ValueError):
    """Entrada incompatível com as regras do sistema."""


def data_brasileira(texto):
    if not texto.strip():
        return None
    try:
        valor = datetime.strptime(texto.strip(), "%d/%m/%Y").date()
        if valor.strftime("%d/%m/%Y") != texto.strip():
            raise ValueError
        return valor
    except ValueError as erro:
        raise ErroValidacao("Informe uma data válida no formato DD/MM/AAAA.") from erro


def horario_brasileiro(texto):
    if not texto.strip():
        return None
    try:
        valor = datetime.strptime(texto.strip(), "%H:%M").time()
        if valor.strftime("%H:%M") != texto.strip():
            raise ValueError
        return valor
    except ValueError as erro:
        raise ErroValidacao("Informe um horário válido no formato HH:MM.") from erro


# --- PRINCIPAL DADOS DO OBJETO ---
@dataclass
class Objeto:
    codigo: int
    entrada: datetime
    descricao: str
    categoria: str
    armazenamento: str
    cor: str = ""
    local_encontrado: str = ""
    data_encontrado: date | None = None
    hora_encontrado: time | None = None
    situacao: str = "disponível"
    devolucao: datetime | None = None

    # --- VALIDAÇÃO DOS DADOS DO OBJETO ---
    def __post_init__(self):
        if type(self.codigo) is not int or self.codigo < 1:
            raise ErroValidacao("O código deve ser um inteiro positivo.")
        if not isinstance(self.entrada, datetime) or self.entrada.tzinfo is not None:
            raise ErroValidacao("Entrada deve ser uma data e hora local válida.")
        for campo in ("descricao", "categoria", "armazenamento", "cor", "local_encontrado"):
            valor = getattr(self, campo)
            if not isinstance(valor, str):
                raise ErroValidacao(f"O campo {campo} deve conter texto.")
            setattr(self, campo, valor.strip())
        if not all((self.descricao, self.categoria, self.armazenamento)):
            raise ErroValidacao("Preencha descrição, categoria e local de armazenamento.")
        if self.data_encontrado is not None and type(self.data_encontrado) is not date:
            raise ErroValidacao("Data em que foi encontrado inválida.")
        if self.hora_encontrado is not None and type(self.hora_encontrado) is not time:
            raise ErroValidacao("Horário em que foi encontrado inválido.")
        if self.data_encontrado and self.data_encontrado > self.entrada.date():
            raise ErroValidacao("A data em que foi encontrado não pode ser posterior à entrada.")
        if (self.data_encontrado == self.entrada.date() and self.hora_encontrado
                and self.hora_encontrado > self.entrada.time()):
            raise ErroValidacao("O horário encontrado não pode ser posterior à entrada nesse dia.")
        if self.situacao not in ("disponível", "devolvido"):
            raise ErroValidacao("Situação inválida.")
        if (self.situacao == "devolvido") != (self.devolucao is not None):
            raise ErroValidacao("Situação e registro de devolução incompatíveis.")
        if self.devolucao is not None:
            if not isinstance(self.devolucao, datetime) or self.devolucao.tzinfo is not None:
                raise ErroValidacao("Devolução deve ser uma data e hora local válida.")
            if self.devolucao < self.entrada:
                raise ErroValidacao("A devolução não pode ser anterior à entrada.")

    # --- PRINCIPAL CONVERSÃO ENTRE OBJETO E DICIONÁRIO JSON ---
    def para_dict(self):
        return {
            "codigo": self.codigo, "entrada": self.entrada.isoformat(),
            "descricao": self.descricao, "categoria": self.categoria,
            "armazenamento": self.armazenamento, "cor": self.cor,
            "local_encontrado": self.local_encontrado,
            "data_encontrado": self.data_encontrado.isoformat() if self.data_encontrado else None,
            "hora_encontrado": self.hora_encontrado.isoformat() if self.hora_encontrado else None,
            "situacao": self.situacao,
            "devolucao": self.devolucao.isoformat() if self.devolucao else None,
        }

    @classmethod
    def de_dict(cls, dados):
        # Só a fronteira JSON utiliza dicionários; as consultas usam os nós.
        valores = dict(dados)
        for campo, tipo in (("entrada", datetime), ("data_encontrado", date),
                            ("hora_encontrado", time), ("devolucao", datetime)):
            if valores.get(campo) is not None:
                valores[campo] = tipo.fromisoformat(valores[campo])
        return cls(**valores)
