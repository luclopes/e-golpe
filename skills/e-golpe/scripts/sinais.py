"""Frases que aparecem nos golpes mais comuns no Brasil.

Cada sinal tem um nome curto e uma explicação para leigo. Um sinal sozinho não prova golpe: o banco de
verdade também fala em "segurança". O que pesa é a soma, principalmente pressa + dinheiro + segredo.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Sinal:
    nome: str
    explicacao: str
    peso: int  # 1 = fraco, 2 = médio, 3 = forte


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


# (sinal, padrões em minúsculas e sem acento)
REGRAS: list[tuple[Sinal, list[str]]] = [
    (
        Sinal("número novo", "diz que trocou de número: é o começo do golpe do falso parente", 3),
        [r"\b(mudei|troquei) (de |o )?(numero|celular|zap|whats)", r"\b(meu|esse e o meu|este e o meu) (numero )?novo\b", r"\bnumero novo\b", r"\bsalva (esse|este|meu) numero\b"],
    ),
    (
        Sinal("pede código", "pede código, token ou senha: banco e loja nunca pedem isso por mensagem", 3),
        [r"\b(codigo|cod)\b.{0,40}\b(sms|chegou|recebeu|enviado|verificacao|6 digitos|seis digitos)", r"\b(me (passa|manda|envia)|informe|digite|confirme) (o |a |seu |sua )?(codigo|token|senha)", r"\bsenha\b.{0,30}\b(cartao|banco|app)"],
    ),
    (
        Sinal("pressa", "cria pressa para você não pensar nem confirmar", 2),
        [r"\burgente\b", r"\bultim[ao]s? (horas|chance|dia)\b", r"\bate hoje\b", r"\bem ate \d+ ?(min|minutos|horas)\b", r"\bimediatamente\b", r"\bagora mesmo\b", r"\bexpira\b"],
    ),
    (
        Sinal("ameaça de bloqueio", "ameaça bloquear conta, CPF ou cartão para assustar", 2),
        [r"\b(conta|cpf|cartao|beneficio|whatsapp|chave pix)\b.{0,30}\b(bloquead|suspens|cancelad|irregular|desativad)", r"\b(sera|vai ser) (bloquead|suspens|cancelad)"],
    ),
    (
        Sinal("pede dinheiro", "pede Pix, transferência ou pagamento", 2),
        [r"\b(faz|faca|fazer|manda|mandar|me empresta|transfere|transferir|paga|pagar) (um |uma |o |a )?(pix|transferencia|deposito|boleto)\b", r"\bpix\b.{0,40}\b(pra mim|para mim|urgente|hoje|agora)", r"\bme empresta\b"],
    ),
    (
        Sinal("segredo", "pede segredo: golpista não quer que você confirme com ninguém", 3),
        [r"\bnao (conta|fala|comenta|mostra) (nada )?(pra|pro|para|com|ao|a) (ninguem|o pai|a mae|seu|sua|meu|minha|pai|mae|vo|vovo|ninguem)", r"\bnao (conta|fala) (pra|para) ninguem\b", r"\bentre nos\b", r"\bsegredo\b", r"\bnao (liga|ligue) (pra|para)\b"],
    ),
    (
        Sinal("prêmio ou dinheiro fácil", "promete prêmio, sorteio, restituição ou dinheiro a receber", 2),
        [r"\b(voce )?(ganhou|foi sorteado|foi selecionad|contemplad)", r"\b(resgat|sacar?|receber) (seu|o) (premio|valor|dinheiro|saldo|beneficio)", r"\bvalores a receber\b", r"\brestituicao\b"],
    ),
    (
        Sinal("tarefa paga", "paga para curtir, avaliar ou assistir: é o golpe da tarefa, que depois pede depósito", 3),
        [r"\b(curtir|avaliar|assistir|seguir) (videos?|produtos?|perfis?)\b.{0,60}\b(ganh|pag|receb|r\$)", r"\brenda extra\b.{0,60}\b(celular|casa|tarefa)", r"\btarefas? (simples|diarias|pagas)\b"],
    ),
    (
        Sinal("falsa central", "fala em nome da central do banco ou de 'compra não reconhecida'", 2),
        [r"\bcentral (de )?(seguranca|atendimento|antifraude)\b", r"\bcompra (nao reconhecida|suspeita)\b", r"\b(setor|departamento) de (seguranca|fraude)\b", r"\bnosso (gerente|tecnico) (vai|ira) (te )?(ligar|buscar)"],
    ),
    (
        Sinal("taxa para liberar", "pede uma taxa para liberar entrega, empréstimo ou prêmio", 3),
        [r"\btaxa\b.{0,40}\b(liberar|liberacao|entrega|desembaraco|alfandega|emprestimo|saque|premio)", r"\b(pague|pagar|pagamento) (a |da )?taxa\b"],
    ),
    (
        Sinal("baixar aplicativo", "pede para instalar aplicativo ou dar acesso à tela: é como eles entram no seu celular", 3),
        [r"\b(baixe|baixa|instale|instala) (o |este |esse )?(app|aplicativo|apk)\b", r"\b(anydesk|teamviewer|rustdesk|\.apk)\b", r"\bcompartilh(e|ar) (a )?tela\b"],
    ),
]

_COMPILADAS = [(s, [re.compile(p) for p in ps]) for s, ps in REGRAS]


def achar_sinais(texto: str) -> list[Sinal]:
    t = _sem_acento(texto)
    return [s for s, padroes in _COMPILADAS if any(p.search(t) for p in padroes)]


def nivel(pontos: int) -> str:
    if pontos >= 5:
        return "ALTO"
    if pontos >= 2:
        return "MÉDIO"
    if pontos >= 1:
        return "BAIXO"
    return "SEM SINAIS CONHECIDOS"
