"""
=============================================================================
 Script 2/4 - Fonctionnalité F2 : CONNEXION / DÉCONNEXION (index.htm, logout.htm)
 Responsable : Hakim Louleb
=============================================================================
Cas de test automatisés (identiques aux cas de test manuels) :
  TC-LOG-01  Connexion avec des identifiants valides
  TC-LOG-02  Connexion avec un mot de passe incorrect
  TC-LOG-03  Connexion avec des champs vides
  TC-LOG-04  Déconnexion (Log Out)
  TC-LOG-05  Accès direct à une page protégée après déconnexion

Exécution :
  python tests/test_02_connexion.py              (depuis la racine du projet)
  pytest tests/test_02_connexion.py -v           (équivalent)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # racine du projet

import pytest  # noqa: E402

from pages.login_page import LoginPage  # noqa: E402
from pages.overview_page import AccountsOverviewPage  # noqa: E402

FONCTIONNALITE = "F2 - Connexion / Déconnexion"
RESPONSABLE = "Hakim Louleb"
pytestmark = pytest.mark.connexion


@pytest.fixture
def compte_existant(driver, client_inscrit):
    """Précondition : un client existe (créé par inscription) et il est déconnecté."""
    LoginPage(driver).se_deconnecter()
    return client_inscrit


@pytest.mark.cas_de_test("TC-LOG-01", "Connexion avec des identifiants valides")
def test_tc_log_01_connexion_valide(driver, compte_existant):
    page = LoginPage(driver).ouvrir()
    page.se_connecter(compte_existant["username"], compte_existant["password"])

    assert "overview.htm" in page.url_courante(), \
        f"Redirection attendue vers overview.htm, URL obtenue : {page.url_courante()}"
    assert page.titre_contenu() == AccountsOverviewPage.TITRE, \
        f"Titre attendu 'Accounts Overview', obtenu '{page.titre_contenu()}'"
    assert page.est_connecte(), "Le lien 'Log Out' doit être visible"
    assert page.texte_bienvenue() == \
        f"Welcome {compte_existant['first_name']} {compte_existant['last_name']}"


@pytest.mark.cas_de_test("TC-LOG-02", "Connexion avec un mot de passe incorrect")
def test_tc_log_02_mot_de_passe_incorrect(driver, compte_existant):
    page = LoginPage(driver).ouvrir()
    page.se_connecter(compte_existant["username"], "MauvaisMotDePasse1")

    assert page.titre_contenu() == "Error!", f"Titre obtenu : '{page.titre_contenu()}'"
    assert "The username and password could not be verified." in page.messages_erreur(), \
        f"Message d'erreur obtenu : {page.messages_erreur()}"
    assert not page.est_connecte(), "Aucune session ne doit être ouverte"


@pytest.mark.cas_de_test("TC-LOG-03", "Connexion avec des champs vides")
def test_tc_log_03_champs_vides(driver):
    page = LoginPage(driver).ouvrir()
    page.se_connecter("", "")

    assert "Please enter a username and password." in page.messages_erreur(), \
        f"Message d'erreur obtenu : {page.messages_erreur()}"
    assert not page.est_connecte(), "Aucune session ne doit être ouverte"


@pytest.mark.cas_de_test("TC-LOG-04", "Déconnexion (Log Out)")
def test_tc_log_04_deconnexion(driver, compte_existant):
    page = LoginPage(driver).ouvrir()
    page.se_connecter(compte_existant["username"], compte_existant["password"])
    assert page.est_connecte(), "Précondition non remplie : la connexion a échoué"

    page.se_deconnecter()

    assert not page.est_connecte(), "Le lien 'Log Out' ne doit plus être affiché"
    assert page.formulaire_connexion_visible(), "Le formulaire 'Customer Login' doit réapparaître"
    assert page.titre_panneau_gauche() == "Customer Login"
    assert "index.htm" in page.url_courante(), f"URL obtenue : {page.url_courante()}"


@pytest.mark.cas_de_test("TC-LOG-05", "Accès direct à une page protégée après déconnexion")
def test_tc_log_05_page_protegee_apres_deconnexion(driver, compte_existant):
    # compte_existant : le client vient de se déconnecter (session terminée).
    page = AccountsOverviewPage(driver).ouvrir()   # saisie directe de l'URL overview.htm

    # Sécurité : aucune donnée de compte ne doit être affichée.
    assert page.titre_contenu() != AccountsOverviewPage.TITRE, \
        "Les comptes sont accessibles sans être connecté !"
    assert not page.est_connecte()
    # Comportement attendu : invitation à se connecter, sans erreur technique.
    erreurs = page.messages_erreur()
    assert not any("internal error" in e.lower() for e in erreurs), \
        f"Erreur technique affichée au lieu d'une invitation à se connecter : {erreurs}"
    assert any("must be logged in" in e.lower() for e in erreurs), \
        f"Message attendu : 'You must be logged in to use this feature.' ; obtenu : {erreurs}"


if __name__ == "__main__":
    import os
    racine = Path(__file__).resolve().parents[1]
    os.chdir(racine)
    sys.exit(pytest.main([__file__, "--html=resultats/rapport_connexion.html",
                          "--self-contained-html", *sys.argv[1:]]))
