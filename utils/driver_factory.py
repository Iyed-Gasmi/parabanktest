"""
Fabrique de WebDriver : crée et configure le navigateur piloté par Selenium.

Depuis Selenium 4.6, "Selenium Manager" télécharge automatiquement le pilote
(chromedriver, geckodriver, msedgedriver) compatible avec le navigateur installé :
il n'est donc plus nécessaire de télécharger chromedriver à la main.

Variables d'environnement facultatives (dépannage, réseau d'école filtré...) :
  CHROMEDRIVER   chemin vers un chromedriver téléchargé manuellement
  CHROME_BINAIRE chemin vers un exécutable Chrome/Chromium particulier
"""
import os

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService

import config
from utils.logger import get_logger

log = get_logger("DriverFactory")


def _options_chromium(options, headless: bool):
    """Options communes à Chrome et Edge (tous deux basés sur Chromium)."""
    largeur, hauteur = config.TAILLE_FENETRE
    options.add_argument(f"--window-size={largeur},{hauteur}")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-search-engine-choice-screen")
    if headless:
        options.add_argument("--headless=new")
    # Sous Linux en tant qu'administrateur (ex. machine virtuelle, CI), Chrome
    # refuse de démarrer sans ces options.
    if os.name != "nt" and hasattr(os, "geteuid") and os.geteuid() == 0:
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    # Désactive le gestionnaire de mots de passe : sinon Chrome peut afficher une
    # fenêtre "Changer de mot de passe" qui bloque les clics de Selenium.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    options.add_argument("--disable-features=PasswordLeakDetection")
    return options


def creer_driver(navigateur: str = None, headless: bool = None):
    """Crée un WebDriver prêt à l'emploi.

    :param navigateur: "chrome" (défaut), "firefox" ou "edge"
    :param headless: True pour exécuter sans fenêtre visible
    """
    navigateur = (navigateur or config.NAVIGATEUR).lower()
    headless = config.HEADLESS if headless is None else headless
    log.info("Démarrage du navigateur %s (headless=%s)", navigateur, headless)

    if navigateur == "chrome":
        options = _options_chromium(webdriver.ChromeOptions(), headless)
        if os.getenv("CHROME_BINAIRE"):
            options.binary_location = os.environ["CHROME_BINAIRE"]
        service_args = os.getenv("CHROMEDRIVER_ARGS", "").split()
        service = ChromeService(executable_path=os.getenv("CHROMEDRIVER") or None,
                                service_args=service_args or None)
        driver = webdriver.Chrome(service=service, options=options)
    elif navigateur == "edge":
        options = _options_chromium(webdriver.EdgeOptions(), headless)
        driver = webdriver.Edge(options=options)
    elif navigateur == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        options.set_preference("signon.rememberSignons", False)
        driver = webdriver.Firefox(options=options)
        driver.set_window_size(*config.TAILLE_FENETRE)
    else:
        raise ValueError(f"Navigateur non pris en charge : {navigateur}")

    # On n'utilise PAS d'attente implicite : toutes les attentes sont explicites
    # (WebDriverWait), ce qui est plus fiable avec les pages AJAX de ParaBank.
    driver.implicitly_wait(0)
    driver.set_page_load_timeout(config.CHARGEMENT_PAGE_MAX)
    return driver
