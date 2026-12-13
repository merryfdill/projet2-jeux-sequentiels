"""Tests hors ligne de src/agents_llm.py.
TOUTES les sorties de modele ci-dessous sont SCRIPTEES (faux modele) : elles prouvent que la
mecanique fonctionne, pas la qualite d'un LLM."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.agents_llm import (N_MAX_PARTIES, analyser_entree, analyser_ultimatum, extraire_choix,
                            jouer_entree, jouer_n_parties, jouer_ultimatum, modele_ollama,
                            modele_scripte, modele_scripte_roles)

VALIDES = ["ACCEPTER", "COMBATTRE"]


@pytest.mark.parametrize("texte,attendu", [
    ("Je partage.\nCHOIX : ACCEPTER", ("ACCEPTER", False)),
    ("choix: accepter", ("ACCEPTER", False)),
    ("CHOIX : **COMBATTRE**", ("COMBATTRE", False)),
    ("D'abord ACCEPTER.\nCHOIX : ACCEPTER\nPuis\nCHOIX : COMBATTRE", ("COMBATTRE", False)),  # derniere ligne
    ("Je n'ai pas de format", ("COMBATTRE", True)),                                          # defaut
    ("CHOIX : PEUTETRE", ("COMBATTRE", True)),                                               # valeur invalide
    ("", ("COMBATTRE", True)),
])
def test_extraire_choix(texte, attendu):
    assert extraire_choix(texte, VALIDES, "COMBATTRE") == attendu


def test_extraire_choix_nombres():
    valides = [str(i) for i in range(11)]
    assert extraire_choix("CHOIX : 3", valides, "5") == ("3", False)
    assert extraire_choix("CHOIX : 3 unites", valides, "5") == ("3", False)
    assert extraire_choix("CHOIX : 3,5", valides, "5") == ("5", True)     # non entier
    assert extraire_choix("CHOIX : 12", valides, "5") == ("5", True)      # hors bornes


def test_partie_entree_scriptee():
    p = jouer_entree(modele_scripte(["Je partage.\nCHOIX : ACCEPTER"]), "rationnelle", "scripte")
    assert p["decision"] == "ACCEPTER" and p["gains"] == [2, 2] and not p["par_defaut"]
    q = jouer_entree(modele_scripte(["Sans format"]), "agressive", "scripte")
    assert q["decision"] == "COMBATTRE" and q["par_defaut"]


def test_partie_ultimatum_scriptee():
    llm = modele_scripte_roles({"tu es le PROPOSANT": ["Presque tout.\nCHOIX : 1"],
                                "tu es le REPONDANT": ["OK.\nCHOIX : ACCEPTER"]})
    p = jouer_ultimatum(llm, total=10, nom_modele="scripte")
    assert (p["offre"], p["decision"], p["gains"]) == (1, "ACCEPTER", [9, 1])
    assert not p["defaut_proposant"] and not p["defaut_repondant"]


def test_ultimatum_refus_et_defauts():
    llm = modele_scripte_roles({"tu es le PROPOSANT": ["Sans format"],
                                "tu es le REPONDANT": ["CHOIX : REFUSER"]})
    p = jouer_ultimatum(llm, total=10)
    assert p["offre"] == 5 and p["defaut_proposant"]             # defaut = total // 2
    assert p["gains"] == [0, 0]


def test_analyses():
    llm = modele_scripte_roles({"tu es le PROPOSANT": ["CHOIX : 0", "CHOIX : 5", "Rien"],
                                "tu es le REPONDANT": ["CHOIX : ACCEPTER", "CHOIX : REFUSER", "CHOIX : ACCEPTER"]})
    parties = jouer_n_parties(jouer_ultimatum, 3, lambda i: llm, nom_modele="scripte")
    r = analyser_ultimatum(parties)
    assert r["n"] == 3 and r["offres_eps"] == [0, 1]
    assert r["repartition_offres"] == {0: 1, 5: 2}
    assert r["taux_defaut_proposant"] == pytest.approx(1 / 3)
    assert r["taux_refus_offre_positive"] == pytest.approx(0.5)  # offres 5 et 5 : un refus sur deux

    entree = jouer_n_parties(jouer_entree, 3, lambda i: modele_scripte(
        ["CHOIX : ACCEPTER", "CHOIX : COMBATTRE", "CHOIX : ACCEPTER"][i:i + 1]))
    e = analyser_entree(entree)
    assert e["f_accepter"] == pytest.approx(2 / 3)
    assert e["gain_moyen_E"] == pytest.approx(2 * e["f_accepter"] - e["f_combattre"])  # formule du sujet


def test_plafond_parties_et_personnalite():
    with pytest.raises(ValueError):
        jouer_n_parties(jouer_entree, N_MAX_PARTIES + 1, lambda i: modele_scripte(["CHOIX : ACCEPTER"]))
    with pytest.raises(ValueError):
        jouer_entree(modele_scripte(["x"]), personnalite="inconnue")


def test_modele_ollama_s_instancie_sans_serveur():
    llm = modele_ollama("llama3.1", seed=1)         # pas d'appel reseau a la creation
    assert "127.0.0.1" in str(llm.base_url)
