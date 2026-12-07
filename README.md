# Projet de test manuel et automatisé — ParaBank

**ESPRIT School of Business — Classe 3BIS3 — Année universitaire 2026/2027**
Encadrant : Ahmed Ben Mansour
Application testée : <https://parabank.parasoft.com/parabank/index.htm>

Ce dossier contient les scripts d'automatisation (Selenium WebDriver + Python + pytest), l'outil de saisie des tests manuels et ce guide d'exécution sous **Visual Studio Code**.

---

## Répartition du travail

| Étudiant | Fonctionnalité | Script de test | Page Object | Cas de test |
|---|---|---|---|---|
| Iyed Gasmi | F1 – Inscription | `tests/test_01_inscription.py` | `pages/register_page.py` | TC-REG-01 à 05 |
| Hakim Louleb | F2 – Connexion / Déconnexion | `tests/test_02_connexion.py` | `pages/login_page.py` | TC-LOG-01 à 05 |
| Achraf Louati | F3 – Ouverture de compte | `tests/test_03_ouverture_compte.py` | `pages/open_account_page.py` | TC-OPN-01 à 05 |
| Louay Sakli | F4 – Virement | `tests/test_04_virement.py` | `pages/transfer_page.py` | TC-TRF-01 à 05 |

## Contenu du projet

```
projet-tests-parabank/
├── README.md                  ← ce guide
├── requirements.txt           ← bibliothèques à installer (selenium, pytest, pytest-html)
├── pytest.ini                 ← configuration de pytest (logs, rapport HTML)
├── config.py                  ← paramètres : URL, navigateur, délais d'attente, dossiers
├── conftest.py                ← navigateur par test, captures d'écran en cas d'échec, rapport
├── run_all.py                 ← lance les 4 scripts et produit le rapport global
├── saisie_tests_manuels.py    ← outil de saisie des résultats des tests MANUELS
├── cas_de_test.json           ← les 20 cas de test (référentiel commun manuel / automatisé)
├── pages/                     ← Page Objects : sélecteurs et actions de chaque page
│   ├── base_page.py           ← actions communes (ouvrir, saisir, cliquer, attendre)
│   ├── register_page.py       ← F1 Inscription
│   ├── login_page.py          ← F2 Connexion / Déconnexion
│   ├── open_account_page.py   ← F3 Ouverture de compte
│   ├── transfer_page.py       ← F4 Virement
│   └── overview_page.py       ← vue des comptes et détail d'un compte (vérification des soldes)
├── utils/
│   ├── driver_factory.py      ← création du navigateur (Chrome, Firefox ou Edge)
│   ├── data_factory.py        ← données de test (nom d'utilisateur unique à chaque test)
│   └── logger.py              ← journal d'exécution horodaté
├── tests/                     ← UN SCRIPT PAR ÉTUDIANT
│   ├── test_01_inscription.py
│   ├── test_02_connexion.py
│   ├── test_03_ouverture_compte.py
│   └── test_04_virement.py
├── .vscode/                   ← configuration VS Code (onglet Tests + boutons d'exécution)
└── resultats/                 ← créé automatiquement : rapports, captures, logs, JSON
```

---

## 1. Prérequis (à installer une seule fois)

1. **Google Chrome** à jour (menu ⋮ → Aide → À propos de Google Chrome).
2. **Python 3.10 ou plus récent** : <https://www.python.org/downloads/>.
   Pendant l'installation sous Windows, **cochez « Add python.exe to PATH »**.
3. **Visual Studio Code** : <https://code.visualstudio.com/>, puis l'extension **Python** de Microsoft
   (onglet Extensions `Ctrl+Shift+X` → chercher « Python » → *Install*). Elle installe aussi
   *Python Debugger* et *Pylance*.
4. Une connexion Internet (le site ParaBank est en ligne).

Vérification dans un terminal : `python --version` (ou `py --version` sous Windows) doit afficher 3.10 ou plus.

> Il n'est **pas** nécessaire de télécharger `chromedriver` à la main : depuis Selenium 4.6,
> *Selenium Manager* télécharge automatiquement le pilote compatible avec votre Chrome au premier lancement.

## 2. Ouvrir le projet dans VS Code

