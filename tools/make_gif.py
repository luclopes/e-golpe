#!/usr/bin/env python3
"""Gera docs/demo.gif rodando o analisador DE VERDADE nos exemplos (a saída no GIF é a saída real).

Precisa do Pillow (`pip install pillow`), que só este script usa. Uso: python tools/make_gif.py
"""
from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "skills" / "e-golpe" / "scripts" / "analisar.py"
SAIDA = RAIZ / "docs" / "demo.gif"
# Resposta gravada de uma execução real do Claude Code com a skill (ver docs/exemplo-real.md).
RESPOSTA_CLAUDE = RAIZ / "docs" / "resposta-real-claude.txt"

LARGURA, ALTURA = 1180, 660
FUNDO, BARRA, TEXTO, PROMPT, ALERTA, DICA = (15, 18, 25), (32, 36, 46), (220, 224, 230), (250, 204, 21), (248, 113, 113), (134, 239, 172)
CENAS = [
    ("exemplos/falsa-central.txt", "cat exemplos/falsa-central.txt | python analisar.py"),
    ("exemplos/pix-da-loja.txt", "python analisar.py -a exemplos/pix-da-loja.txt"),
]


def _fonte(tamanho: int) -> ImageFont.FreeTypeFont:
    for nome in ("consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc", "LiberationMono-Regular.ttf"):
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


FONTE = _fonte(17)
ALTURA_LINHA = 23


def _cor(linha: str) -> tuple[int, int, int]:
    if linha.startswith("$"):
        return PROMPT
    if linha.startswith(("Veredito:", "O que fazer agora:", "Como confirmar:")):
        return DICA
    if linha.strip().startswith("!") or "ALTO" in linha:
        return ALERTA
    if linha.strip().startswith(("→", "•")):
        return DICA
    return TEXTO


def _quadro(linhas: list[str]) -> Image.Image:
    im = Image.new("RGB", (LARGURA, ALTURA), FUNDO)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, LARGURA, 34), fill=BARRA)
    for i, cor in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((16 + i * 22, 11, 28 + i * 22, 23), fill=cor)
    d.text((LARGURA // 2, 17), "é golpe?  —  nada é aberto nem enviado", font=_fonte(15), fill=(160, 166, 178), anchor="mm")
    visiveis = linhas[-((ALTURA - 50) // ALTURA_LINHA) :]
    for n, linha in enumerate(visiveis):
        d.text((18, 46 + n * ALTURA_LINHA), linha, font=FONTE, fill=_cor(linha))
    return im


def main() -> int:
    quadros: list[Image.Image] = []
    duracoes: list[int] = []
    for exemplo, comando in CENAS:
        saida = subprocess.run(
            [sys.executable, str(SCRIPT), "--hoje", "2026-12-27", "-a", str(RAIZ / exemplo)],
            capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.splitlines()
        mensagem = (RAIZ / exemplo).read_text(encoding="utf-8").splitlines()
        tela: list[str] = []
        for i in range(0, len(comando) + 1, 3):
            quadros.append(_quadro(tela + [f"$ {comando[:i]}"]))
            duracoes.append(45)
        tela.append(f"$ {comando}")
        if comando.startswith("cat"):
            tela += [f"  {m}"[:110] for m in mensagem]
        quadros.append(_quadro(tela))
        duracoes.append(900)
        for linha in saida:
            tela.append(linha[:110])
            quadros.append(_quadro(tela))
            duracoes.append(110)
        duracoes[-1] = 3800

    # Cena final: a skill no Claude Code (resposta real gravada, sem edição de conteúdo).
    pergunta = "> Recebi isso no WhatsApp, é golpe? Posso pagar?  [cola a mensagem da loja]"
    tela = []
    for i in range(0, len(pergunta) + 1, 4):
        quadros.append(_quadro(tela + [f"$ claude  {pergunta[:i]}"]))
        duracoes.append(40)
    tela.append(f"$ claude  {pergunta}")
    tela.append("")
    for bruta in RESPOSTA_CLAUDE.read_text(encoding="utf-8").splitlines():
        limpa = bruta.replace("**", "")
        for pedaco in textwrap.wrap(limpa, 104, subsequent_indent="   ") or [""]:
            tela.append(pedaco)
            quadros.append(_quadro(tela))
            duracoes.append(140)
    duracoes[-1] = 6000
    SAIDA.parent.mkdir(exist_ok=True)
    quadros[0].save(SAIDA, save_all=True, append_images=quadros[1:], duration=duracoes, loop=0, optimize=True)
    print(f"gerado {SAIDA.relative_to(RAIZ)} ({len(quadros)} quadros, {SAIDA.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
