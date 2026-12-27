#!/usr/bin/env python3
"""Confere cada skill contra a especificação aberta (https://agentskills.io/specification).

- SKILL.md começa com o cabeçalho YAML entre `---`;
- `name`: 1 a 64 caracteres, minúsculas, números e hífen, sem hífen no começo, no fim ou duplo,
  e igual ao nome da pasta;
- `description`: 1 a 1024 caracteres;
- todo arquivo citado como `references/...` ou `scripts/...` existe;
- o SKILL.md tem menos de 500 linhas (recomendação da especificação).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_RE_NOME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_RE_CITADO = re.compile(r"`((?:references|scripts)/[^`\s]+)`")


def ler_cabecalho(texto: str) -> tuple[dict[str, str], str]:
    if not texto.startswith("---\n"):
        raise ValueError("o SKILL.md não começa com o cabeçalho `---`")
    fim = texto.find("\n---\n", 4)
    if fim == -1:
        raise ValueError("o cabeçalho não fecha com `---`")
    campos: dict[str, str] = {}
    for linha in texto[4:fim].splitlines():
        if not linha.strip():
            continue
        if ":" not in linha or linha.startswith((" ", "\t")):
            raise ValueError(f"linha de cabeçalho que este verificador não entende: {linha!r}")
        chave, valor = linha.split(":", 1)
        campos[chave.strip()] = valor.strip()
    return campos, texto[fim + 5 :]


def conferir(pasta: Path) -> list[str]:
    erros: list[str] = []
    arquivo = pasta / "SKILL.md"
    if not arquivo.is_file():
        return [f"{pasta.name}: falta o SKILL.md"]
    texto = arquivo.read_text(encoding="utf-8")
    try:
        campos, corpo = ler_cabecalho(texto)
    except ValueError as erro:
        return [f"{pasta.name}: {erro}"]
    nome = campos.get("name", "")
    if not (1 <= len(nome) <= 64 and _RE_NOME.match(nome)):
        erros.append(f"{pasta.name}: `name` inválido: {nome!r}")
    if nome != pasta.name:
        erros.append(f"{pasta.name}: `name` ({nome}) diferente do nome da pasta")
    descricao = campos.get("description", "")
    if not 1 <= len(descricao) <= 1024:
        erros.append(f"{pasta.name}: `description` com {len(descricao)} caracteres (tem de ter de 1 a 1024)")
    for citado in _RE_CITADO.findall(corpo):
        if not (pasta / citado).exists():
            erros.append(f"{pasta.name}: cita {citado}, que não existe")
    if texto.count("\n") >= 500:
        erros.append(f"{pasta.name}: SKILL.md com 500 linhas ou mais")
    return erros


def pastas_de_skill() -> list[Path]:
    return sorted(p for p in (RAIZ / "skills").iterdir() if p.is_dir())


def main() -> int:
    pastas = pastas_de_skill()
    erros = [e for p in pastas for e in conferir(p)]
    for e in erros:
        print(f"ERRO  {e}")
    print(f"{len(pastas)} skills conferidas, {len(erros)} erros")
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
