"""Testes de ponta a ponta: os exemplos da pasta exemplos/ e o programa rodado como o usuário roda."""
import json
import subprocess
import sys
import unittest
from datetime import date

from _caminho import EXEMPLOS, SCRIPTS
from analisar import analisar
from sinais import achar_sinais

HOJE = date(2026, 12, 27)

# exemplo -> (nível esperado, sinais que têm de aparecer)
ESPERADO = {
    "falso-parente.txt": ("ALTO", {"número novo", "pede dinheiro", "segredo"}),
    "falsa-central.txt": ("ALTO", {"pede código", "falsa central", "ameaça de bloqueio"}),
    "pix-da-loja.txt": ("MÉDIO", {"pressa"}),
    "boleto-alterado.txt": ("MÉDIO", set()),
    "tarefa-paga.txt": ("MÉDIO", {"tarefa paga"}),
    "mensagem-normal.txt": ("SEM SINAIS CONHECIDOS", set()),
}


class TestExemplos(unittest.TestCase):
    def test_todos_os_exemplos_tem_expectativa(self):
        self.assertEqual({p.name for p in EXEMPLOS.glob("*.txt")}, set(ESPERADO))

    def test_nivel_e_sinais(self):
        for nome, (nivel, sinais) in ESPERADO.items():
            with self.subTest(nome):
                r = analisar((EXEMPLOS / nome).read_text(encoding="utf-8"), HOJE)
                self.assertEqual(r["nivel"], nivel)
                self.assertTrue(sinais <= {s["nome"] for s in r["sinais"]}, r["sinais"])

    def test_pix_mostra_quem_recebe(self):
        r = analisar((EXEMPLOS / "pix-da-loja.txt").read_text(encoding="utf-8"), HOJE)
        self.assertEqual(r["pix"][0]["recebedor"], "MARIA F SOUZA")


class TestSemAlarmeFalso(unittest.TestCase):
    def test_frases_do_dia_a_dia(self):
        normais = [
            "Bom dia! O almoço de domingo vai ser na casa da vó, leva a sobremesa.",
            "Seu pedido foi entregue. Obrigado por comprar com a gente.",
            "Amanhã eu passo aí para pegar a furadeira.",
            "Paguei a conta de luz pelo app, tudo certo.",
        ]
        for frase in normais:
            self.assertEqual(achar_sinais(frase), [], frase)


class TestLinhaDeComando(unittest.TestCase):
    def _rodar(self, *args, entrada=None):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "analisar.py"), *args],
            input=entrada,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )

    def test_texto_como_argumento(self):
        r = self._rodar("Oi mãe, mudei de número, faz um pix pra mim urgente")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Nível de alerta: ALTO", r.stdout)

    def test_entrada_padrao_e_json(self):
        r = self._rodar("--json", "--hoje", "2026-12-27", entrada=(EXEMPLOS / "falsa-central.txt").read_text(encoding="utf-8"))
        self.assertEqual(r.returncode, 0, r.stderr)
        dados = json.loads(r.stdout)
        self.assertEqual(dados["nivel"], "ALTO")
        self.assertEqual(dados["links"][0]["dominio"], "atualiza-cadastro.top")

    def test_arquivo(self):
        r = self._rodar("-a", str(EXEMPLOS / "boleto-alterado.txt"))
        self.assertIn("NÃO conferem", r.stdout)


if __name__ == "__main__":
    unittest.main()
