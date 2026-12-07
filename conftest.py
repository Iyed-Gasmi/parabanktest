"""
conftest.py : configuration partagée par les 4 scripts de test (chargée
automatiquement par pytest).

Contenu :
  1. options de ligne de commande (--navigateur, --headless, --demo, --url,
     --captures-toutes) ;
  2. fixtures : `driver` (un navigateur neuf par cas de test) et
     `client_inscrit` (création d'un client de test) ;
  3. capture d'écran automatique en cas d'échec, jointe au rapport HTML ;
  4. rapport d'exécution : résultats JSON + synthèse par fonctionnalité dans la console.
"""
import base64
import json
from datetime import datetime

import pytest

import config as cfg  # paramètres du projet (config.py)
from pages.register_page import RegisterPage
from utils.data_factory import nouveau_client
from utils.driver_factory import creer_driver
from utils.logger import chemin_fichier_log, get_logger

log = get_logger("conftest")
CLE_RESULTATS = pytest.StashKey[list]()
CLE_DEBUT = pytest.StashKey[datetime]()


# =============================================================================
# 1. Options de ligne de commande
# =============================================================================
def pytest_addoption(parser):
    groupe = parser.getgroup("parabank", "Options du projet de tests ParaBank")
    groupe.addoption("--navigateur", default=cfg.NAVIGATEUR,
                     choices=["chrome", "firefox", "edge"],
                     help="Navigateur à utiliser (défaut : chrome)")
    groupe.addoption("--headless", action="store_true", default=cfg.HEADLESS,
                     help="Exécuter sans afficher la fenêtre du navigateur")
    groupe.addoption("--demo", action="store_true", default=False,
                     help="Ralentir chaque action (démonstration pendant la soutenance)")
    groupe.addoption("--url", default=None,
                     help="URL de base de ParaBank (défaut : site public)")
    groupe.addoption("--captures-toutes", action="store_true", default=False,
                     help="Prendre une capture à la fin de CHAQUE test (preuve), "
                          "pas seulement en cas d'échec")


def pytest_configure(config):
    config.addinivalue_line("markers", "cas_de_test(id, titre): identifiant et titre du cas de test")
    config.stash[CLE_RESULTATS] = []
    config.stash[CLE_DEBUT] = datetime.now()
    if config.getoption("--url"):
        cfg.BASE_URL = config.getoption("--url").rstrip("/") + "/"
    if config.getoption("--demo"):
        cfg.PAUSE_DEMO = cfg.PAUSE_DEMO or 0.8
    cfg.DOSSIER_CAPTURES.mkdir(parents=True, exist_ok=True)
    # Informations d'environnement affichées en tête du rapport HTML.
    try:
        from pytest_metadata.plugin import metadata_key
        meta = config.stash[metadata_key]
        meta["Application sous test"] = cfg.BASE_URL
        meta["Navigateur"] = config.getoption("--navigateur")
        meta["Mode headless"] = str(config.getoption("--headless"))
    except Exception:  # plugin absent : pas bloquant
        pass


# =============================================================================
# 2. Fixtures
# =============================================================================
@pytest.fixture
def driver(request):
    """Un navigateur neuf pour chaque cas de test (tests indépendants)."""
    navigateur = request.config.getoption("--navigateur")
    headless = request.config.getoption("--headless") and not request.config.getoption("--demo")
    pilote = creer_driver(navigateur, headless)
    yield pilote
    pilote.quit()


@pytest.fixture
def client_inscrit(driver):
    """Précondition commune : crée un nouveau client (il reste connecté)."""
    client = nouveau_client()
    page = RegisterPage(driver).inscrire(client)
    assert page.est_inscrit(client["username"]), \
        "Précondition non remplie : impossible de créer le client de test (inscription refusée)"
    log.info("Client de test créé : %s", client["username"])
    return client


@pytest.fixture(autouse=True)
def _journal_debut_fin(request):
    """Trace le début et la fin de chaque cas de test dans le log."""
    tc_id, titre = _identifiant(request.node)
    log.info("===== DÉBUT %s - %s =====", tc_id, titre)
    yield
    log.info("===== FIN %s =====", tc_id)


# =============================================================================
# 3. Capture d'écran en cas d'échec + collecte des résultats
# =============================================================================
def _identifiant(item):
    marqueur = item.get_closest_marker("cas_de_test")
    return marqueur.args if marqueur else (item.name, "")


def _statut(rapport, call):
    if rapport.passed:
        return "PASS"
    if rapport.skipped:
        return "IGNORE"
    # Une assertion fausse = comportement différent de l'attendu => anomalie (FAIL).
    # Toute autre exception (élément introuvable, délai dépassé...) => ERREUR d'exécution.
    if rapport.when == "call" and call.excinfo is not None and call.excinfo.errisinstance(AssertionError):
        return "FAIL"
    return "ERREUR"


