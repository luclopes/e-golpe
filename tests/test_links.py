import unittest

from _caminho import EXEMPLOS  # noqa: F401
from links import achar_links, analisar_link, dominio_registrado


class TestDominio(unittest.TestCase):
    def test_sufixo_brasileiro(self):
        self.assertEqual(dominio_registrado("www.itau.com.br"), "itau.com.br")
        self.assertEqual(dominio_registrado("servicos.receita.fazenda.gov.br"), "fazenda.gov.br")
        self.assertEqual(dominio_registrado("a.b.exemplo.top"), "exemplo.top")


class TestSinais(unittest.TestCase):
    def test_site_oficial_nao_acusa_imitacao(self):
        for url in ("https://www.itau.com.br/cartoes", "https://www.gov.br/receitafederal", "https://www.correios.com.br"):
            link = analisar_link(url)
            self.assertFalse(any("oficial" in s for s in link.sinais), (url, link.sinais))

    def test_marca_dentro_de_outro_site(self):
        link = analisar_link("https://bradesco-seguranca.atualiza-cadastro.top/cliente")
        self.assertEqual(link.dominio, "atualiza-cadastro.top")
        self.assertTrue(any("bradesco" in s for s in link.sinais))
        self.assertTrue(any(".top" in s for s in link.sinais))

    def test_marca_antes_do_dominio_oficial_falso(self):
        link = analisar_link("http://www.itau.com.br.regulariza-conta.online")
        self.assertTrue(any("itau" in s for s in link.sinais))
        self.assertTrue(any("https" in s for s in link.sinais))

    def test_palavra_comum_nao_e_marca(self):
        # "receitas" e "internet" não podem disparar "receita" ou "inter".
        for url in ("https://www.receitasdebolo.com.br", "https://www.internetrapida.com.br"):
            self.assertFalse(any("oficial" in s for s in analisar_link(url).sinais), url)

    def test_encurtador_ip_punycode_arroba(self):
        self.assertTrue(any("encurtado" in s for s in analisar_link("bit.ly/abc").sinais))
        self.assertTrue(any("IP" in s for s in analisar_link("http://203.0.113.10/login").sinais))
        self.assertTrue(any("punycode" in s for s in analisar_link("https://xn--ita-xxx.com/").sinais))
        self.assertTrue(any("@" in s for s in analisar_link("https://www.nubank.com.br@exemplo.top/").sinais))


class TestAcharLinks(unittest.TestCase):
    def test_email_nao_vira_link(self):
        self.assertEqual(achar_links("escreva para fulano@exemplo.com.br hoje"), [])

    def test_acha_link_sem_http(self):
        self.assertEqual(achar_links("acesse bit.ly/vaga-tarefas-hoje agora"), ["bit.ly/vaga-tarefas-hoje"])

    def test_pontuacao_no_fim(self):
        self.assertEqual(achar_links("Veja: https://exemplo.com.br/a."), ["https://exemplo.com.br/a"])


if __name__ == "__main__":
    unittest.main()
