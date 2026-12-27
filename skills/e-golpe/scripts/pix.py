"""Leitura do Pix "copia e cola" (BR Code, padrão EMV MPM do Banco Central).

Não faz nenhuma chamada de rede: só lê o texto e mostra quem recebe.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

GUI_PIX = "br.gov.bcb.pix"

_RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_RE_EVP = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
_RE_FIM = re.compile(r"6304[0-9A-Fa-f]{4}")


def crc16_ccitt(dados: str) -> str:
    """CRC-16/CCITT-FALSE (polinômio 0x1021, início 0xFFFF), em 4 dígitos hexadecimais maiúsculos."""
    crc = 0xFFFF
    for byte in dados.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return f"{crc:04X}"


def ler_tlv(texto: str) -> list[tuple[str, str]]:
    """Separa o texto em pares (id, valor). Levanta ValueError se o formato quebrar."""
    itens: list[tuple[str, str]] = []
    i = 0
    while i < len(texto):
        if i + 4 > len(texto):
            raise ValueError("campo incompleto no fim do código")
        ident, tam = texto[i : i + 2], texto[i + 2 : i + 4]
        if not (ident.isdigit() and tam.isdigit()):
            raise ValueError(f"campo inválido na posição {i}")
        n = int(tam)
        valor = texto[i + 4 : i + 4 + n]
        if len(valor) != n:
            raise ValueError(f"o campo {ident} diz ter {n} caracteres e tem {len(valor)}")
        itens.append((ident, valor))
        i += 4 + n
    return itens


def tipo_da_chave(chave: str) -> str:
    so_digitos = re.sub(r"\D", "", chave)
    if _RE_EVP.match(chave):
        return "chave aleatória"
    if _RE_EMAIL.match(chave):
        return "e-mail"
    if chave.startswith("+55") and len(so_digitos) in (12, 13):
        return "celular"
    if chave.isdigit() and len(chave) == 11:
        return "CPF"
    if chave.isdigit() and len(chave) == 14:
        return "CNPJ"
    return "desconhecido"


def mascarar_documento(chave: str, tipo: str) -> str:
    """CPF e CNPJ aparecem só com o começo e o fim, para o resultado poder ser mostrado a outra pessoa."""
    if tipo == "CPF":
        return f"{chave[:3]}.***.***-{chave[-2:]}"
    if tipo == "CNPJ":
        return f"{chave[:2]}.***.***/****-{chave[-2:]}"
    return chave


@dataclass
class Pix:
    codigo: str
    crc_ok: bool
    recebedor: str | None = None
    cidade: str | None = None
    valor: str | None = None
    chave: str | None = None
    tipo_chave: str | None = None
    url_cobranca: str | None = None
    descricao: str | None = None
    identificador: str | None = None
    problemas: list[str] = field(default_factory=list)

    @property
    def dinamico(self) -> bool:
        return self.url_cobranca is not None


def ler_pix(codigo: str) -> Pix:
    """Lê um Pix copia e cola. Nunca levanta exceção: o que der errado vai para `problemas`."""
    codigo = codigo.strip()
    crc_ok = len(codigo) > 8 and codigo[-8:-4] == "6304" and crc16_ccitt(codigo[:-4]) == codigo[-4:].upper()
    pix = Pix(codigo=codigo, crc_ok=crc_ok)
    if not crc_ok:
        pix.problemas.append("o código de conferência (CRC) não bate: o texto foi alterado ou copiado pela metade")
    try:
        campos = dict(ler_tlv(codigo))
    except ValueError as erro:
        pix.problemas.append(f"formato quebrado: {erro}")
        return pix

    conta = None
    for ident in (f"{n:02d}" for n in range(26, 52)):
        if ident in campos:
            try:
                sub = dict(ler_tlv(campos[ident]))
            except ValueError:
                continue
            if sub.get("00", "").lower() == GUI_PIX:
                conta = sub
                break
    if conta is None:
        pix.problemas.append("não é um Pix: falta a marca br.gov.bcb.pix")
    else:
        if "01" in conta:
            pix.chave = conta["01"]
            pix.tipo_chave = tipo_da_chave(pix.chave)
        if "25" in conta:
            pix.url_cobranca = conta["25"]
        pix.descricao = conta.get("02")

    pix.recebedor = campos.get("59")
    pix.cidade = campos.get("60")
    pix.valor = campos.get("54")
    if "62" in campos:
        try:
            pix.identificador = dict(ler_tlv(campos["62"])).get("05")
        except ValueError:
            pass
    if campos.get("53") not in (None, "986"):
        pix.problemas.append("a moeda não é o real (986)")
    return pix


def achar_pix(texto: str) -> list[str]:
    """Acha códigos Pix copia e cola dentro de um texto qualquer.

    Para cada "000201" procura, na mesma linha, o fim "6304XXXX" que fecha o CRC. Se nenhum fechar,
    devolve o primeiro, para a análise mostrar que o código está alterado.
    """
    achados: list[str] = []
    for linha in texto.splitlines():
        inicio = 0
        while (pos := linha.find("000201", inicio)) != -1:
            fins = [m.end() for m in _RE_FIM.finditer(linha, pos + 40)]
            if not fins:
                break
            escolhido = next((f for f in fins if crc16_ccitt(linha[pos : f - 4]) == linha[f - 4 : f].upper()), fins[0])
            achados.append(linha[pos:escolhido])
            inicio = escolhido
    return achados


def montar_pix(chave: str, recebedor: str, cidade: str, valor: str | None = None, txid: str = "***") -> str:
    """Monta um Pix estático. Serve para os testes e para gerar exemplos com dados inventados."""

    def campo(ident: str, valor_campo: str) -> str:
        return f"{ident}{len(valor_campo):02d}{valor_campo}"

    conta = campo("00", GUI_PIX) + campo("01", chave)
    corpo = campo("00", "01") + campo("26", conta) + campo("52", "0000") + campo("53", "986")
    if valor:
        corpo += campo("54", valor)
    corpo += campo("58", "BR") + campo("59", recebedor) + campo("60", cidade) + campo("62", campo("05", txid))
    corpo += "6304"
    return corpo + crc16_ccitt(corpo)
