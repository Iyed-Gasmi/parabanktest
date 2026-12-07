
import os
import sys
from pathlib import Path

import pytest

if __name__ == "__main__":
    racine = Path(__file__).resolve().parent
    os.chdir(racine)                      # les chemins relatifs partent de la racine
    arguments = [
        "tests",
        "--html=resultats/rapport_global.html",
        "--self-contained-html",
        "--captures-toutes",
        *sys.argv[1:],                    # options supplémentaires éventuelles
    ]
    sys.exit(pytest.main(arguments))
