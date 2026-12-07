"""
=============================================================================
 Script 3/4 - Fonctionnalité F3 : OUVERTURE DE COMPTE (openaccount.htm)
 Responsable : Achraf Louati
=============================================================================
Cas de test automatisés (identiques aux cas de test manuels) :
  TC-OPN-01  Affichage du formulaire (types de compte, dépôt minimum, comptes sources)
  TC-OPN-02  Ouverture d'un compte courant (CHECKING)
  TC-OPN-03  Ouverture d'un compte épargne (SAVINGS)
  TC-OPN-04  Dépôt minimum transféré depuis le compte source
  TC-OPN-05  Ouverture depuis un compte dont le solde est inférieur au dépôt minimum

Exécution :
  python tests/test_03_ouverture_compte.py       (depuis la racine du projet)
  pytest tests/test_03_ouverture_compte.py -v    (équivalent)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # racine du projet

import pytest  # noqa: E402

from pages.open_account_page import OpenAccountPage  # noqa: E402
from pages.overview_page import AccountActivityPage, AccountsOverviewPage  # noqa: E402

FONCTIONNALITE = "F3 - Ouverture de compte"
RESPONSABLE = "Achraf Louati"
pytestmark = pytest.mark.ouverture_compte


@pytest.fixture
def compte_principal(driver, client_inscrit):
    """Précondition : client connecté possédant son compte initial (créé à l'inscription)."""
    comptes = AccountsOverviewPage(driver).lire_soldes()
    assert len(comptes) == 1, f"Précondition non remplie : un nouveau client a {len(comptes)} compte(s)"
    return next(iter(comptes))          # numéro du compte principal


@pytest.mark.cas_de_test("TC-OPN-01", "Affichage du formulaire d'ouverture de compte")
def test_tc_opn_01_affichage_formulaire(driver, compte_principal):
    page = OpenAccountPage(driver).ouvrir()

    assert page.titre_contenu() == "Open New Account", f"Titre obtenu : '{page.titre_contenu()}'"
    assert page.types_disponibles() == ["CHECKING", "SAVINGS"], \
        f"Types proposés : {page.types_disponibles()} (attendu : CHECKING, SAVINGS)"
    assert page.depot_minimum() is not None and page.depot_minimum() > 0, \
        f"Le montant du dépôt minimum doit être annoncé : '{page.texte_depot_minimum()}'"
    assert compte_principal in page.comptes_sources(), \
        f"Le compte {compte_principal} doit figurer dans la liste des comptes sources"


@pytest.mark.cas_de_test("TC-OPN-02", "Ouverture d'un compte courant (CHECKING)")
def test_tc_opn_02_ouverture_checking(driver, compte_principal):
    page = OpenAccountPage(driver).ouvrir()
    issue = page.ouvrir_nouveau_compte("CHECKING", compte_principal)

    assert issue == "succes", f"Ouverture refusée ou sans réponse (issue : {issue})"
    assert page.titre_resultat() == "Account Opened!"
    assert page.message_resultat() == "Congratulations, your account is now open."
    nouveau = page.numero_nouveau_compte()
    assert nouveau.isdigit() and nouveau != compte_principal, f"Numéro de compte invalide : '{nouveau}'"
    assert nouveau in AccountsOverviewPage(driver).lire_soldes(), \
        "Le nouveau compte doit apparaître dans 'Accounts Overview'"


@pytest.mark.cas_de_test("TC-OPN-03", "Ouverture d'un compte épargne (SAVINGS)")
def test_tc_opn_03_ouverture_savings(driver, compte_principal):
    page = OpenAccountPage(driver).ouvrir()
    issue = page.ouvrir_nouveau_compte("SAVINGS", compte_principal)

    assert issue == "succes", f"Ouverture refusée ou sans réponse (issue : {issue})"
    nouveau = page.numero_nouveau_compte()
    type_affiche = AccountActivityPage(driver).ouvrir_compte(nouveau).type_compte()
    assert type_affiche == "SAVINGS", f"Type affiché dans 'Account Details' : '{type_affiche}'"


@pytest.mark.cas_de_test("TC-OPN-04", "Dépôt minimum transféré depuis le compte source")
def test_tc_opn_04_depot_minimum(driver, compte_principal):
    avant = AccountsOverviewPage(driver).lire_soldes()
    page = OpenAccountPage(driver).ouvrir()
    minimum = page.depot_minimum()
    assert page.ouvrir_nouveau_compte("CHECKING", compte_principal) == "succes", \
        "Précondition non remplie : ouverture du compte impossible"
    nouveau = page.numero_nouveau_compte()

    apres = AccountsOverviewPage(driver).lire_soldes()
    assert apres[nouveau] == minimum, \
        f"Solde du nouveau compte : {apres[nouveau]} (attendu : dépôt minimum de {minimum})"
    assert apres[compte_principal] == avant[compte_principal] - minimum, \
        (f"Compte source : {avant[compte_principal]} -> {apres[compte_principal]} "
         f"(attendu : débit de {minimum})")


@pytest.mark.cas_de_test("TC-OPN-05", "Ouverture depuis un compte au solde insuffisant (0 $)")
def test_tc_opn_05_solde_insuffisant(driver, compte_principal):
    page = OpenAccountPage(driver).ouvrir()
    minimum = page.depot_minimum()
    # Préparation (valeurs limites) : A1 reçoit exactement le dépôt minimum...
    assert page.ouvrir_nouveau_compte("CHECKING", compte_principal) == "succes", \
        "Précondition non remplie : ouverture du compte A1 impossible"
    compte_a1 = page.numero_nouveau_compte()
    # ...puis A1 finance un autre compte : son solde tombe à 0 $ (< dépôt minimum).
    page.ouvrir()
    assert page.ouvrir_nouveau_compte("CHECKING", compte_a1) == "succes", \
        "Précondition non remplie : ouverture du compte A2 depuis A1 impossible"
    solde_a1 = AccountsOverviewPage(driver).lire_soldes()[compte_a1]

    # Action testée : ouvrir un compte en prenant A1 (solde 0 $) comme compte source.
    page.ouvrir()
    issue = page.ouvrir_nouveau_compte("CHECKING", compte_a1)
    soldes = AccountsOverviewPage(driver).lire_soldes()   # capture = vue des soldes

    assert issue != "succes", \
        (f"Compte ouvert alors que le solde du compte source ({solde_a1}) est inférieur au "
         f"dépôt minimum ({minimum}) ; nouveau solde du compte source : {soldes[compte_a1]}")
    assert soldes[compte_a1] >= 0, f"Le compte source est devenu débiteur : {soldes[compte_a1]}"


if __name__ == "__main__":
    import os
    racine = Path(__file__).resolve().parents[1]
    os.chdir(racine)
    sys.exit(pytest.main([__file__, "--html=resultats/rapport_ouverture_compte.html",
                          "--self-contained-html", *sys.argv[1:]]))
