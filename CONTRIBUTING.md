# Como contribuir

Obrigado! Este projeto vive de golpe novo reportado por gente que viu um de perto.

## A regra número 1: nada de dado real

Antes de colar qualquer mensagem numa issue, num exemplo ou num teste, **troque tudo por inventado**:
nome, telefone, chave Pix, CPF, CNPJ, linha do boleto, endereço do site. Use `exemplo.com.br`,
`+5511900000000` e nomes como "MARIA F SOUZA". Issue com dado real de vítima ou de golpista é editada
ou fechada.

## Reportar um golpe que a skill não reconhece

Abra uma issue com o modelo **Golpe novo**. Conte como chegou, o texto (com dados trocados) e o que a IA
respondeu.

## Mudar código ou texto

1. Faça um fork e crie um ramo.
2. Cada sinal novo em `skills/e-golpe/scripts/sinais.py` precisa de:
   - um teste que **pega** o golpe;
   - a frase normal parecida que **não** pode disparar (veja `TestSemAlarmeFalso`).
3. Golpe novo no catálogo vai em `skills/e-golpe/references/golpes-comuns.md`, no mesmo formato:
   como chega, sinais, teste que desmonta.
4. Mudou uma skill? Rode `python tools/build.py`: o prompt para ChatGPT/Gemini é gerado dela, e o CI
   recusa prompt desatualizado.
5. Antes do pull request:

   ```bash
   python -m unittest discover -s tests
   python tools/lint_skills.py
   python tools/build.py --check
   ```

## Estilo

- Texto para leigo: frases curtas, sem jargão, sem sermão.
- O analisador só usa a biblioteca padrão do Python 3.10+. Sem dependência nova.
- Nunca escreva "é seguro" em saída nenhuma.

## Conduta

Seja gentil. Quem chega aqui muitas vezes acabou de perder dinheiro.
