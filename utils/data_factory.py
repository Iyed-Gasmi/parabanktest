"""
Génération des jeux de données de test.

La base de données du site public ParaBank est partagée par tous ses visiteurs :
chaque exécution crée donc un client avec un nom d'utilisateur UNIQUE, pour que
les tests restent indépendants les uns des autres et rejouables à volonté.
Toutes les données sont fictives.
"""
import random
import string
import time

import config

# Le schéma de la base ParaBank limite le nom d'utilisateur à 20 caractères
# (colonne username VARCHAR(20)) : c'est la valeur limite testée dans TC-REG-05.
LONGUEUR_MAX_USERNAME = 20


def nom_utilisateur_unique(prefixe: str = "qa", longueur: int = None) -> str:
    """Retourne un nom d'utilisateur unique, ex. 'qa1207153012345'.

    :param longueur: si précisée, le nom est complété/tronqué à cette longueur
                     exacte (utile pour les tests aux valeurs limites).
    """
    base = prefixe + str(int(time.time() * 1000))[-9:] + f"{random.randint(0, 999):03d}"
    if longueur is None:
        return base
    if len(base) < longueur:
        base += "".join(random.choices(string.digits, k=longueur - len(base)))
    return base[:longueur]


def nouveau_client(longueur_username: int = None) -> dict:
    """Retourne un dictionnaire de données valides pour le formulaire d'inscription."""
    return {
        "first_name": "Amine",
        "last_name": "Testeur",
        "street": "12 Rue du Lac Leman",
        "city": "Tunis",
        "state": "TN",
        "zip_code": "1053",
        "phone": "71000000",
        "ssn": "123-45-6789",
        "username": nom_utilisateur_unique(longueur=longueur_username),
        "password": config.MOT_DE_PASSE_TEST,
        "confirm": config.MOT_DE_PASSE_TEST,
    }
