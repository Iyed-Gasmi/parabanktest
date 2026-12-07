"""
Page Objects : vue d'ensemble des comptes (overview.htm) et détail d'un compte
(activity.htm). Pages partagées : elles servent d'oracle pour vérifier les soldes
après une ouverture de compte (F3) ou un virement (F4).

Le tableau des comptes est rempli en JavaScript (appel AJAX au service REST) :
il faut donc ATTENDRE que les lignes apparaissent avant de les lire.
"""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import config
from pages.base_page import BasePage


class AccountsOverviewPage(BasePage):
    CHEMIN = "overview.htm"

    TITRE = "Accounts Overview"
    LIGNES = (By.CSS_SELECTOR, "#accountTable tbody tr")
    LIENS_COMPTES = (By.CSS_SELECTOR, "#accountTable tbody td a")
    PANNEAU_ERREUR = (By.CSS_SELECTOR, "#overviewAccountsApp #showError")

    def attendre_chargement(self):
        """Attend que l'appel AJAX ait rempli le tableau (au moins un compte)."""
        self.wait.until(lambda d: d.find_elements(*self.LIENS_COMPTES))
        return self

    def comptes(self) -> dict:
        """Retourne {numéro de compte: solde (Decimal)} lu dans le tableau."""
        self.attendre_chargement()
        soldes = {}
        for ligne in self.driver.find_elements(*self.LIGNES):
            liens = ligne.find_elements(By.TAG_NAME, "a")
            cellules = ligne.find_elements(By.TAG_NAME, "td")
            if liens and len(cellules) >= 2:
                soldes[liens[0].text.strip()] = self.montant(cellules[1].text)
        self.log.info("Comptes affichés : %s", {k: str(v) for k, v in soldes.items()})
        return soldes

    def lire_soldes(self) -> dict:
        """Ouvre la page puis retourne les soldes (raccourci très utilisé)."""
        self.ouvrir()
        return self.comptes()


class AccountActivityPage(BasePage):
    """Page 'Account Details' d'un compte : activity.htm?id=<numéro>."""
    CHEMIN = "activity.htm"

    NUMERO = (By.ID, "accountId")
    TYPE = (By.ID, "accountType")
    SOLDE = (By.ID, "balance")

    def ouvrir_compte(self, numero: str):
        url = f"{config.BASE_URL}{self.CHEMIN}?id={numero}"
        self.log.info("Ouverture du détail du compte %s", numero)
        self.driver.get(url)
        return self

    def _texte_rempli(self, locator) -> str:
        """Attend que le champ soit rempli par l'appel AJAX puis retourne son texte."""
        try:
            WebDriverWait(self.driver, config.ATTENTE_MAX).until(
                lambda d: d.find_element(*locator).text.strip())
        except TimeoutException:
            return ""
        return self.driver.find_element(*locator).text.strip()

    def type_compte(self) -> str:
        return self._texte_rempli(self.TYPE)

    def solde(self):
        return self.montant(self._texte_rempli(self.SOLDE))
