"""Tests S6 : mesures hors defaut, recalcul des tableaux et coherence des gains du jeu d'entree."""
import shutil

import pytest

pytest.importorskip("langchain_core")

from src import experiences as exp  # noqa: E402
from src.agents_llm import GAINS_ENTREE, analyser_ultimatum  # noqa: E402
from src.jeux import jeu_entree, stackelberg  # noqa: E402


def _partie(offre, decision, defaut_p=False, defaut_r=False):
    gains = [10 - offre, offre] if decision == "ACCEPTER" else [0, 0]
    return {"offre": offre, "decision": decision, "gains": gains,
            "defaut_proposant": defaut_p, "defaut_repondant": defaut_r}


def test_gains_du_jeu_entree_identiques_dans_les_deux_modules():
    actions = jeu_entree()["actions"]["Entrer"]["actions"]
    assert tuple(actions["Accepter"]["gains"]) == GAINS_ENTREE["ACCEPTER"]
    assert tuple(actions["Combattre"]["gains"]) == GAINS_ENTREE["COMBATTRE"]


def test_ultimatum_hors_defaut_filtre_chaque_role():
    r = analyser_ultimatum([_partie(1, "ACCEPTER"), _partie(5, "REFUSER", defaut_p=True),
                            _partie(1, "REFUSER", defaut_r=True)])
    assert r["n_offres_lues"] == 2 and r["offre_moyenne_hors_defaut"] == 1
    assert r["freq_offre_eps_hors_defaut"] == 1
    assert r["n_reponses_lues"] == 2 and r["taux_refus_hors_defaut"] == pytest.approx(0.5)


def test_ultimatum_tout_par_defaut():
    r = analyser_ultimatum([_partie(5, "REFUSER", True, True)])
    assert r["offre_moyenne_hors_defaut"] is None and r["taux_refus_hors_defaut"] is None


def test_recalculer_redonne_les_tableaux_du_depot(tmp_path):
    """Les tableaux du depot viennent bien des parties enregistrees (sans Ollama)."""
    (tmp_path / "resultats").mkdir()
    for nom in ["parties_entree.csv", "parties_ultimatum.csv"]:
        shutil.copy(exp.RACINE / "resultats" / nom, tmp_path / "resultats" / nom)
    exp.recalculer(racine=tmp_path)
    for nom in ["tableau_entree.csv", "tableau_ultimatum.csv",
                "tableau_ultimatum_hors_defaut.csv", "tableaux.md"]:
        lire = lambda d: (d / "resultats" / nom).read_text(encoding="utf-8")
        assert lire(tmp_path) == lire(exp.RACINE)


@pytest.mark.parametrize("a, b, c", [(100, 1, 10), (50, 2, 10), (30, 0.5, 6), (12, 1, 10),
                                     (10.3, 1, 10), (1000, 0.01, 0)])
def test_grille_stackelberg_retrouve_la_formule(a, b, c):
    """La grille s'adapte a la taille du marche (avant : fausse pour les petits marches)."""
    r = stackelberg(a, b, c)
    g = r["verification_grille"]
    assert g["q_meneur_grille"] == pytest.approx(r["q_meneur"], rel=1e-4)
    assert g["q_suiveur_grille"] == pytest.approx(r["q_suiveur"], rel=1e-4)
    assert g["gains_grille"][0] == pytest.approx(r["profit_meneur"], rel=1e-4)
