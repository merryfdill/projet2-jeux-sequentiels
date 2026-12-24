"""Tests des outils @tool du Projet 2 SANS LLM (appel direct avec .invoke())."""
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.outils_projet2 import (OUTILS_PROJET2, mille_pattes_eps, sous_jeu_nash, ultimatum_eps)


def appeler(outil, **args):
    return json.loads(outil.invoke(args))


def test_noms_et_docstrings():
    noms = [o.name for o in OUTILS_PROJET2]
    assert noms == ["mille_pattes_eps", "ultimatum_eps", "sous_jeu_nash"]
    assert len(set(noms)) == len(noms)
    assert all(len(o.description) > 40 for o in OUTILS_PROJET2)


def test_mille_pattes_eps():
    r = appeler(mille_pattes_eps, n=3)
    assert r["gains"] == [1, 0] and r["chemin"] == ["Stop"] and r["stop_premiere_etape"]
    assert r["nb_noeuds_plan"] == 3 and len(r["plan"]) == 3
    assert appeler(mille_pattes_eps, n=50)["plan"] == "omis (n > 20)"


@pytest.mark.parametrize("n", [0, 201, -5])
def test_mille_pattes_plafonne(n):
    assert "erreur" in appeler(mille_pattes_eps, n=n)


def test_ultimatum_eps():
    assert appeler(ultimatum_eps, total=10, accepte_indifference=True)["offres_eps"] == [0]
    r = appeler(ultimatum_eps, total=10, accepte_indifference=False)
    assert r["offres_eps"] == [1] and r["plans"][0]["gains"] == [9, 1]
    assert appeler(ultimatum_eps, total=10)["offres_eps"] == [0, 1]
    assert "erreur" in appeler(ultimatum_eps, total=1000)


def test_sous_jeu_nash_bataille_des_sexes():
    r = appeler(sous_jeu_nash, A=[[2, 0], [0, 1]], B=[[1, 0], [0, 2]])
    assert len(r["equilibres"]) == 3
    assert [e["type"] for e in r["equilibres"]].count("mixte") == 1


def test_sous_jeu_nash_entrees_invalides():
    assert "erreur" in appeler(sous_jeu_nash, A=[[1, 2]], B=[[1], [2]])           # formes differentes
    assert "erreur" in appeler(sous_jeu_nash, A=[[1] * 7] * 7, B=[[1] * 7] * 7)   # trop grand
