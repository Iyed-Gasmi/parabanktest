from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

import config
from pages.base_page import BasePage


class TransferPage(BasePage):
    CHEMIN = "transfer.htm"

    CHAMP_MONTANT = (By.ID, "amount")
    LISTE_DEPUIS = (By.ID, "fromAccountId")
    LISTE_VERS = (By.ID, "toAccountId")
    BOUTON_TRANSFERER = (By.CSS_SELECTOR, "#transferForm input[type='submit']")
    BLOC_RESULTAT = (By.ID, "showResult")
    TITRE_RESULTAT = (By.CSS_SELECTOR, "#showResult h1.title")
    TEXTE_CONFIRMATION = (By.CSS_SELECTOR, "#showResult h1.title + p")
    MONTANT_RESULTAT = (By.ID, "amountResult")
    DEPUIS_RESULTAT = (By.ID, "fromAccountIdResult")
    VERS_RESULTAT = (By.ID, "toAccountIdResult")
    BLOC_ERREUR = (By.ID, "showError")
    MESSAGES_VALIDATION = (By.CSS_SELECTOR, "#showForm p.error")

    # ------------------------------------------------------------------ actions
    def attendre_comptes(self):
        """Attend que l'appel AJAX ait rempli les deux listes de comptes."""
        def listes_remplies(driver):
            depuis = Select(driver.find_element(*self.LISTE_DEPUIS)).options
            vers = Select(driver.find_element(*self.LISTE_VERS)).options
            return len(depuis) > 0 and len(vers) > 0
        self.wait.until(listes_remplies)
        return self

    def effectuer_virement(self, montant: str, depuis: str, vers: str) -> str:
        """Saisit un virement puis retourne son issue :
        'succes', 'validation', 'erreur_serveur' ou 'aucune_reaction'."""
        self.attendre_comptes()
        self.saisir(self.CHAMP_MONTANT, montant, "Amount")
        Select(self.trouver(self.LISTE_DEPUIS)).select_by_value(str(depuis))
        Select(self.trouver(self.LISTE_VERS)).select_by_value(str(vers))
        self.log.info("Virement demandé : %r du compte %s vers le compte %s", montant, depuis, vers)
        self._pause_demo()
        self.cliquer(self.BOUTON_TRANSFERER, "le bouton 'Transfer'")
        return self.attendre_issue()

    def attendre_issue(self) -> str:
        """Attend que la page réagisse (confirmation, validation ou erreur)."""
        def issue(driver):
            if driver.find_element(*self.BLOC_RESULTAT).is_displayed():
                return "succes"
            if self.textes_visibles(self.MESSAGES_VALIDATION):
                return "validation"
            if driver.find_element(*self.BLOC_ERREUR).is_displayed():
                return "erreur_serveur"
            return False
        try:
            resultat = WebDriverWait(self.driver, config.ATTENTE_MAX).until(issue)
        except TimeoutException:
            resultat = "aucune_reaction"
        self.log.info("Issue du virement : %s", resultat)
        return resultat

    # ------------------------------------------------------------ vérifications
    def messages_validation(self) -> list:
        return self.textes_visibles(self.MESSAGES_VALIDATION)

    def titre_resultat(self) -> str:
        return self.texte(self.TITRE_RESULTAT)

    def texte_confirmation(self) -> str:
        return self.texte(self.TEXTE_CONFIRMATION)

    def details_confirmation(self) -> dict:
        """Montant et comptes repris dans le message de confirmation."""
        return {
            "montant": self.texte(self.MONTANT_RESULTAT),
            "depuis": self.texte(self.DEPUIS_RESULTAT),
            "vers": self.texte(self.VERS_RESULTAT),
        }
