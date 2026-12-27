"""O que vai para o usuário: skills dentro da especificação, zip no formato do Claude.ai e prompt em dia."""
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from _caminho import RAIZ

sys.path.insert(0, str(RAIZ / "tools"))
import build  # noqa: E402
import lint_skills  # noqa: E402


class TestSkills(unittest.TestCase):
    def test_todas_dentro_da_especificacao(self):
        for pasta in lint_skills.pastas_de_skill():
            self.assertEqual(lint_skills.conferir(pasta), [], pasta.name)

    def test_o_verificador_pega_erro(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp) / "minha-skill"
            pasta.mkdir()
            (pasta / "SKILL.md").write_text("---\nname: Outro_Nome\ndescription: x\n---\nVeja `references/nada.md`.\n", encoding="utf-8")
            erros = lint_skills.conferir(pasta)
            self.assertEqual(len(erros), 3, erros)


class TestEntregaveis(unittest.TestCase):
    def test_prompt_em_dia(self):
        self.assertEqual((RAIZ / "prompt" / "para-chatgpt-e-gemini.md").read_text(encoding="utf-8"), build.montar_prompt())

    def test_prompt_tem_o_conhecimento_todo(self):
        texto = build.montar_prompt()
        for trecho in ("Regras que não se quebram", "Falso parente", "MED"):
            self.assertIn(trecho, texto)
        self.assertNotIn("name: e-golpe", texto)  # o cabeçalho da skill não vai para o chat

    def test_zip_tem_a_pasta_no_topo(self):
        with tempfile.TemporaryDirectory() as tmp:
            zips = build.montar_zips(Path(tmp))
            self.assertEqual({z.stem for z in zips}, {"e-golpe", "palavra-de-seguranca"})
            for z in zips:
                with zipfile.ZipFile(z) as arq:
                    nomes = arq.namelist()
                self.assertIn(f"{z.stem}/SKILL.md", nomes)
                self.assertTrue(all(n.startswith(z.stem + "/") for n in nomes))
                self.assertFalse(any("__pycache__" in n for n in nomes))

    def test_manifesto_do_plugin(self):
        plugin = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        loja = json.loads((RAIZ / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], loja["plugins"][0]["name"])

    def test_build_check_pelo_terminal(self):
        r = subprocess.run([sys.executable, str(RAIZ / "tools" / "build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
