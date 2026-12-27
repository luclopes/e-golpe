"""Leitura da linha digitável do boleto (bancário, 47 dígitos, e de conta/convênio, 48 dígitos).

Confere os dígitos verificadores e mostra o banco, o valor e o vencimento escritos no código.
⚠️ Dígito certo NÃO quer dizer boleto verdadeiro: o boleto falso também é gerado num banco de verdade.
O que denuncia o golpe é o banco e o nome do beneficiário não baterem com quem você deve pagar.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, timedelta

from bancos import nome_do_banco

BASE_ANTIGA = date(1997, 10, 7)  # fator 1000 = 03/07/2000 ... fator 9999 = 21/02/2025
BASE_NOVA = date(2025, 2, 22)  # regra da Febraban: em 22/02/2025 o fator voltou a 1000

_RE_LINHA = re.compile(r"(?<!\d)(?:\d[\d .\-]{44,60}\d)(?!\d)")


def modulo10(numeros: str) -> int:
    soma = 0
    peso = 2
    for d in reversed(numeros):
        produto = int(d) * peso
        soma += produto // 10 + produto % 10
        peso = 1 if peso == 2 else 2
    return (10 - soma % 10) % 10


def modulo11_bancario(numeros: str) -> int:
    soma = 0
    peso = 2
    for d in reversed(numeros):
        soma += int(d) * peso
        peso = 2 if peso == 9 else peso + 1
    dv = 11 - soma % 11
    return 1 if dv in (0, 10, 11) else dv


def modulo11_convenio(numeros: str) -> int:
    soma = 0
    peso = 2
    for d in reversed(numeros):
        soma += int(d) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    if resto in (0, 1):
        return 0
    if resto == 10:
        return 1
    return 11 - resto


def vencimento(fator: int, hoje: date) -> date | None:
    """O fator é ambíguo desde 2025: escolhe, entre as duas bases, a data mais perto de hoje."""
    if fator == 0:
        return None
    candidatas = [BASE_NOVA + timedelta(days=fator - 1000)]
    if fator >= 1000:
        candidatas.append(BASE_ANTIGA + timedelta(days=fator))
    return min(candidatas, key=lambda d: abs((d - hoje).days))


@dataclass
class Boleto:
    linha: str
    tipo: str  # "bancário" ou "conta/convênio"
    digitos_ok: bool
    banco_codigo: str | None = None
    banco_nome: str | None = None
    valor: str | None = None
    vencimento: date | None = None
    segmento: str | None = None
    problemas: list[str] = field(default_factory=list)


_SEGMENTOS = {
    "1": "prefeitura",
    "2": "saneamento (água e esgoto)",
    "3": "energia elétrica e gás",
    "4": "telecomunicações",
    "5": "órgão do governo",
    "6": "carnê ou empresa com CNPJ",
    "7": "multa de trânsito",
    "9": "uso exclusivo do banco",
}


def _valor_em_reais(centavos: str) -> str | None:
    n = int(centavos)
    if n == 0:
        return None
    return f"R$ {n // 100:,}.{n % 100:02d}".replace(",", "X").replace(".", ",").replace("X", ".")


def ler_boleto(linha: str, hoje: date | None = None) -> Boleto:
    hoje = hoje or date.today()
    d = re.sub(r"\D", "", linha)
    if len(d) == 47:
        return _bancario(d, hoje)
    if len(d) == 48 and d[0] == "8":
        return _convenio(d)
    b = Boleto(linha=d, tipo="desconhecido", digitos_ok=False)
    b.problemas.append(f"tem {len(d)} dígitos; o boleto tem 47 (bancário) ou 48 começando com 8 (conta)")
    return b


def _bancario(d: str, hoje: date) -> Boleto:
    c1, c2, c3, dv_geral, fator, valor = d[0:10], d[10:21], d[21:32], d[32], d[33:37], d[37:47]
    b = Boleto(linha=d, tipo="bancário", digitos_ok=True)
    for nome, campo in (("1º", c1), ("2º", c2), ("3º", c3)):
        if modulo10(campo[:-1]) != int(campo[-1]):
            b.digitos_ok = False
            b.problemas.append(f"o dígito do {nome} bloco não confere (erro de digitação ou código alterado)")
    codigo_barras = d[0:4] + dv_geral + fator + valor + c1[4:9] + c2[0:10] + c3[0:10]
    if modulo11_bancario(codigo_barras[:4] + codigo_barras[5:]) != int(dv_geral):
        b.digitos_ok = False
        b.problemas.append("o dígito geral não confere (erro de digitação ou código alterado)")
    b.banco_codigo = d[0:3]
    b.banco_nome = nome_do_banco(b.banco_codigo)
    b.valor = _valor_em_reais(valor)
    b.vencimento = vencimento(int(fator), hoje)
    if d[3] != "9":
        b.problemas.append("a moeda não é o real (o 4º dígito deveria ser 9)")
    return b


def _convenio(d: str) -> Boleto:
    blocos = [d[i : i + 12] for i in range(0, 48, 12)]
    b = Boleto(linha=d, tipo="conta/convênio", digitos_ok=True)
    ref = d[2]
    if ref in "67":
        calc = modulo10
    elif ref in "89":
        calc = modulo11_convenio
    else:
        b.digitos_ok = False
        b.problemas.append("o 3º dígito (tipo de valor) é inválido")
        return b
    for n, bloco in enumerate(blocos, start=1):
        if calc(bloco[:11]) != int(bloco[11]):
            b.digitos_ok = False
            b.problemas.append(f"o dígito do {n}º bloco não confere")
    barras = "".join(bl[:11] for bl in blocos)
    if calc(barras[:3] + barras[4:]) != int(barras[3]):
        b.digitos_ok = False
        b.problemas.append("o dígito geral não confere")
    b.segmento = _SEGMENTOS.get(d[1], "desconhecido")
    if ref in "68":
        b.valor = _valor_em_reais(barras[4:15])
    return b


def achar_boletos(texto: str) -> list[str]:
    achados = []
    for m in _RE_LINHA.finditer(texto):
        so = re.sub(r"\D", "", m.group(0))
        if len(so) == 47 or (len(so) == 48 and so[0] == "8"):
            achados.append(m.group(0))
    return achados


def montar_linha_bancaria(banco: str, fator: int, centavos: int, campo_livre: str) -> str:
    """Monta uma linha digitável válida. Serve para os testes e para os exemplos com dados inventados."""
    assert len(banco) == 3 and len(campo_livre) == 25
    sem_dv = f"{banco}9{fator:04d}{centavos:010d}{campo_livre}"
    dv = modulo11_bancario(sem_dv)
    c1 = f"{banco}9{campo_livre[0:5]}"
    c2 = campo_livre[5:15]
    c3 = campo_livre[15:25]
    return (
        f"{c1[:5]}.{c1[5:]}{modulo10(c1)} {c2[:5]}.{c2[5:]}{modulo10(c2)} "
        f"{c3[:5]}.{c3[5:]}{modulo10(c3)} {dv} {fator:04d}{centavos:010d}"
    )
