<div align="center">

# É golpe? ("Is it a scam?")

**Paste the suspicious message. Before you pay, the AI checks the Pix code, the boleto and the link, and tells you what to do.**

Free agent skills for Claude, ChatGPT, Gemini and coding agents. Built for Brazil's most common scams
(Pix instant payments, boletos, the "new number" fake relative, fake bank call centers, AI voice clones,
paid-task scams), with general scam signs that work anywhere.

[![CI](https://github.com/luclopes/e-golpe/actions/workflows/ci.yml/badge.svg)](https://github.com/luclopes/e-golpe/actions/workflows/ci.yml)
[![MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![No dependencies](https://img.shields.io/badge/dependencies-none-blue)

[Português](README.md) · [Install](#install) · [How it works](#how-it-works)

<img src="docs/demo.gif" alt="The analyzer reading a fake bank alert and a store Pix code that pays a private person; then Claude says it is a scam and what to do" width="860">

</div>

## Why

Scams in Brazil moved to WhatsApp and Pix: money leaves in seconds and rarely comes back. Most victims
are not careless; they are rushed. This project gives everyday people (and the family member who always
gets asked "is this real?") a 10-second check that runs inside the AI they already use.

## What it checks

| Check | How |
|---|---|
| **Pix "copia e cola"** (BR Code / EMV) | Decodes it and shows **who actually receives the money**, city, amount and key type. Verifies the CRC16, so a tampered code fails. |
| **Boleto** (Brazilian bank slip) | Validates check digits (bank and utility formats), shows the **bank**, amount and due date, including the 2025 due-date-factor reset. |
| **Links** | Without opening them: the **real registered domain**, bank names inside someone else's domain, URL shorteners, cheap TLDs, raw IPs, punycode, `@` tricks. |
| **Message text** | 11 signal types: "new number", asking for a code, urgency, secrecy, release fee, paid tasks, fake call center, remote-access apps… |
| **Voice clones** | The `palavra-de-seguranca` skill walks a family through setting up a safe word. |

**Nothing is opened or sent anywhere.** The analyzer is Python standard library only, offline.
It never says "this is safe": new scams aren't on any list.

## Install

**Claude Code:**
```
/plugin marketplace add luclopes/e-golpe
/plugin install e-golpe@e-golpe
```

**Any agent** (Claude Code, Codex, Cursor, OpenCode and more, via [skills](https://github.com/vercel-labs/skills)):
```bash
npx skills add luclopes/e-golpe
```

**Claude.ai:** download the zips from [Releases](https://github.com/luclopes/e-golpe/releases) and upload them
under Customize → Skills (or Plugins → Add → Upload in the newer layout).

**ChatGPT, Gemini or any chat:** copy [`prompt/para-chatgpt-e-gemini.md`](prompt/para-chatgpt-e-gemini.md)
into a new conversation, then paste the suspicious message.

**Just the analyzer:**
```bash
git clone https://github.com/luclopes/e-golpe && cd e-golpe
python skills/e-golpe/scripts/analisar.py --json "Oi mãe, mudei de número, faz um pix pra mim urgente"
```

## How it works

The skill tells the model to run the analyzer when it can execute code, and to do the same checks by
reading when it can't. The single most effective test is one models do well: **compare who is asking for
the money with who receives it.** Answers follow a fixed 4-line format: verdict, why (with evidence from
the message), what to do now, how to confirm through another channel.

The skill text is in Brazilian Portuguese (its users are), and the model answers in the user's language.
Contributions adapting the scam catalog to other countries are welcome.

## Limits

A thinking aid, not a guarantee. A valid boleto checksum proves nothing: scammers issue real boletos from
their own accounts. Never send passwords, codes or ID photos to any AI.

## Development

```bash
python -m unittest discover -s tests
python tools/lint_skills.py    # checks skills against the open Agent Skills spec
python tools/build.py          # builds the Claude.ai zips and the copy-paste prompt
```

MIT licensed. If it keeps someone from getting scammed, a ⭐ helps others find it.
