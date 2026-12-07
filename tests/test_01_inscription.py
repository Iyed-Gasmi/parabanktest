"""
=============================================================================
 Script 1/4 - Fonctionnalité F1 : INSCRIPTION (register.htm)
 Responsable : Iyed Gasmi
=============================================================================
Cas de test automatisés (identiques aux cas de test manuels) :
  TC-REG-01  Inscription avec des données valides (username de 20 caractères)
  TC-REG-02  Soumission du formulaire vide
  TC-REG-03  Confirmation du mot de passe différente
  TC-REG-04  Nom d'utilisateur déjà existant
  TC-REG-05  Valeur limite : nom d'utilisateur de 21 caractères

Exécution :
  python tests/test_01_inscription.py            (depuis la racine du projet)
  pytest tests/test_01_inscription.py -v         (équivalent)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # racine du projet

import pytest  # noqa: E402

from pages.login_page import LoginPage  # noqa: E402
from pages.register_page import RegisterPage  # noqa: E402
from utils.data_factory import LONGUEUR_MAX_USERNAME, nouveau_client  # noqa: E402

FONCTIONNALITE = "F1 - Inscription"
RESPONSABLE = "Iyed Gasmi"
pytestmark = pytest.mark.inscription

# Messages d'erreur attendus pour chaque champ obligatoire (textes de l'application).
MESSAGES_CHAMPS_OBLIGATOIRES = {
    "first_name": "First name is required.",
    "last_name": "Last name is required.",
    "street": "Address is required.",
    "city": "City is required.",
    "state": "State is required.",
    "zip_code": "Zip Code is required.",
    "ssn": "Social Security Number is required.",
    "username": "Username is required.",
    "password": "Password is required.",
    "confirm": "Password confirmation is required.",
}


@pytest.mark.cas_de_test("TC-REG-01", "Inscription avec des données valides")
def test_tc_reg_01_inscription_valide(driver):
    # Données valides ; username de 20 caractères = valeur limite haute VALIDE.
    client = nouveau_client(longueur_username=LONGUEUR_MAX_USERNAME)
    page = RegisterPage(driver).inscrire(client)

    # Oracle 1 : page de bienvenue personnalisée
    assert page.titre_contenu() == f"Welcome {client['username']}", \
        f"Titre attendu 'Welcome {client['username']}', obtenu '{page.titre_contenu()}'"
    # Oracle 2 : message de confirmation de création du compte
    assert page.message_confirmation() == \
        "Your account was created successfully. You are now logged in.", \
        f"Message de confirmation inattendu : '{page.message_confirmation()}'"
    # Oracle 3 : le client est connecté automatiquement (menu 'Account Services')
    accueil = LoginPage(driver)
    assert accueil.est_connecte(), "Le lien 'Log Out' devrait être visible après l'inscription"
    assert accueil.texte_bienvenue() == f"Welcome {client['first_name']} {client['last_name']}"


@pytest.mark.cas_de_test("TC-REG-02", "Soumission du formulaire vide")
def test_tc_reg_02_formulaire_vide(driver):
    page = RegisterPage(driver).ouvrir()
    page.soumettre()

    obtenus = page.erreurs_affichees()
    differences = {champ: f"attendu '{attendu}' / obtenu '{obtenus.get(champ, '')}'"
                   for champ, attendu in MESSAGES_CHAMPS_OBLIGATOIRES.items()
                   if obtenus.get(champ) != attendu}
    assert not differences, f"Messages d'erreur manquants ou incorrects : {differences}"
    # Le téléphone est facultatif : aucun message ne doit apparaître pour ce champ.
    assert "phone" not in obtenus, "Le champ 'Phone #' (facultatif) ne doit pas être signalé"
    # Aucun compte créé : on reste sur le formulaire, sans être connecté.
    assert page.titre_contenu() == RegisterPage.TITRE_FORMULAIRE
    assert not page.est_connecte(), "Aucun client ne doit être connecté"


@pytest.mark.cas_de_test("TC-REG-03", "Confirmation du mot de passe différente")
def test_tc_reg_03_mots_de_passe_differents(driver):
    client = nouveau_client()
    client["confirm"] = client["password"] + "X"   # confirmation volontairement différente
    page = RegisterPage(driver).inscrire(client)

    assert page.erreur_champ("confirm") == "Passwords did not match.", \
        f"Message attendu 'Passwords did not match.', obtenu '{page.erreur_champ('confirm')}'"
    assert not page.est_connecte(), "L'inscription doit être refusée (aucun client connecté)"


@pytest.mark.cas_de_test("TC-REG-04", "Nom d'utilisateur déjà existant")
def test_tc_reg_04_username_existant(driver):
    # Précondition : un premier client est créé, puis déconnecté.
    premier = nouveau_client()
    assert RegisterPage(driver).inscrire(premier).est_inscrit(premier["username"]), \
        "Précondition non remplie : création du premier client impossible"
    LoginPage(driver).se_deconnecter()

    # Deuxième inscription avec le MÊME nom d'utilisateur.
    doublon = nouveau_client()
    doublon["username"] = premier["username"]
    page = RegisterPage(driver).inscrire(doublon)

    assert page.erreur_champ("username") == "This username already exists.", \
        f"Message attendu 'This username already exists.', obtenu '{page.erreur_champ('username')}'"
    assert not page.est_connecte(), "Le doublon ne doit pas être inscrit"


@pytest.mark.cas_de_test("TC-REG-05", "Valeur limite : nom d'utilisateur de 21 caractères")
def test_tc_reg_05_username_trop_long(driver):
    # 21 caractères = première valeur INVALIDE au-delà de la limite de 20 caractères.
    client = nouveau_client(longueur_username=LONGUEUR_MAX_USERNAME + 1)
    page = RegisterPage(driver).inscrire(client)

    assert not page.est_connecte(), \
        "Un nom d'utilisateur de 21 caractères a été accepté (aucun contrôle de longueur)"
    message = page.erreur_champ("username")
    mots_attendus = ("20", "length", "long", "characters", "caract")
    assert any(mot in message.lower() for mot in mots_attendus), \
        ("Le refus devrait expliquer la limite de 20 caractères ; "
         f"message obtenu : '{message or page.messages_erreur()}'")


if __name__ == "__main__":
    import os
    racine = Path(__file__).resolve().parents[1]
    os.chdir(racine)
    sys.exit(pytest.main([__file__, "--html=resultats/rapport_inscription.html",
                          "--self-contained-html", *sys.argv[1:]]))
