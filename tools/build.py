#!/usr/bin/env python3
"""Gera o que se entrega a quem não usa terminal, sempre a partir das skills (uma fonte só):

- `dist/<skill>.zip`: para enviar no Claude.ai (a pasta da skill no topo do zip, como o Claude pede);
- `prompt/para-chatgpt-e-gemini.md`: o mesmo conhecimento em texto, para colar em qualquer chat de IA.

Uso:
    python tools/build.py           gera os arquivos
    python tools/build.py --check   só confere se o prompt está em dia (usado no CI)
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / "skills"
PROMPT = RAIZ / "prompt" / "para-chatgpt-e-gemini.md"
IGNORAR = {"__pycache__", ".DS_Store"}

CABECALHO_PROMPT = """<!-- Arquivo gerado por tools/build.py a partir de skills/. Não edite à mão. -->
# É golpe? (versão para colar no ChatGPT, no Gemini ou em qualquer chat de IA)

**Como usar:** copie TUDO o que está abaixo da linha, cole numa conversa nova e mande. Depois, cole a
mensagem suspeita (ou descreva a ligação) e pergunte "é golpe?".

---

Você vai seguir as instruções abaixo durante toda esta conversa. Você não consegue rodar o programa
`scripts/analisar.py` citado no texto: faça as mesmas conferências lendo a mensagem com atenção
(quem recebe o Pix, o banco do boleto, o site de verdade do link e as frases dos golpes da lista).
Responda "Entendi. Cole a mensagem suspeita." e espere.

"""


def _corpo(arquivo: Path) -> str:
    texto = arquivo.read_text(encoding="utf-8")
    if texto.startswith("---\n"):
        texto = texto[texto.find("\n---\n", 4) + 5 :]
    return texto.strip() + "\n"


def montar_prompt() -> str:
    pasta = SKILLS / "e-golpe"
    partes = [CABECALHO_PROMPT, _corpo(pasta / "SKILL.md")]
    for ref in sorted((pasta / "references").glob("*.md")):
        partes += ["\n---\n\n", _corpo(ref)]
    return "".join(partes)


def montar_zips(destino: Path) -> list[Path]:
    destino.mkdir(exist_ok=True)
    feitos = []
    for pasta in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        alvo = destino / f"{pasta.name}.zip"
        with zipfile.ZipFile(alvo, "w", zipfile.ZIP_DEFLATED) as z:
            for arq in sorted(pasta.rglob("*")):
                if arq.is_file() and not (set(arq.relative_to(pasta).parts) & IGNORAR):
                    z.write(arq, Path(pasta.name) / arq.relative_to(pasta))
        feitos.append(alvo)
    return feitos


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    novo = montar_prompt()
    if args.check:
        atual = PROMPT.read_text(encoding="utf-8") if PROMPT.exists() else ""
        if atual != novo:
            print("prompt/para-chatgpt-e-gemini.md está desatualizado: rode `python tools/build.py`")
            return 1
        print("prompt em dia")
        return 0
    PROMPT.parent.mkdir(exist_ok=True)
    PROMPT.write_text(novo, encoding="utf-8", newline="\n")
    for z in montar_zips(RAIZ / "dist"):
        print(f"gerado {z.relative_to(RAIZ)}")
    print(f"gerado {PROMPT.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
