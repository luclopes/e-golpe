"""Códigos de compensação (COMPE) dos bancos mais comuns no boleto.

A lista completa e oficial está no Banco Central ("Participantes do STR"). Aqui ficam só os mais vistos;
código fora da lista aparece como "banco não listado aqui", o que não é sinal de golpe por si só.
"""

BANCOS = {
    "001": "Banco do Brasil",
    "004": "Banco do Nordeste",
    "021": "Banestes",
    "033": "Santander",
    "037": "Banpará",
    "041": "Banrisul",
    "047": "Banese",
    "070": "BRB",
    "077": "Inter",
    "104": "Caixa Econômica Federal",
    "136": "Unicred",
    "197": "Stone",
    "208": "BTG Pactual",
    "212": "Banco Original",
    "237": "Bradesco",
    "260": "Nu Pagamentos (Nubank)",
    "290": "PagSeguro (PagBank)",
    "323": "Mercado Pago",
    "336": "C6 Bank",
    "341": "Itaú",
    "380": "PicPay",
    "389": "Banco Mercantil",
    "403": "Cora",
    "422": "Safra",
    "655": "Banco Votorantim",
    "748": "Sicredi",
    "756": "Sicoob",
}


def nome_do_banco(codigo: str) -> str:
    return BANCOS.get(codigo, "banco não listado aqui")
