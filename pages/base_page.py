"""
Classe de base du modèle Page Object (POM).

Chaque page de ParaBank est représentée par une classe qui hérite de BasePage :
  - les sélecteurs (locators) sont déclarés une seule fois, en attributs de classe ;
  - les actions (ouvrir, saisir, cliquer...) sont des méthodes réutilisables ;
  - les scripts de test ne manipulent jamais directement les sélecteurs.
Si l'interface change, seule la classe Page concernée est à modifier.
"""
import time
from decimal import Decimal

from selenium.common.exceptions import (NoSuchElementException,
                                        StaleElementReferenceException,
                                        TimeoutException)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config
from utils.logger import get_logger


class BasePage:
    # Chemin relatif de la page (ex. "register.htm"), défini dans chaque sous-classe.
    CHEMIN = ""

    # --- Éléments communs à toutes les pages ParaBank -------------------------
    # Titres <h1 class="title"> de la zone de contenu (plusieurs peuvent exister,
    # seul celui qui est visible compte).
    TITRES_CONTENU = (By.CSS_SELECTOR, "#rightPanel h1.title")
    # Messages d'erreur <p class="error"> de la zone de contenu.
    MESSAGES_ERREUR = (By.CSS_SELECTOR, "#rightPanel p.error")
    # Panneau de gauche : titre "Customer Login" (déconnecté) ou "Account Services" (connecté).
    TITRE_PANNEAU_GAUCHE = (By.CSS_SELECTOR, "#leftPanel h2")
    # Lien de déconnexion, présent uniquement quand un client est connecté.
    LIEN_LOG_OUT = (By.LINK_TEXT, "Log Out")

    def __init__(self, driver, attente_max: int = config.ATTENTE_MAX):
        self.driver = driver
        self.wait = WebDriverWait(driver, attente_max)
        self.log = get_logger(self.__class__.__name__)

    # ------------------------------------------------------------------ navigation
    def ouvrir(self):
        """Ouvre la page à partir de l'URL de base."""
        url = config.BASE_URL + self.CHEMIN
        self.log.info("Ouverture de la page %s", url)
        self.driver.get(url)
        self._pause_demo()
        return self

    def url_courante(self) -> str:
        return self.driver.current_url

    # -------------------------------------------------------------- actions de base
    def trouver(self, locator):
        """Attend que l'élément soit visible puis le retourne."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def cliquer(self, locator, nom: str = ""):
        """Attend que l'élément soit cliquable puis clique dessus."""
        self.log.info("Clic sur %s", nom or locator[1])
        self.wait.until(EC.element_to_be_clickable(locator)).click()
        self._pause_demo()

    def cliquer_et_attendre_chargement(self, locator, nom: str = ""):
        """Clique sur un élément qui RECHARGE la page (envoi de formulaire, lien),
        puis attend que l'ancienne page disparaisse et que la nouvelle soit chargée.
        Sans cette attente, le test pourrait lire l'ancienne page (faux résultat)."""
        ancienne_page = self.driver.find_element(By.TAG_NAME, "html")
        self.cliquer(locator, nom)
        self.wait.until(EC.staleness_of(ancienne_page))
        self.wait.until(self._page_chargee)

    @staticmethod
    def _page_chargee(driver) -> bool:
        """Vrai quand le navigateur a fini de charger la page."""
        return driver.execute_script("return document.readyState") == "complete"

    def saisir(self, locator, texte: str, nom: str = "", masquer: bool = False):
        """Vide le champ puis saisit le texte (masqué dans les logs si mot de passe)."""
        champ = self.trouver(locator)
        champ.clear()
        if texte:
            champ.send_keys(texte)
        valeur_log = "********" if masquer and texte else repr(texte)
        self.log.info("Saisie %s = %s", nom or locator[1], valeur_log)
        self._pause_demo()

    def texte(self, locator) -> str:
        return self.trouver(locator).text.strip()

    def est_visible(self, locator, delai: float = 2) -> bool:
        """Retourne True si l'élément devient visible dans le délai indiqué."""
        try:
            WebDriverWait(self.driver, delai).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def textes_visibles(self, locator) -> list:
        """Textes de tous les éléments visibles correspondant au sélecteur."""
        resultats = []
        for element in self.driver.find_elements(*locator):
            try:
                if element.is_displayed() and element.text.strip():
                    resultats.append(element.text.strip())
            except StaleElementReferenceException:
                continue
        return resultats

    # --------------------------------------------------- informations communes
    def titre_contenu(self, delai: float = None) -> str:
        """Titre <h1> visible de la zone de contenu (ex. 'Accounts Overview')."""
        try:
            WebDriverWait(self.driver, delai or config.ATTENTE_MAX).until(
                lambda d: self.textes_visibles(self.TITRES_CONTENU))
        except TimeoutException:
            return ""
        return self.textes_visibles(self.TITRES_CONTENU)[0]

    def messages_erreur(self) -> list:
        """Messages d'erreur visibles dans la zone de contenu."""
        return self.textes_visibles(self.MESSAGES_ERREUR)

    def est_connecte(self) -> bool:
        """Un client est connecté si le lien 'Log Out' est présent."""
        return len(self.driver.find_elements(*self.LIEN_LOG_OUT)) > 0

    def titre_panneau_gauche(self) -> str:
        try:
            return self.driver.find_element(*self.TITRE_PANNEAU_GAUCHE).text.strip()
        except NoSuchElementException:
            return ""

    # ------------------------------------------------------------------ outils
    @staticmethod
    def montant(texte: str) -> Decimal:
        """Convertit un montant affiché ('$1,515.50', '-$100.00') en Decimal."""
        nettoye = texte.replace("$", "").replace(",", "").strip()
        return Decimal(nettoye) if nettoye else Decimal("0")

    def _pause_demo(self):
        """Ralentit l'exécution en mode démonstration (option --demo)."""
        if config.PAUSE_DEMO:
            time.sleep(config.PAUSE_DEMO)
