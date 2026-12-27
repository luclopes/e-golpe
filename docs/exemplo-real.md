# Uma execução real

Sem edição de conteúdo. Serve para mostrar o formato da resposta e o que a skill acrescenta ao analisador.

- **Quando:** 27/12/2026.
- **Onde:** Claude Code 2.1, modelo Sonnet, numa pasta vazia com a skill em `.claude/skills/e-golpe`,
  rodado em modo não interativo (`claude -p`).
- **Pergunta:** "Recebi isso no WhatsApp, é golpe? Posso pagar?" + o texto de
  [`exemplos/pix-da-loja.txt`](../exemplos/pix-da-loja.txt) (dados inventados).

O analisador sozinho dá nível **MÉDIO** (só acha "pressa" e mostra o recebedor). Quem liga os pontos, a
"Loja Oficial" que recebe numa conta de pessoa física, é o modelo seguindo a skill:

---

**Veredito:** Tem sinais fortes de golpe. Não pague.

**Por quê:**
- **Quem recebe não é a loja.** A mensagem diz ser da "Loja Oficial TechMais", mas o Pix vai para **MARIA F SOUZA**, uma pessoa física. Loja de verdade cobra em nome de uma empresa (CNPJ).
- **A chave Pix é um celular** (+55 11 9000…), não um CNPJ. Isso é comum em golpe de conta de laranja.
- **Tem pressa e você não pediu nada:** "promoção só até hoje" e nenhum site, nota ou número de pedido real. Quem costuma mandar assim é golpista.
- **Cobrança por WhatsApp com Pix copia e cola** é o jeito mais usado em golpes de falsa loja. Loja séria cobra dentro do site, pelo checkout.

**O que fazer agora:**
1. Não pague e não responda a esse contato.
2. Se você não fez nenhum pedido de celular, ignore. Bloqueie e denuncie o número no WhatsApp.
3. Se já pagou, ligue agora para o seu banco, pelo número do cartão ou do app, e peça o **MED do Pix**. Esse pedido tem prazo, então não espere.

**Como confirmar:** se você realmente fez um pedido, abra o site da loja digitando o endereço à mão. Veja o pedido na sua conta lá ou ligue para o telefone que está no site, nunca o da mensagem. Se o pedido não existir lá, é golpe.

Só li o texto. Não abri nada nem testei o Pix.

---

O texto bruto está em [`resposta-real-claude.txt`](resposta-real-claude.txt); é o mesmo que aparece no fim
do GIF do README.

Respostas de modelo variam de uma execução para outra. O formato (veredito, por quê, o que fazer, como
confirmar) é o que a skill fixa.
