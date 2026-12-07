"""
=============================================================================
 Script 4/4 - Fonctionnalité F4 : VIREMENT (transfer.htm)
 Responsable : Louay Sakli
=============================================================================
Cas de test automatisés (identiques aux cas de test manuels) :
  TC-TRF-01  Virement valide de 100 $ entre deux comptes du client
  TC-TRF-02  Virement avec un montant vide
  TC-TRF-03  Virement avec un montant non numérique ("abc")
  TC-TRF-04  Virement avec un montant négatif (-50)
  TC-TRF-05  Virement d'un montant supérieur au solde disponible

Exécution :
  python tests/test_04_virement.py               (depuis la racine du projet)
  pytest tests/test_04_virement.py -v            (équivalent)
"""
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # racine du projet

import pytest  # noqa: E402

from pages.open_account_page import OpenAccountPage  # noqa: E402
from pages.overview_page import AccountsOverviewPage  # noqa: E402
from pages.transfer_page import TransferPage  # noqa: E402

FONCTIONNALITE = "F4 - Virement"
RESPONSABLE = "Louay Sakli"
pytestmark = pytest.mark.virement


@pytest.fixture
def deux_comptes(driver, client_inscrit):
    """Précondition : client connecté avec deux comptes (principal + second)."""
    principal = next(iter(AccountsOverviewPage(driver).lire_soldes()))
    page = OpenAccountPage(driver).ouvrir()
    assert page.ouvrir_nouveau_compte("CHECKING", principal) == "succes", \
        "Précondition non remplie : ouverture du second compte impossible"
    return principal, page.numero_nouveau_compte()


def _soldes(driver):
    return AccountsOverviewPage(driver).lire_soldes()


@pytest.mark.cas_de_test("TC-TRF-01", "Virement valide de 100 $ entre deux comptes")
def test_tc_trf_01_virement_valide(driver, deux_comptes):
    depuis, vers = deux_comptes
    avant = _soldes(driver)
    page = TransferPage(driver).ouvrir()
    issue = page.effectuer_virement("100", depuis, vers)

    assert issue == "succes", f"Virement non confirmé (issue : {issue})"
    assert page.titre_resultat() == "Transfer Complete!"
    assert page.texte_confirmation() == \
        f"$100.00 has been transferred from account #{depuis} to account #{vers}.", \
        f"Confirmation obtenue : '{page.texte_confirmation()}'"
    apres = _soldes(driver)
    assert apres[depuis] == avant[depuis] - Decimal("100"), \
        f"Compte débité : {avant[depuis]} -> {apres[depuis]} (attendu -100.00)"
    assert apres[vers] == avant[vers] + Decimal("100"), \
        f"Compte crédité : {avant[vers]} -> {apres[vers]} (attendu +100.00)"


@pytest.mark.cas_de_test("TC-TRF-02", "Virement avec un montant vide")
def test_tc_trf_02_montant_vide(driver, deux_comptes):
    depuis, vers = deux_comptes
    avant = _soldes(driver)
    page = TransferPage(driver).ouvrir()
    issue = page.effectuer_virement("", depuis, vers)

    assert issue == "validation", \
        (f"Message 'The amount cannot be empty.' attendu ; issue obtenue : {issue} "
         f"{page.messages_erreur()}")
    assert "The amount cannot be empty." in page.messages_validation()
    assert _soldes(driver) == avant, "Les soldes ne doivent pas changer"


@pytest.mark.cas_de_test("TC-TRF-03", "Virement avec un montant non numérique")
def test_tc_trf_03_montant_non_numerique(driver, deux_comptes):
    depuis, vers = deux_comptes
    avant = _soldes(driver)
    page = TransferPage(driver).ouvrir()
    issue = page.effectuer_virement("abc", depuis, vers)

    assert issue == "validation", \
        (f"Message 'Please enter a valid amount.' attendu ; issue obtenue : {issue} "
         f"{page.messages_erreur()}")
    assert "Please enter a valid amount." in page.messages_validation()
    assert _soldes(driver) == avant, "Les soldes ne doivent pas changer"


@pytest.mark.cas_de_test("TC-TRF-04", "Virement avec un montant négatif")
def test_tc_trf_04_montant_negatif(driver, deux_comptes):
    depuis, vers = deux_comptes
    avant = _soldes(driver)
    page = TransferPage(driver).ouvrir()
    issue = page.effectuer_virement("-50", depuis, vers)

    assert issue != "succes", \
        f"Un virement négatif a été accepté : '{page.texte_confirmation()}'"
    assert _soldes(driver) == avant, "Les soldes ne doivent pas changer"


@pytest.mark.cas_de_test("TC-TRF-05", "Virement d'un montant supérieur au solde")
def test_tc_trf_05_solde_insuffisant(driver, deux_comptes):
    depuis, vers = deux_comptes
    avant = _soldes(driver)
    montant = f"{avant[depuis] + Decimal('1000'):.2f}"   # solde + 1000 $
    page = TransferPage(driver).ouvrir()
    issue = page.effectuer_virement(montant, depuis, vers)

    assert issue != "succes", \
        (f"Virement de ${montant} accepté alors que le solde disponible est de ${avant[depuis]} : "
         f"'{page.texte_confirmation()}'")
    assert _soldes(driver)[depuis] >= 0, "Le compte débité ne doit pas devenir négatif"


if __name__ == "__main__":
    import os
    racine = Path(__file__).resolve().parents[1]
    os.chdir(racine)
    sys.exit(pytest.main([__file__, "--html=resultats/rapport_virement.html",
                          "--self-contained-html", *sys.argv[1:]]))