1. Décompressez l'archive `projet-tests-parabank.zip` (ne travaillez pas directement dans le zip).
2. VS Code → **Fichier → Ouvrir le dossier…** → choisissez le dossier `projet-tests-parabank`
   (celui qui contient `run_all.py`).
3. Si VS Code demande « Faites-vous confiance aux auteurs ? », répondez **Oui**.
4. VS Code propose d'installer les extensions recommandées : acceptez.

## 3. Créer l'environnement virtuel et installer les bibliothèques

**Méthode A (la plus simple, avec la souris)**
1. `Ctrl+Shift+P` → tapez **Python: Create Environment** → **Venv**.
2. Choisissez votre version de Python.
3. Cochez **requirements.txt** puis **OK**. VS Code crée le dossier `.venv` et installe tout.

**Méthode B (dans le terminal)**: menu **Terminal → Nouveau terminal**, puis :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

- macOS / Linux : `python3 -m venv .venv`, puis `source .venv/bin/activate`.
- Si PowerShell refuse `Activate.ps1` (« l'exécution de scripts est désactivée ») :
  `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, puis recommencez.

**Dans les deux cas** : `Ctrl+Shift+P` → **Python: Select Interpreter** → choisissez l'interpréteur
`.venv`. Dans un nouveau terminal, la ligne commence alors par `(.venv)`.

## 4. Exécuter les tests automatisés

Toutes les commandes se tapent dans le terminal de VS Code, **à la racine du projet**.

### 4.1 Les 4 scripts d'un coup (recommandé pour le rapport)

```powershell
python run_all.py
```

Chrome s'ouvre et se ferme une vingtaine de fois (un navigateur neuf par cas de test).
Durée : environ 3 à 6 minutes selon la vitesse du site. À la fin, la console affiche le
résultat de chaque cas et la synthèse par fonctionnalité.

### 4.2 Le script d'un seul étudiant

```powershell
python tests/test_01_inscription.py         # Iyed   - Inscription
python tests/test_02_connexion.py           # Hakim  - Connexion / Déconnexion
python tests/test_03_ouverture_compte.py    # Achraf - Ouverture de compte
python tests/test_04_virement.py            # Louay  - Virement
```

Équivalent avec pytest : `pytest tests/test_04_virement.py`.
Un seul cas de test : `pytest -k tc_trf_04` (le nom de la fonction contient l'identifiant du cas).

### 4.3 Avec les boutons de VS Code

- **Onglet Tests** (icône en forme de fiole, à gauche) : VS Code détecte les 20 tests ;
  cliquez sur ▶ à côté d'un fichier ou d'un test pour l'exécuter, ou sur l'icône de débogage
  pour l'exécuter pas à pas.
- **Exécuter et déboguer** (`Ctrl+Shift+D`) : choisissez une configuration dans la liste
  (« Tous les tests », « F1 Inscription (Iyed Gasmi) », « Tous les tests - mode démo », …)
  puis appuyez sur **F5**. Vous pouvez placer des points d'arrêt (clic à gauche d'un numéro de ligne).

### 4.4 Options utiles

| Option | Effet | Exemple |
|---|---|---|
| `--headless` | exécution sans fenêtre (plus rapide) | `python run_all.py --headless` |
| `--demo` | ralentit chaque action (soutenance) | `python run_all.py --demo` |
| `--navigateur` | `chrome` (défaut), `firefox` ou `edge` | `python run_all.py --navigateur edge` |
| `--captures-toutes` | capture à la fin de chaque test (déjà actif avec `run_all.py`) | `pytest --captures-toutes` |
| `--url` | autre adresse de ParaBank | `pytest --url http://localhost:8080/parabank/` |

## 5. Lire les résultats

Tout est enregistré dans le dossier **`resultats/`** :

| Fichier | Contenu |
|---|---|
| `rapport_global.html` (ou `rapport_<fonctionnalité>.html`) | rapport HTML : statut, durée, détail des erreurs et captures d'écran. Ouvrez-le dans Chrome (clic droit → *Reveal in File Explorer*, puis double-clic). |
| `captures/TC-XXX-NN_FAIL_*.png` | capture prise automatiquement au moment de l'échec |
| `captures/TC-XXX-NN_PASS_*.png` | capture « preuve » de fin de test (avec `run_all.py`) |
| `logs/execution_*.log` | journal horodaté de chaque action (saisies, clics, vérifications) |
| `resultats_automatises.json` | résultats détaillés (servent à compléter le rapport écrit) |

**Comment interpréter un statut ?**
- **PASS** : l'application se comporte comme attendu.
- **FAIL** : une assertion est fausse, l'application ne respecte pas le résultat attendu.
  C'est une **anomalie de ParaBank** à documenter dans un rapport d'anomalie (ce n'est pas une erreur du script).
  La capture d'écran et le message affiché dans la console servent de preuve.
- **ERREUR** : le test n'a pas pu aller au bout (site indisponible, réseau lent, élément introuvable).
  Relancez le test ; si l'erreur persiste, consultez la section Dépannage.

## 6. Exécuter et enregistrer les tests manuels

```powershell
python saisie_tests_manuels.py
```

1. Choisissez votre fonctionnalité (1 à 4) et indiquez votre nom.
2. Pour chaque cas, l'outil affiche les préconditions, les étapes, les données et le résultat attendu.
3. Exécutez le cas **à la main** dans Chrome sur <https://parabank.parasoft.com/parabank/index.htm>.
   Créez vos propres comptes de test avec des noms d'utilisateur uniques (ex. `iyed1207a`).
4. Répondez `P` (PASS) ou `F` (FAIL) et décrivez ce que vous avez observé. En cas de FAIL,
   donnez un titre à l'anomalie et sa sévérité.
5. Les réponses sont enregistrées au fur et à mesure dans `resultats/resultats_manuels.json`.
   Le temps passé sur chaque cas est mesuré pour comparer l'effort manuel et l'effort automatisé.
   Synthèse : `python saisie_tests_manuels.py --synthese`.

Pensez à faire vos propres captures d'écran des anomalies (touche `Windows + Maj + S`).

## 7. Envoyer les résultats pour finaliser le rapport

Quand les tests automatisés **et** manuels ont été exécutés, compressez le dossier `resultats`
(clic droit → *Envoyer vers* → *Dossier compressé*) et transmettez l'archive : elle contient tout
ce qu'il faut pour remplir les tableaux de résultats, les taux de réussite, la comparaison
manuel / automatisé et les captures du rapport.

## 8. Démonstration pendant la soutenance

- `python run_all.py --demo` : exécution ralentie, Chrome visible, idéale pour la présentation.
- Pour montrer un seul script : configuration « F1 Inscription (Iyed Gasmi) » dans
  *Exécuter et déboguer*, puis **F5**.
- Ouvrez ensuite `resultats/rapport_global.html` pour montrer le rapport et les captures.

## 9. Dépannage

| Problème | Solution |
|---|---|
| `'python' n'est pas reconnu…` | Réinstallez Python en cochant « Add python.exe to PATH », ou utilisez `py` à la place de `python`. |
| `Activate.ps1 ne peut pas être chargé` | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, ou utilisez l'invite `cmd` avec `.venv\Scripts\activate.bat`. |
| `ModuleNotFoundError: No module named 'selenium'` | L'interpréteur `.venv` n'est pas sélectionné ou `pip install -r requirements.txt` n'a pas été fait (section 3). |
| `SessionNotCreatedException` ou échec du téléchargement du pilote | Mettez Chrome à jour. Si le réseau (école, entreprise) bloque le téléchargement automatique, téléchargez `chromedriver` de la même version que Chrome sur <https://googlechromelabs.github.io/chrome-for-testing/>, puis dans le terminal : `$env:CHROMEDRIVER="C:\chemin\vers\chromedriver.exe"` avant de relancer. |
| Tous les tests en ERREUR avec « An internal error has occurred » dès l'inscription | Le site public ParaBank est momentanément indisponible ou surchargé : réessayez plus tard. |
| `TimeoutException` (site lent) | Augmentez le délai d'attente : `$env:ATTENTE_MAX="40"` puis relancez. |
| Bandeau « Chrome est contrôlé par un logiciel de test automatisé » | Normal : c'est Selenium qui pilote le navigateur. |
| Une fenêtre Chrome reste ouverte après un arrêt forcé (`Ctrl+C`) | Fermez-la à la main ; elle n'a pas d'effet sur les exécutions suivantes. |
