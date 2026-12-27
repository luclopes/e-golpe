#!/usr/bin/env python3
"""É golpe? Analisa uma mensagem suspeita sem abrir link e sem mandar nada para a internet.

Uso:
    python analisar.py "texto da mensagem"
    python analisar.py -a mensagem.txt
    cat mensagem.txt | python analisar.py
    python analisar.py --json "texto"        (saída para outro programa ou para o agente)

Só usa a biblioteca padrão do Python 3.10+.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from boleto import achar_boletos, ler_boleto  # noqa: E402
from links import analisar_link, achar_links  # noqa: E402
from pix import achar_pix, ler_pix, mascarar_documento  # noqa: E402
from sinais import achar_sinais, nivel  # noqa: E402

VERSAO = "0.1.0"

O_QUE_FAZER = {
    "ALTO": [
        "Não pague, não clique e não passe código nenhum.",
        "Confirme por OUTRO caminho: ligue para o número que você já tinha salvo, ou abra o app do banco você mesmo.",
        "Se já pagou: ligue agora para o seu banco e peça o MED (Mecanismo Especial de Devolução do Pix).",
    ],
    "MÉDIO": [
        "Pare antes de pagar ou clicar.",
        "Confirme com a pessoa ou a empresa por um contato que você já conhecia, nunca pelo que veio na mensagem.",
    ],
    "BAIXO": [
        "Há um sinal fraco. Confirme o destinatário antes de pagar.",
    ],
    "SEM SINAIS CONHECIDOS": [
        "Não achei os sinais que conheço. Isso NÃO quer dizer que é seguro: golpe novo não está na lista.",
    ],
}


def analisar(texto: str, hoje: date | None = None) -> dict:
    sinais = achar_sinais(texto)
    pontos = sum(s.peso for s in sinais)

    links = [analisar_link(u) for u in achar_links(texto)]
    for link in links:
        if any("endereço oficial" in s for s in link.sinais):
            pontos += 3
        elif link.sinais:
            pontos += 1

    pixes = [ler_pix(c) for c in achar_pix(texto)]
    for p in pixes:
        if not p.crc_ok:
            pontos += 3

    boletos = [ler_boleto(b, hoje) for b in achar_boletos(texto)]
    for b in boletos:
        if not b.digitos_ok:
            pontos += 2

    n = nivel(pontos)
    return {
        "versao": VERSAO,
        "nivel": n,
        "pontos": pontos,
        "sinais": [asdict(s) for s in sinais],
        "links": [asdict(link) for link in links],
        "pix": [
            {
                **{k: v for k, v in asdict(p).items() if k != "codigo"},
                "chave": mascarar_documento(p.chave, p.tipo_chave or "") if p.chave else None,
                "dinamico": p.dinamico,
            }
            for p in pixes
        ],
        "boletos": [{**asdict(b), "vencimento": b.vencimento.isoformat() if b.vencimento else None} for b in boletos],
        "o_que_fazer": O_QUE_FAZER[n],
    }


def _formatar(r: dict) -> str:
    linhas = ["É GOLPE?  (nada foi aberto nem enviado para a internet)", "", f"Nível de alerta: {r['nivel']}", ""]
    if r["sinais"]:
        linhas.append("Sinais na mensagem:")
        linhas += [f"  ! {s['nome']}: {s['explicacao']}" for s in r["sinais"]]
        linhas.append("")
    for link in r["links"]:
        linhas.append(f"Link: {link['texto']}")
        linhas.append(f"  site de verdade: {link['dominio'] or '(não deu para ler)'}")
        linhas += [f"  ! {s}" for s in link["sinais"]] or ["  nenhum sinal no endereço (isso não prova que o site é bom)"]
        linhas.append("")
    for p in r["pix"]:
        linhas.append("Pix copia e cola:")
        linhas.append(f"  quem recebe: {p['recebedor'] or '(não informado)'}  ·  cidade: {p['cidade'] or '-'}")
        linhas.append(f"  valor: {('R$ ' + p['valor'].replace('.', ',')) if p['valor'] else 'você digita'}  ·  chave: {p['chave'] or '(cobrança com link)'} ({p['tipo_chave'] or 'dinâmico'})")
        linhas += [f"  ! {x}" for x in p["problemas"]]
        linhas.append("  → O nome acima é QUEM RECEBE o dinheiro. Não é a pessoa ou a loja que você espera? Não pague.")
        linhas.append("")
    for b in r["boletos"]:
        linhas.append(f"Boleto ({b['tipo']}):")
        if b["banco_codigo"]:
            linhas.append(f"  banco: {b['banco_codigo']} {b['banco_nome']}  ·  valor: {b['valor'] or '-'}  ·  vencimento: {b['vencimento'] or '-'}")
        if b["segmento"]:
            linhas.append(f"  tipo de conta: {b['segmento']}  ·  valor: {b['valor'] or '-'}")
        linhas.append(f"  dígitos: {'conferem' if b['digitos_ok'] else 'NÃO conferem'}")
        linhas += [f"  ! {x}" for x in b["problemas"]]
        linhas.append("  → Dígito certo não prova nada. No app do banco, confira o NOME do beneficiário antes de confirmar.")
        linhas.append("")
    linhas.append("O que fazer agora:")
    linhas += [f"  • {x}" for x in r["o_que_fazer"]]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="analisar.py", description="É golpe? Analisa uma mensagem suspeita sem abrir nada.")
    parser.add_argument("texto", nargs="*", help="o texto da mensagem (ou use -a, ou mande pela entrada padrão)")
    parser.add_argument("-a", "--arquivo", type=Path, help="ler a mensagem de um arquivo de texto")
    parser.add_argument("--json", action="store_true", help="saída em JSON")
    parser.add_argument("--hoje", type=date.fromisoformat, help="data de referência para o vencimento do boleto (AAAA-MM-DD)")
    parser.add_argument("--versao", action="version", version=VERSAO)
    args = parser.parse_args(argv)

    if args.arquivo:
        texto = args.arquivo.read_text(encoding="utf-8")
    elif args.texto:
        texto = " ".join(args.texto)
    elif not sys.stdin.isatty():
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")  # no Windows a entrada padrão não é UTF-8
        texto = sys.stdin.read()
    else:
        parser.print_help()
        return 2

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    resultado = analisar(texto, args.hoje)
    print(json.dumps(resultado, ensure_ascii=False, indent=2) if args.json else _formatar(resultado))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