def _capture(driver, tc_id, statut):
    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    chemin = cfg.DOSSIER_CAPTURES / f"{tc_id}_{statut}_{horodatage}.png"
    try:
        driver.save_screenshot(str(chemin))
        log.info("Capture d'écran enregistrée : %s", chemin.name)
        return chemin
    except Exception as exc:  # navigateur fermé, etc.
        log.warning("Capture impossible : %s", exc)
        return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultat = yield
    rapport = resultat.get_result()
    tc_id, titre = _identifiant(item)
    rapport.cas_de_test = f"{tc_id} - {titre}"
    rapport.responsable = getattr(item.module, "RESPONSABLE", "")

    # On enregistre le résultat de la phase "call", ou de la phase "setup" si
    # la préparation (fixture) a échoué.
    if rapport.when == "call" or (rapport.when == "setup" and not rapport.passed):
        statut = _statut(rapport, call)
        driver = item.funcargs.get("driver")
        capture = None
        captures_toutes = item.config.getoption("--captures-toutes")
        if driver is not None and (statut in ("FAIL", "ERREUR") or captures_toutes):
            capture = _capture(driver, tc_id, statut)
            if capture is not None:
                try:
                    import pytest_html
                    extras = getattr(rapport, "extras", [])
                    contenu = base64.b64encode(capture.read_bytes()).decode()
                    extras.append(pytest_html.extras.png(contenu, name=capture.name))
                    rapport.extras = extras
                except ImportError:
                    pass
        message = ""
        if call.excinfo is not None and statut in ("FAIL", "ERREUR"):
            exc = call.excinfo.value
            premiere_ligne = str(exc).strip().split("\n")[0]
            message = premiere_ligne if statut == "FAIL" else f"{type(exc).__name__}: {premiere_ligne}"
        if statut != "PASS":
            log.error("%s -> %s %s", tc_id, statut, message)
        else:
            log.info("%s -> PASS", tc_id)
        item.config.stash[CLE_RESULTATS].append({
            "id": tc_id,
            "titre": titre,
            "fonctionnalite": getattr(item.module, "FONCTIONNALITE", item.module.__name__),
            "responsable": getattr(item.module, "RESPONSABLE", ""),
            "script": item.location[0],
            "fonction": item.name,
            "statut": statut,
            "duree_s": round(rapport.duration, 2),
            "message": message,
            "capture": str(capture.relative_to(cfg.RACINE_PROJET)) if capture else "",
            "horodatage": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })


# =============================================================================
# 4. Rapport d'exécution (JSON + synthèse console + personnalisation HTML)
# =============================================================================
def _synthese(resultats):
    synthese = {}
    for r in resultats:
        s = synthese.setdefault(r["fonctionnalite"], {"responsable": r["responsable"], "executes": 0,
                                                       "PASS": 0, "FAIL": 0, "ERREUR": 0, "IGNORE": 0})
        s["executes"] += 1
        s[r["statut"]] += 1
    for s in synthese.values():
        s["taux_reussite"] = round(100 * s["PASS"] / s["executes"], 1) if s["executes"] else 0.0
    return synthese


def pytest_sessionfinish(session, exitstatus):
    resultats = session.config.stash.get(CLE_RESULTATS, [])
    if not resultats:
        return
    debut = session.config.stash[CLE_DEBUT]
    contenu = {
        "execution": {
            "debut": debut.strftime("%Y-%m-%d %H:%M:%S"),
            "fin": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "duree_totale_s": round((datetime.now() - debut).total_seconds(), 1),
            "application": cfg.BASE_URL,
            "navigateur": session.config.getoption("--navigateur"),
            "headless": session.config.getoption("--headless"),
            "fichier_log": str(chemin_fichier_log() or ""),
        },
        "synthese": _synthese(resultats),
        "resultats": resultats,
    }
    cfg.DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    horodatage = debut.strftime("%Y%m%d_%H%M%S")
    texte = json.dumps(contenu, ensure_ascii=False, indent=2)
    (cfg.DOSSIER_RESULTATS / f"resultats_automatises_{horodatage}.json").write_text(texte, encoding="utf-8")
    (cfg.DOSSIER_RESULTATS / "resultats_automatises.json").write_text(texte, encoding="utf-8")


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    resultats = config.stash.get(CLE_RESULTATS, [])
    if not resultats:
        return
    tr = terminalreporter
    tr.section("Résultats des cas de test ParaBank")
    for r in resultats:
        tr.write_line(f"{r['id']:<10} {r['statut']:<7} {r['duree_s']:>6.1f} s  {r['titre']}")
        if r["message"]:
            tr.write_line(f"{'':<10} -> {r['message'][:150]}")
    tr.section("Synthèse par fonctionnalité")
    tr.write_line(f"{'Fonctionnalité':<32}{'Exécutés':>9}{'PASS':>6}{'FAIL':>6}{'ERREUR':>8}{'Réussite':>10}")
    total = {"executes": 0, "PASS": 0, "FAIL": 0, "ERREUR": 0}
    for nom, s in _synthese(resultats).items():
        tr.write_line(f"{nom:<32}{s['executes']:>9}{s['PASS']:>6}{s['FAIL']:>6}{s['ERREUR']:>8}"
                      f"{s['taux_reussite']:>9.1f}%")
        for cle in total:
            total[cle] += s[cle]
    taux = 100 * total["PASS"] / total["executes"] if total["executes"] else 0
    tr.write_line(f"{'TOTAL':<32}{total['executes']:>9}{total['PASS']:>6}{total['FAIL']:>6}"
                  f"{total['ERREUR']:>8}{taux:>9.1f}%")
    tr.write_line(f"Captures d'écran : {cfg.DOSSIER_CAPTURES}")
    tr.write_line(f"Journal (log)    : {chemin_fichier_log()}")
    tr.write_line("Résultats JSON   : resultats/resultats_automatises.json")


# --- Personnalisation du rapport HTML (plugin pytest-html) ---------------------
def pytest_html_report_title(report):
    report.title = "Rapport d'exécution - Tests automatisés ParaBank (Selenium WebDriver)"


def pytest_html_results_table_header(cells):
    cells.insert(1, "<th>Cas de test</th>")
    cells.insert(2, "<th>Responsable</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(1, f"<td>{getattr(report, 'cas_de_test', '')}</td>")
    cells.insert(2, f"<td>{getattr(report, 'responsable', '')}</td>")
