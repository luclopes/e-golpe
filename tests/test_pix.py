import unittest

from _caminho import EXEMPLOS  # noqa: F401  (põe scripts/ no caminho)
from pix import achar_pix, crc16_ccitt, ler_pix, ler_tlv, mascarar_documento, montar_pix, tipo_da_chave


class TestCRC(unittest.TestCase):
    def test_vetor_padrao_do_crc16_ccitt_false(self):
        # Vetor de referência do CRC-16/CCITT-FALSE: "123456789" -> 0x29B1.
        self.assertEqual(crc16_ccitt("123456789"), "29B1")


class TestLerPix(unittest.TestCase):
    def setUp(self):
        self.codigo = montar_pix("+5511900000000", "MARIA F SOUZA", "SAO PAULO", "389.90", "PEDIDO123")

    def test_le_quem_recebe(self):
        p = ler_pix(self.codigo)
        self.assertTrue(p.crc_ok)
        self.assertEqual(p.recebedor, "MARIA F SOUZA")
        self.assertEqual(p.cidade, "SAO PAULO")
        self.assertEqual(p.valor, "389.90")
        self.assertEqual(p.tipo_chave, "celular")
        self.assertEqual(p.identificador, "PEDIDO123")
        self.assertFalse(p.dinamico)
        self.assertEqual(p.problemas, [])

    def test_codigo_alterado_derruba_o_crc(self):
        # Trocar o nome de quem recebe sem refazer o CRC é o que acontece num código adulterado.
        alterado = self.codigo.replace("MARIA F SOUZA", "LOJA OFICIAL ")
        p = ler_pix(alterado)
        self.assertFalse(p.crc_ok)
        self.assertTrue(any("CRC" in x for x in p.problemas))

    def test_codigo_cortado_nao_explode(self):
        p = ler_pix(self.codigo[:50])
        self.assertFalse(p.crc_ok)
        self.assertTrue(p.problemas)

    def test_texto_que_nao_e_pix(self):
        corpo = "000201" + "5204000053039865802BR5905TESTE6006CIDADE" + "6304"
        p = ler_pix(corpo + crc16_ccitt(corpo))
        self.assertTrue(p.crc_ok)
        self.assertTrue(any("br.gov.bcb.pix" in x for x in p.problemas))

    def test_pix_dinamico_com_url(self):
        def campo(i, v):
            return f"{i}{len(v):02d}{v}"

        conta = campo("00", "BR.GOV.BCB.PIX") + campo("25", "pix.exemplo.com.br/qr/v2/abc")
        corpo = campo("00", "01") + campo("01", "12") + campo("26", conta) + campo("52", "0000") + campo("53", "986")
        corpo += campo("58", "BR") + campo("59", "EMPRESA EXEMPLO LTDA") + campo("60", "CURITIBA") + campo("62", campo("05", "***")) + "6304"
        p = ler_pix(corpo + crc16_ccitt(corpo))
        self.assertTrue(p.crc_ok)
        self.assertTrue(p.dinamico)
        self.assertEqual(p.recebedor, "EMPRESA EXEMPLO LTDA")
        self.assertIsNone(p.chave)


class TestChave(unittest.TestCase):
    def test_tipos(self):
        self.assertEqual(tipo_da_chave("fulano@exemplo.com.br"), "e-mail")
        self.assertEqual(tipo_da_chave("12345678901"), "CPF")
        self.assertEqual(tipo_da_chave("12345678000199"), "CNPJ")
        self.assertEqual(tipo_da_chave("123e4567-e89b-12d3-a456-426614174000"), "chave aleatória")
        self.assertEqual(tipo_da_chave("+5548999990000"), "celular")

    def test_documento_sai_mascarado(self):
        self.assertEqual(mascarar_documento("12345678901", "CPF"), "123.***.***-01")
        self.assertNotIn("45678", mascarar_documento("12345678000199", "CNPJ"))


class TestAcharPix(unittest.TestCase):
    def test_acha_no_meio_do_texto(self):
        texto = (EXEMPLOS / "pix-da-loja.txt").read_text(encoding="utf-8")
        achados = achar_pix(texto)
        self.assertEqual(len(achados), 1)
        self.assertTrue(ler_pix(achados[0]).crc_ok)

    def test_tlv_quebrado(self):
        with self.assertRaises(ValueError):
            ler_tlv("0002")


if __name__ == "__main__":
    unittest.main()
