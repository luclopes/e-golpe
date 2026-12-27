import unittest
from datetime import date

from _caminho import EXEMPLOS  # noqa: F401
from boleto import (
    achar_boletos,
    ler_boleto,
    modulo10,
    modulo11_bancario,
    modulo11_convenio,
    montar_linha_bancaria,
    vencimento,
)

HOJE = date(2026, 12, 27)


def _mod10_conferencia(numeros: str) -> int:
    """Outra forma de escrever o módulo 10, para o teste não depender só da implementação testada."""
    total = 0
    for i, d in enumerate(reversed(numeros)):
        p = int(d) * (2 if i % 2 == 0 else 1)
        total += sum(int(c) for c in str(p))
    return 0 if total % 10 == 0 else 10 - total % 10


class TestModulos(unittest.TestCase):
    def test_modulo10_feito_a_mao(self):
        # 0019 0500 9 -> soma 25 (calculada à mão) -> DV 5
        self.assertEqual(modulo10("001905009"), 5)

    def test_modulo10_bate_com_a_conferencia(self):
        for n in ("123456789", "0000000000", "9999999999", "2379123450", "341917900"):
            self.assertEqual(modulo10(n), _mod10_conferencia(n), n)

    def test_modulo11_regras_do_dv(self):
        # O DV geral do boleto nunca é 0: restos que dariam 0, 10 ou 11 viram 1.
        for n in ("0" * 43, "1" * 43, "2379" + "1" * 39):
            self.assertIn(modulo11_bancario(n), range(1, 10))
        # "1" na última posição tem peso 2: soma 2, resto 2, DV 9. "01" no fim (peso 3): soma 3, DV 8.
        self.assertEqual(modulo11_bancario("0" * 42 + "1"), 9)
        self.assertEqual(modulo11_bancario("0" * 41 + "10"), 8)
        # Soma 12 (resto 1) daria DV 10, que a regra troca por 1: "6" com peso 2 = 12.
        self.assertEqual(modulo11_bancario("0" * 42 + "6"), 1)

    def test_modulo11_convenio(self):
        self.assertIn(modulo11_convenio("8" * 11), range(0, 10))


class TestVencimento(unittest.TestCase):
    def test_base_nova_de_2025(self):
        self.assertEqual(vencimento(1000, HOJE), date(2025, 2, 22))
        self.assertEqual(vencimento(1001, HOJE), date(2025, 2, 23))

    def test_fator_antigo_continua_lido_perto_da_data_dele(self):
        self.assertEqual(vencimento(9999, date(2025, 2, 1)), date(2025, 2, 21))

    def test_sem_vencimento(self):
        self.assertIsNone(vencimento(0, HOJE))


class TestLerBoleto(unittest.TestCase):
    def setUp(self):
        fator = 1000 + (date(2027, 1, 10) - date(2025, 2, 22)).days
        self.linha = montar_linha_bancaria("237", fator, 34990, "1234500000000000123456780")

    def test_boleto_valido(self):
        b = ler_boleto(self.linha, HOJE)
        self.assertTrue(b.digitos_ok, b.problemas)
        self.assertEqual(b.banco_codigo, "237")
        self.assertEqual(b.banco_nome, "Bradesco")
        self.assertEqual(b.valor, "R$ 349,90")
        self.assertEqual(b.vencimento, date(2027, 1, 10))

    def test_cada_digito_trocado_e_pego(self):
        so = "".join(c for c in self.linha if c.isdigit())
        for pos in range(47):
            trocado = so[:pos] + str((int(so[pos]) + 1) % 10) + so[pos + 1 :]
            self.assertFalse(ler_boleto(trocado, HOJE).digitos_ok, f"troca na posição {pos} passou")

    def test_valor_alterado_no_exemplo(self):
        texto = (EXEMPLOS / "boleto-alterado.txt").read_text(encoding="utf-8")
        [linha] = achar_boletos(texto)
        b = ler_boleto(linha, HOJE)
        self.assertFalse(b.digitos_ok)
        self.assertTrue(any("geral" in p for p in b.problemas))

    def test_tamanho_errado(self):
        b = ler_boleto("1234", HOJE)
        self.assertEqual(b.tipo, "desconhecido")
        self.assertFalse(b.digitos_ok)

    def test_milhar_com_ponto(self):
        fator = 1000 + (date(2027, 1, 10) - date(2025, 2, 22)).days
        b = ler_boleto(montar_linha_bancaria("341", fator, 123456789, "0" * 25), HOJE)
        self.assertEqual(b.valor, "R$ 1.234.567,89")
        self.assertEqual(b.banco_nome, "Itaú")


class TestConvenio(unittest.TestCase):
    @staticmethod
    def _montar(segmento: str, ref: str, centavos: int, resto: str) -> str:
        calc = modulo10 if ref in "67" else modulo11_convenio
        sem_dv = f"8{segmento}{ref}{centavos:011d}{resto}"  # 43 dígitos
        assert len(sem_dv) == 43
        barras = sem_dv[:3] + str(calc(sem_dv)) + sem_dv[3:]
        return " ".join(barras[i : i + 11] + str(calc(barras[i : i + 11])) for i in range(0, 44, 11))

    def test_conta_de_luz_mod10(self):
        linha = self._montar("3", "6", 15873, "0" * 4 + "1" * 25)
        b = ler_boleto(linha, HOJE)
        self.assertTrue(b.digitos_ok, b.problemas)
        self.assertEqual(b.tipo, "conta/convênio")
        self.assertEqual(b.segmento, "energia elétrica e gás")
        self.assertEqual(b.valor, "R$ 158,73")

    def test_convenio_mod11(self):
        linha = self._montar("1", "8", 5000, "2" * 29)
        self.assertTrue(ler_boleto(linha, HOJE).digitos_ok)

    def test_convenio_alterado(self):
        linha = self._montar("2", "6", 9990, "3" * 29)
        so = "".join(c for c in linha if c.isdigit())
        trocado = so[:20] + str((int(so[20]) + 1) % 10) + so[21:]
        self.assertFalse(ler_boleto(trocado, HOJE).digitos_ok)


if __name__ == "__main__":
    unittest.main()
