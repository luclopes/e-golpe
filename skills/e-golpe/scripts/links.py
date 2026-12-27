"""Sinais de link suspeito, sem abrir o link.

Abrir o link de um golpe já é um risco (rastreio, download, página que pede senha). Esta análise lê só o
texto do endereço.
"""
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

_RE_URL = re.compile(
    r"(?:(?:https?://)|(?:www\.))[^\s<>\"')\]]+|\b[a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)*\.(?:com|net|org|br|io|co|xyz|top|online|site|shop|click|info|app|link|live|icu|me|ly|gl|at|cc)(?:/[^\s<>\"')\]]*)?",
    re.I,
)

# Sufixos de dois níveis usados no Brasil (e alguns de fora) para achar o "domínio de verdade".
_SUFIXOS_DUPLOS = {
    "com.br", "net.br", "org.br", "gov.br", "edu.br", "art.br", "blog.br", "app.br", "dev.br",
    "ind.br", "inf.br", "jus.br", "leg.br", "mil.br", "mp.br", "tv.br", "eco.br", "seg.br",
    "co.uk", "com.ar", "com.mx", "com.pt",
}

ENCURTADORES = {
    "bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "t.co", "rb.gy", "shorturl.at", "encurtador.com.br",
    "goo.gl", "ow.ly", "tiny.cc", "s.id", "v.gd", "abre.ai", "l1nk.dev", "short.gy", "t.ly",
}

TLD_ARRISCADOS = {"xyz", "top", "click", "icu", "online", "site", "shop", "live", "info", "cc", "buzz", "rest", "cfd", "sbs"}

# Marca -> domínios oficiais. Marca no endereço fora destes domínios é o sinal mais forte de imitação.
MARCAS = {
    "itau": {"itau.com.br"},
    "bradesco": {"bradesco.com.br"},
    "santander": {"santander.com.br"},
    "caixa": {"caixa.gov.br"},
    "nubank": {"nubank.com.br", "nu.com.br"},
    "bancodobrasil": {"bb.com.br"},
    "inter": {"inter.co", "bancointer.com.br"},
    "picpay": {"picpay.com"},
    "mercadopago": {"mercadopago.com.br", "mercadopago.com"},
    "mercadolivre": {"mercadolivre.com.br", "mercadolibre.com"},
    "correios": {"correios.com.br"},
    "receita": {"gov.br"},
    "receitafederal": {"gov.br"},
    "detran": {"gov.br"},
    "gov": {"gov.br"},
    "serasa": {"serasa.com.br"},
    "whatsapp": {"whatsapp.com", "wa.me"},
    "instagram": {"instagram.com"},
    "shopee": {"shopee.com.br"},
    "magalu": {"magazineluiza.com.br", "magalu.com"},
    "amazon": {"amazon.com.br", "amazon.com"},
}

# Marcas curtas ou que são palavras comuns ("inter", "gov", "receita") só contam como pedaço inteiro do
# endereço, para "receitasdebolo.com" ou "internet.com" não virarem alarme falso.
MARCAS_SO_PALAVRA_INTEIRA = {"inter", "gov", "receita", "caixa", "amazon"}


@dataclass
class Link:
    texto: str
    host: str
    dominio: str
    sinais: list[str] = field(default_factory=list)


def dominio_registrado(host: str) -> str:
    partes = host.lower().strip(".").split(".")
    if len(partes) >= 3 and ".".join(partes[-2:]) in _SUFIXOS_DUPLOS:
        return ".".join(partes[-3:])
    return ".".join(partes[-2:])


def _eh_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def analisar_link(texto: str) -> Link:
    bruto = texto.strip().rstrip(".,;:!?")
    alvo = bruto if re.match(r"^https?://", bruto, re.I) else "http://" + bruto
    partes = urlsplit(alvo)
    host = (partes.hostname or "").lower()
    dominio = host if _eh_ip(host) else dominio_registrado(host)
    link = Link(texto=bruto, host=host, dominio=dominio)

    if bruto.lower().startswith("http://"):
        link.sinais.append("não usa https (site de banco e de loja séria usa)")
    if "@" in (partes.netloc or ""):
        link.sinais.append("tem @ no endereço: o site de verdade é o que vem DEPOIS do @")
    if _eh_ip(host):
        link.sinais.append("o endereço é um número (IP), não um nome de site")
    if "xn--" in host:
        link.sinais.append("usa letras disfarçadas (punycode): o nome pode imitar outro com letras parecidas")
    if dominio in ENCURTADORES:
        link.sinais.append("é um link encurtado: esconde para onde leva")
    tld = dominio.rsplit(".", 1)[-1]
    if tld in TLD_ARRISCADOS:
        link.sinais.append(f"termina em .{tld}, final barato muito usado em golpe")
    if host.count("-") >= 2:
        link.sinais.append("muitos hífens no nome, comum em site falso (ex.: banco-seguranca-atualizar)")

    pedacos = [p for p in re.split(r"[.\-]", host) if p]
    for marca, oficiais in MARCAS.items():
        if marca in MARCAS_SO_PALAVRA_INTEIRA:
            cita = marca in pedacos
        else:
            cita = any(p.startswith(marca) or p.endswith(marca) for p in pedacos)
        oficial = any(host == o or host.endswith("." + o) for o in oficiais)
        if cita and not oficial:
            link.sinais.append(f"cita \"{marca}\" mas o site é {dominio}, que não é o endereço oficial")
            break
    return link


def achar_links(texto: str) -> list[str]:
    vistos: list[str] = []
    for m in _RE_URL.finditer(texto):
        url = m.group(0).rstrip(".,;:!?")
        if m.start() > 0 and texto[m.start() - 1] == "@":
            continue  # é a parte final de um e-mail, não link
        if url not in vistos:
            vistos.append(url)
    return vistos
