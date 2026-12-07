"""
Journalisation (logs) des tests.

Chaque action importante (ouverture de page, saisie, clic, vérification) est
tracée avec l'heure. Les messages sont :
  - affichés en direct dans le terminal (option log_cli de pytest.ini) ;
  - enregistrés dans resultats/logs/execution_<date>_<heure>.log.
Ce fichier constitue le "petit rapport d'exécution" demandé dans le projet.
"""
import logging
from datetime import datetime

import config

_FORMAT = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
_fichier_log = None


def _configurer_fichier():
    """Crée (une seule fois par exécution) le fichier de log horodaté."""
    global _fichier_log
    if _fichier_log is not None:
        return
    config.DOSSIER_LOGS.mkdir(parents=True, exist_ok=True)
    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    _fichier_log = config.DOSSIER_LOGS / f"execution_{horodatage}.log"
    gestionnaire = logging.FileHandler(_fichier_log, encoding="utf-8")
    gestionnaire.setFormatter(logging.Formatter(_FORMAT, datefmt="%Y-%m-%d %H:%M:%S"))
    gestionnaire.setLevel(logging.INFO)
    racine = logging.getLogger("parabank")
    racine.setLevel(logging.INFO)
    racine.addHandler(gestionnaire)


def get_logger(nom: str) -> logging.Logger:
    """Retourne un logger nommé 'parabank.<nom>' (ex. parabank.RegisterPage)."""
    _configurer_fichier()
    return logging.getLogger(f"parabank.{nom}")


def chemin_fichier_log():
    """Chemin du fichier de log de l'exécution en cours (ou None)."""
    return _fichier_log
