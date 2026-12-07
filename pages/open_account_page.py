"""
Page Object : ouverture d'un nouveau compte (openaccount.htm).
Fonctionnalité F3 - Ouverture de compte - Responsable : Achraf Louati.

Fonctionnement de la page (vérifié dans le code source de ParaBank) :
  1. la liste des comptes sources (#fromAccountId) est remplie par un appel AJAX ;
  2. le bouton "Open New Account" envoie une requête POST au service REST ;
  3. en cas de succès, le bloc #openAccountResult s'affiche avec le numéro du
     nouveau compte ; en cas d'erreur, le bloc #openAccountError s'affiche.
"""
import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

import config
from pages.base_page import BasePage


class OpenAccountPage(BasePage):
    CHEMIN = "openaccount.htm"

    LISTE_TYPE = (By.ID, "type")
    LISTE_COMPTE_SOURCE = (By.ID, "fromAccountId")
    BOUTON_OUVRIR = (By.CSS_SELECTOR, "#openAccountForm input[type='button']")
    MESSAGE_DEPOT_MINIMUM = (By.XPATH, "//div[@id='openAccountForm']//p[contains(., 'minimum')]")
    BLOC_RESULTAT = (By.ID, "openAccountResult")
    TITRE_RESULTAT = (By.CSS_SELECTOR, "#openAccountResult h1.title")
    MESSAGE_RESULTAT = (By.CSS_SELECTOR, "#openAccountResult h1.title + p")
    NUMERO_NOUVEAU_COMPTE = (By.ID, "newAccountId")
    BLOC_ERREUR = (By.ID, "openAccountError")

    # ------------------------------------------------------------------ lecture
    def attendre_comptes_sources(self):
        """Attend que l'appel AJAX ait rempli la liste des comptes sources."""
        self.wait.until(lambda d: len(Select(d.find_element(*self.LISTE_COMPTE_SOURCE)).options) > 0)
        return self

    def types_disponibles(self) -> list:
        return [o.text.strip() for o in Select(self.trouver(self.LISTE_TYPE)).options]

    def comptes_sources(self) -> list:
        self.attendre_comptes_sources()
        return [o.text.strip() for o in Select(self.trouver(self.LISTE_COMPTE_SOURCE)).options]

    def texte_depot_minimum(self) -> str:
        return self.texte(self.MESSAGE_DEPOT_MINIMUM)

    def depot_minimum(self):
        """Montant minimum annoncé par la page (ex. Decimal('100.00'))."""
        trouve = re.search(r"\$[\d,]+\.\d{2}", self.texte_depot_minimum())
        return self.montant(trouve.group(0)) if trouve else None

    # ------------------------------------------------------------------ actions
    def ouvrir_nouveau_compte(self, type_compte: str = "CHECKING", compte_source: str = None) -> str:
        """Ouvre un compte et retourne l'issue : 'succes', 'erreur' ou 'aucune_reaction'."""
        self.attendre_comptes_sources()
        Select(self.trouver(self.LISTE_TYPE)).select_by_visible_text(type_compte)
        self.log.info("Type de compte choisi : %s", type_compte)
        if compte_source:
            Select(self.trouver(self.LISTE_COMPTE_SOURCE)).select_by_value(str(compte_source))
            self.log.info("Compte source choisi : %s", compte_source)
        self._pause_demo()
        self.cliquer(self.BOUTON_OUVRIR, "le bouton 'Open New Account'")
        return self.attendre_issue()

    def attendre_issue(self) -> str:
        """Attend l'affichage du bloc résultat ou du bloc erreur."""
        def issue(driver):
            if driver.find_element(*self.BLOC_RESULTAT).is_displayed() and \
                    driver.find_element(*self.NUMERO_NOUVEAU_COMPTE).text.strip():
                return "succes"
            if driver.find_element(*self.BLOC_ERREUR).is_displayed():
                return "erreur"
            return False
        try:
            resultat = WebDriverWait(self.driver, config.ATTENTE_MAX).until(issue)
        except TimeoutException:
            resultat = "aucune_reaction"
        self.log.info("Issue de l'ouverture de compte : %s", resultat)
        return resultat

    def numero_nouveau_compte(self) -> str:
        return self.texte(self.NUMERO_NOUVEAU_COMPTE)

    def titre_resultat(self) -> str:
        return self.texte(self.TITRE_RESULTAT)

    def message_resultat(self) -> str:
        return self.texte(self.MESSAGE_RESULTAT)
