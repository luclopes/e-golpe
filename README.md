<div align="center">

# É golpe?

**Cole a mensagem suspeita. Antes de pagar, a IA confere o Pix, o boleto e o link e diz o que fazer.**

Skills gratuitas, em português, para Claude, ChatGPT, Gemini e agentes de código.
Feitas para os golpes do Brasil: Pix, boleto, falso parente, falsa central, voz clonada e tarefa paga.

[![CI](https://github.com/luclopes/e-golpe/actions/workflows/ci.yml/badge.svg)](https://github.com/luclopes/e-golpe/actions/workflows/ci.yml)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)
![Sem dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-blue)

[English](README.en.md) · [Instalar](#instalar-em-1-minuto) · [Como funciona](#como-funciona) · [Contribuir](CONTRIBUTING.md)

<img src="docs/demo.gif" alt="O analisador lendo uma falsa central do banco e um Pix de loja que cai em pessoa física; depois o Claude responde que é golpe e diz o que fazer" width="860">

</div>

## O que ele faz

Você recebe "Oi mãe, mudei de número, faz um Pix pra mim?" ou um Pix copia e cola de uma "loja oficial".
Cola na IA e pergunta **"é golpe?"**. Ela responde em 4 linhas:

> **Veredito:** Tem sinais fortes de golpe. Não pague.
> **Por quê:** a mensagem diz ser da "Loja Oficial TechMais", mas o Pix vai para **MARIA F SOUZA**, uma pessoa física…
> **O que fazer agora:** não pague; se já pagou, ligue para o banco e peça o MED do Pix.
> **Como confirmar:** abra o site da loja digitando o endereço à mão…

*(Resposta real do Claude com a skill, sem edição: [docs/exemplo-real.md](docs/exemplo-real.md).)*

| Ele confere | Como |
|---|---|
| **Pix copia e cola** | Lê o código e mostra **quem recebe**, a cidade, o valor e o tipo da chave. Confere o CRC: código adulterado não passa. |
| **Boleto** | Confere os dígitos (bancário e conta de consumo), mostra o **banco**, o valor e o vencimento, já com a regra nova do fator de 2025. |
| **Link** | Sem abrir: acha o **site de verdade**, marca de banco dentro de outro domínio, encurtador, `.top`/`.xyz`, IP, letras disfarçadas. |
| **A mensagem** | 11 tipos de sinal: número novo, pedido de código, pressa, segredo, taxa para liberar, tarefa paga, falsa central, aplicativo de acesso remoto… |
| **Voz clonada** | A skill `palavra-de-seguranca` monta com a família a palavra que derruba o golpe do áudio com a voz do filho. |

**Nada é aberto nem enviado.** O analisador roda no seu computador, só com o Python, sem internet.
E ele nunca diz "é seguro": golpe novo não está em lista nenhuma.

## Instalar em 1 minuto

**Claude Code** (2 comandos dentro do Claude Code):
```
/plugin marketplace add luclopes/e-golpe
/plugin install e-golpe@e-golpe
```

**Qualquer agente** (Claude Code, Codex, Cursor, OpenCode e outros, pelo [skills](https://github.com/vercel-labs/skills)):
```bash
npx skills add luclopes/e-golpe
```

**Claude.ai** (no navegador ou no app, plano pago com "Criar e editar arquivos" ligado): baixe
`e-golpe.zip` e `palavra-de-seguranca.zip` na [página de versões](https://github.com/luclopes/e-golpe/releases)
e envie em **Customize → Skills → + → Upload a skill** (na tela nova do Claude, o caminho é **Plugins → Add → Upload**;
os nomes dos menus mudam com a versão).

**ChatGPT, Gemini, Meta AI ou qualquer chat** (sem instalar nada): abra
[`prompt/para-chatgpt-e-gemini.md`](prompt/para-chatgpt-e-gemini.md), copie tudo, cole numa conversa nova e
depois cole a mensagem suspeita.

**Só o analisador, no terminal** (Python 3.10+, nada a instalar):
```bash
git clone https://github.com/luclopes/e-golpe && cd e-golpe
python skills/e-golpe/scripts/analisar.py "Oi mãe, mudei de número, faz um pix pra mim urgente"
```

## Como usar

Depois de instalar, é só conversar:

- "Recebi isso, é golpe? *(cola a mensagem)*"
- "Posso pagar esse Pix? *(cola o copia e cola)*"
- "Esse link do banco é verdadeiro? *(cola o link)*"
- "Minha mãe recebeu um áudio com a minha voz pedindo dinheiro."
- "Quero criar uma palavra de segurança com a minha família."

No terminal, o analisador aceita o texto, um arquivo (`-a mensagem.txt`) ou a entrada padrão, e tem saída
em JSON (`--json`) para usar em outro programa ou robô.

## Como funciona

```
skills/
  e-golpe/
    SKILL.md                  o método: regras, como analisar, formato da resposta
    references/               os 12 golpes mais comuns e o que fazer se já caiu
    scripts/analisar.py       o analisador (Pix, boleto, link e sinais), só biblioteca padrão
  palavra-de-seguranca/
    SKILL.md                  o passo a passo e o cartão da família
prompt/para-chatgpt-e-gemini.md  gerado das skills, para qualquer chat
```

A skill manda a IA rodar o analisador quando ela pode executar código (Claude Code, Claude.ai) e fazer as
mesmas conferências à mão quando não pode (ChatGPT, Gemini). O teste que mais pega golpe é simples e a IA
faz bem: **comparar quem pede o dinheiro com quem recebe**.

## Limites (leia)

- É uma ajuda para pensar, não uma garantia. "Não achei sinais" **não** quer dizer "é seguro".
- Dígito certo de boleto não prova nada: o boleto falso é emitido num banco de verdade, na conta do golpista.
- A lista de bancos e de marcas cobre os mais comuns. Banco fora da lista não é sinal de golpe.
- Não mande senha, código ou foto de documento para nenhuma IA.

## Contribuir

Golpe novo aparece toda semana. Viu um que a skill não reconhece? Abra uma
[issue "Golpe novo"](https://github.com/luclopes/e-golpe/issues/new?template=golpe-novo.yml) **com os dados
trocados por inventados**. Código e texto: veja o [CONTRIBUTING](CONTRIBUTING.md).

```bash
python -m unittest discover -s tests   # 48 testes, sem dependências
python tools/lint_skills.py            # as skills dentro da especificação aberta
python tools/build.py                  # gera os zips e o prompt
```

## Licença

[MIT](LICENSE). Use, copie e adapte, inclusive em produto pago. Se ajudar alguém a não cair, dê uma ⭐ para
mais gente achar.

Feito por [Lucas Lopes](https://github.com/luclopes), que ensina IA para quem não é da área.
