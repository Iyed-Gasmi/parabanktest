"""
Page Object : panneau de connexion (index.htm) et déconnexion.
Fonctionnalité F2 - Connexion / Déconnexion - Responsable : Hakim Louleb.

Le formulaire de connexion (<form name="login">) est présent dans le panneau de
gauche de toutes les pages lorsque personne n'est connecté. Ses champs n'ont pas
d'id : on utilise donc l'attribut name, unique sur la page.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    CHEMIN = "index.htm"

    PANNEAU_LOGIN = (By.ID, "loginPanel")
    CHAMP_USERNAME = (By.NAME, "username")
    CHAMP_PASSWORD = (By.NAME, "password")
    BOUTON_LOG_IN = (By.CSS_SELECTOR, "#loginPanel input[type='submit']")
    # "Welcome <Prénom> <Nom>" affiché dans le panneau de gauche après connexion.
    TEXTE_BIENVENUE = (By.CSS_SELECTOR, "#leftPanel p.smallText")

    # ------------------------------------------------------------------ actions
    def se_connecter(self, username: str, password: str):
        """Saisit les identifiants et clique sur 'Log In'."""
        self.saisir(self.CHAMP_USERNAME, username, "Username")
        self.saisir(self.CHAMP_PASSWORD, password, "Password", masquer=True)
        self.cliquer_et_attendre_chargement(self.BOUTON_LOG_IN, "le bouton 'Log In'")
        return self

    def se_deconnecter(self):
        """Clique sur le lien 'Log Out' du menu 'Account Services'."""
        self.cliquer_et_attendre_chargement(self.LIEN_LOG_OUT, "le lien 'Log Out'")
        # Attend le retour du formulaire de connexion (session terminée).
        self.trouver(self.PANNEAU_LOGIN)
        return self

    # ------------------------------------------------------------ vérifications
    def formulaire_connexion_visible(self) -> bool:
        return self.est_visible(self.PANNEAU_LOGIN)

    def texte_bienvenue(self) -> str:
        return self.texte(self.TEXTE_BIENVENUE)
