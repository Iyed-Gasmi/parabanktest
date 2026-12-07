"""
Outil de saisie des résultats des TESTS MANUELS.

Principe : vous exécutez chaque cas de test À LA MAIN dans votre navigateur
(en suivant les étapes affichées), puis vous saisissez ici ce que vous avez
observé et le statut PASS/FAIL. Les résultats sont enregistrés au fur et à
mesure dans resultats/resultats_manuels.json (rien n'est perdu si vous arrêtez).
Le temps passé sur chaque cas est mesuré automatiquement : il sert à comparer
l'effort du test manuel et celui du test automatisé dans le rapport.

Utilisation (depuis la racine du projet) :
  python saisie_tests_manuels.py              choisir une fonctionnalité puis saisir
  python saisie_tests_manuels.py --synthese   afficher seulement la synthèse
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CATALOGUE = RACINE / "cas_de_test.json"
FICHIER_RESULTATS = RACINE / "resultats" / "resultats_manuels.json"
SEVERITES = {"1": "Critique", "2": "Majeure", "3": "Mineure"}


def charger_resultats() -> dict:
    if FICHIER_RESULTATS.exists():
        return json.loads(FICHIER_RESULTATS.read_text(encoding="utf-8"))
    return {"cas": {}}


def sauvegarder(resultats: dict):
    FICHIER_RESULTATS.parent.mkdir(parents=True, exist_ok=True)
    FICHIER_RESULTATS.write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")


def afficher_synthese(catalogue: dict, resultats: dict):
    print("\n" + "=" * 78)
    print(f"{'Fonctionnalité':<30}{'Prévus':>7}{'Exécutés':>9}{'PASS':>6}{'FAIL':>6}{'Réussite':>11}")
    print("-" * 78)
    for f in catalogue["fonctionnalites"]:
        nom = f"{f['code']} - {f['nom']}"
        ids = [c["id"] for c in catalogue["cas_de_test"] if c["fonctionnalite"] == nom]
        faits = [resultats["cas"][i] for i in ids if i in resultats["cas"]]
        nb_pass = sum(1 for r in faits if r["statut"] == "PASS")
        taux = f"{100 * nb_pass / len(faits):.0f} %" if faits else "-"
        print(f"{nom:<30}{len(ids):>7}{len(faits):>9}{nb_pass:>6}{len(faits) - nb_pass:>6}{taux:>11}")
    print("=" * 78)
    print(f"Fichier : {FICHIER_RESULTATS}")


def saisir_cas(cas: dict, resultats: dict, testeur: str) -> bool:
    """Affiche un cas de test puis enregistre le résultat saisi. Retourne False pour quitter."""
    print("\n" + "#" * 78)
    print(f"{cas['id']} - {cas['titre']}   [{cas['fonctionnalite']} | priorité {cas['priorite']}]")
    print(f"Technique      : {cas['technique']}")
    print(f"Préconditions  : {cas['preconditions']}")
    print("Étapes :")
    for i, etape in enumerate(cas["etapes"], 1):
        print(f"   {i}. {etape}")
    print(f"Données        : {cas['donnees']}")
    print(f"Résultat attendu : {cas['resultat_attendu']}")
    if cas["id"] in resultats["cas"]:
        ancien = resultats["cas"][cas["id"]]
        print(f"(Déjà saisi : {ancien['statut']} - {ancien['resultat_observe']})")
    debut = time.time()
    print("\n-> Exécutez le cas dans le navigateur, puis répondez.")
    statut = ""
    while statut not in ("P", "F", "S", "Q"):
        statut = input("Statut ? [P] PASS  [F] FAIL  [S] passer ce cas  [Q] quitter : ").strip().upper()
    if statut == "Q":
        return False
    if statut == "S":
        return True
    observe = input("Résultat observé (Entrée = conforme au résultat attendu) : ").strip()
    if not observe:
        observe = "Conforme au résultat attendu." if statut == "P" else "Non conforme (voir anomalie)."
    enregistrement = {
        "statut": "PASS" if statut == "P" else "FAIL",
        "resultat_observe": observe,
        "testeur": testeur,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "duree_s": round(time.time() - debut),
    }
    if statut == "F":
        enregistrement["anomalie_titre"] = input("Titre court de l'anomalie : ").strip()
        choix = ""
        while choix not in SEVERITES:
            choix = input("Sévérité ? [1] Critique  [2] Majeure  [3] Mineure : ").strip()
        enregistrement["severite"] = SEVERITES[choix]
    resultats["cas"][cas["id"]] = enregistrement
    sauvegarder(resultats)
    print(f"Enregistré : {cas['id']} = {enregistrement['statut']}")
    return True


def main():
    catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    resultats = charger_resultats()
    if "--synthese" in sys.argv:
        afficher_synthese(catalogue, resultats)
        return
    print("Saisie des résultats des tests manuels - ParaBank")
    for i, f in enumerate(catalogue["fonctionnalites"], 1):
        print(f"  {i}. {f['code']} - {f['nom']} ({f['responsable']})")
    print("  T. Toutes les fonctionnalités")
    choix = ""
    while choix not in ("1", "2", "3", "4", "T"):
        choix = input("Votre choix : ").strip().upper()
    if choix == "T":
        selection = catalogue["cas_de_test"]
        testeur = input("Nom du testeur : ").strip() or "Équipe"
    else:
        f = catalogue["fonctionnalites"][int(choix) - 1]
        selection = [c for c in catalogue["cas_de_test"] if c["fonctionnalite"] == f"{f['code']} - {f['nom']}"]
        testeur = input(f"Nom du testeur [{f['responsable']}] : ").strip() or f["responsable"]
    for cas in selection:
        if not saisir_cas(cas, resultats, testeur):
            break
    afficher_synthese(catalogue, resultats)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSaisie interrompue : les résultats déjà saisis sont enregistrés.")
