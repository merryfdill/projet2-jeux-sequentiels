"""Tests S4 : validation des arbres (partie Quant)."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.jeux import (backward_induction, backward_induction_tous, jeu_entree,
                      mille_pattes, valider_arbre)


def test_valider_jeu_entree():
    assert valider_arbre(jeu_entree()) == {"noeuds": 5, "feuilles": 3, "profondeur": 3}


def test_valider_mille_pattes():
    assert valider_arbre(mille_pattes(10))["profondeur"] == 11


@pytest.mark.parametrize("arbre", [
    [],                                                                  # pas un dict
    {"joueur": 0},                                                       # ni gains ni actions
    {"gains": [1]},                                                      # un seul gain
    {"gains": [1, "a"]},                                                 # gain non numerique
    {"gains": [1, float("nan")]},                                        # gain non fini
    {"joueur": 2, "actions": {"a": {"gains": [0, 0]}}},                  # joueur inconnu
    {"joueur": 0, "actions": {}},                                        # aucune action
    {"joueur": 0, "actions": {"a/b": {"gains": [0, 0]}}},                # '/' interdit
    {"joueur": 0, "gains": [0, 0], "actions": {"a": {"gains": [0, 0]}}}, # noeud ambigu
    {"sous_jeu": {"A": [[1, 2]], "B": [[1], [2]]}},                      # formes differentes
    {"sous_jeu": {"A": [[1, 2], [3]], "B": [[1, 2], [3, 4]]}},           # matrice non rectangulaire
])
def test_arbres_invalides_rejetes(arbre):
    with pytest.raises(ValueError):
        valider_arbre(arbre)


def test_plafonds():
    arbre = {"joueur": 0, "actions": {f"a{i}": {"gains": [0, 0]} for i in range(10)}}
    with pytest.raises(ValueError):
        valider_arbre(arbre, max_noeuds=5)
    with pytest.raises(ValueError):
        valider_arbre(mille_pattes(20), profondeur_max=10)


def test_les_solveurs_valident_l_arbre():
    for f in (backward_induction, backward_induction_tous):
        with pytest.raises(ValueError):
            f({"joueur": 0, "actions": {"a/b": {"gains": [0, 0]}}})
