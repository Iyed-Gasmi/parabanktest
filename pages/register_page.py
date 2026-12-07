"""
Page Object : formulaire d'inscription (register.htm).
Fonctionnalité F1 - Inscription - Responsable : Iyed Gasmi.

Le formulaire est généré par Spring MVC : chaque champ a un id du type
"customer.firstName" et son message d'erreur un id "customer.firstName.errors".
Les sélecteurs By.ID sont donc les plus stables (uniques et indépendants de la mise en page).
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class RegisterPage(BasePage):
    CHEMIN = "register.htm"

    # Clé logique -> (id HTML du champ, libellé affiché)
    CHAMPS = {
        "first_name": ("customer.firstName", "First Name"),
        "last_name": ("customer.lastName", "Last Name"),
        "street": ("customer.address.street", "Address"),
        "city": ("customer.address.city", "City"),
        "state": ("customer.address.state", "State"),
        "zip_code": ("customer.address.zipCode", "Zip Code"),
        "phone": ("customer.phoneNumber", "Phone #"),
        "ssn": ("customer.ssn", "SSN"),
        "username": ("customer.username", "Username"),
        "password": ("customer.password", "Password"),
        "confirm": ("repeatedPassword", "Confirm"),
    }
    BOUTON_REGISTER = (By.CSS_SELECTOR, "input.button[value='Register']")
    # Paragraphe de confirmation affiché après une inscription réussie.
    MESSAGE_CONFIRMATION = (By.CSS_SELECTOR, "#rightPanel h1.title + p")

    TITRE_FORMULAIRE = "Signing up is easy!"

    @classmethod
    def champ(cls, cle: str):
        return (By.ID, cls.CHAMPS[cle][0])

    @classmethod
    def erreur(cls, cle: str):
        return (By.ID, cls.CHAMPS[cle][0] + ".errors")

    # ------------------------------------------------------------------ actions
    def remplir(self, client: dict):
        """Remplit les champs présents dans le dictionnaire (les autres restent vides)."""
        for cle, valeur in client.items():
            if cle in self.CHAMPS:
                self.saisir(self.champ(cle), valeur, nom=self.CHAMPS[cle][1],
                            masquer=cle in ("password", "confirm"))
        return self

    def soumettre(self):
        # L'envoi du formulaire recharge la page (réponse du serveur).
        self.cliquer_et_attendre_chargement(self.BOUTON_REGISTER, "le bouton 'Register'")
        return self

    def inscrire(self, client: dict):
        """Scénario complet : ouvrir le formulaire, le remplir et le soumettre."""
        self.ouvrir()
        self.remplir(client)
        self.soumettre()
        return self

    # ------------------------------------------------------------ vérifications
    def erreur_champ(self, cle: str) -> str:
        """Message d'erreur affiché sous un champ ('' s'il n'y en a pas)."""
        elements = self.driver.find_elements(*self.erreur(cle))
        return elements[0].text.strip() if elements else ""

    def erreurs_affichees(self) -> dict:
        """Dictionnaire {clé du champ: message} de toutes les erreurs affichées."""
        return {cle: self.erreur_champ(cle) for cle in self.CHAMPS if self.erreur_champ(cle)}

    def message_confirmation(self) -> str:
        return self.texte(self.MESSAGE_CONFIRMATION)

    def est_inscrit(self, username: str) -> bool:
        """Vrai si la page de bienvenue 'Welcome <username>' est affichée."""
        return self.titre_contenu() == f"Welcome {username}"
