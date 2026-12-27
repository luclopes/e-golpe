"""Põe a pasta de scripts da skill no caminho de importação dos testes."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPTS = RAIZ / "skills" / "e-golpe" / "scripts"
EXEMPLOS = RAIZ / "exemplos"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
