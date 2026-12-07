"""
Configuration centrale du projet de tests automatisés ParaBank.

Toutes les valeurs peuvent être surchargées par des variables d'environnement
(utile pour changer d'URL ou de navigateur sans modifier le code) ou par les
options de la ligne de commande définies dans conftest.py (--navigateur, --headless...).
"""
import os
from pathlib import Path

# --- Application sous test -------------------------------------------------
# URL de base du site ParaBank (avec le "/" final).
BASE_URL = os.getenv("PARABANK_URL", "https://parabank.parasoft.com/parabank/")

# --- Navigateur --------------------------------------------------------------
# Navigateur utilisé par défaut : "chrome", "firefox" ou "edge".
NAVIGATEUR = os.getenv("NAVIGATEUR", "chrome").lower()
# Mode sans interface graphique (1 = oui). Pratique pour une exécution rapide.
HEADLESS = os.getenv("HEADLESS", "0") == "1"
# Taille de la fenêtre (identique pour tous les membres => captures comparables).
TAILLE_FENETRE = (1366, 900)

# --- Délais (en secondes) ----------------------------------------------------
# Attente explicite maximale pour qu'un élément apparaisse (le site public est
# parfois lent : 20 s laisse une marge raisonnable).
ATTENTE_MAX = int(os.getenv("ATTENTE_MAX", "20"))
# Délai de chargement maximal d'une page.
CHARGEMENT_PAGE_MAX = 60
# Pause ajoutée après chaque action en mode démonstration (option --demo),
# pour que le jury puisse suivre l'exécution à l'écran pendant la soutenance.
PAUSE_DEMO = float(os.getenv("PAUSE_DEMO", "0"))

# --- Dossiers de sortie ------------------------------------------------------
RACINE_PROJET = Path(__file__).resolve().parent
DOSSIER_RESULTATS = RACINE_PROJET / "resultats"
DOSSIER_CAPTURES = DOSSIER_RESULTATS / "captures"
DOSSIER_LOGS = DOSSIER_RESULTATS / "logs"

# --- Données de test -----------------------------------------------------------
# Mot de passe des comptes de test créés par les scripts (fictif, 20 caractères max).
MOT_DE_PASSE_TEST = "Qa!ParaBank2026"
