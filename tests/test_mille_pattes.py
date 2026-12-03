
import pytest

from src.jeux import (
    mille_pattes,
    resoudre_mille_pattes,
    backward_induction_tous,
)


def test_mille_pattes_3_structure_arbre():
    """Vérifie la structure exacte du jeu à 3 étapes."""

    arbre = mille_pattes(3)

    arbre_attendu = {
        "joueur": 0,
        "actions": {
            "Stop": {"gains": [1, 0]},
            "Continuer": {
                "joueur": 1,
                "actions": {
                    "Stop": {"gains": [0, 2]},
                    "Continuer": {
                        "joueur": 0,
                        "actions": {
                            "Stop": {"gains": [3, 1]},
                            "Continuer": {"gains": [2, 4]},
                        },
                    },
                },
            },
        },
    }

    assert arbre == arbre_attendu


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10, 50, 200])
def test_mille_pattes_resolution_plusieurs_n(n):
    """Vérifie la solution théorique pour plusieurs nombres d'étapes."""

    resultat = resoudre_mille_pattes(n)

    assert resultat["chemin"] == ["Stop"]
    assert resultat["gains"] == [1, 0]
    assert resultat["stop_premiere_etape"] is True


def test_mille_pattes_plan_complet():
    """Vérifie que Stop est choisi à tous les nœuds, même hors chemin."""

    n = 3
    resultat = resoudre_mille_pattes(n)

    plan_attendu = {
        "racine": "Stop",
        "racine/Continuer": "Stop",
        "racine/Continuer/Continuer": "Stop",
    }

    assert resultat["plan"] == plan_attendu


def test_mille_pattes_un_seul_plan_optimal():
    """Vérifie l'unicité du plan optimal pour n=3."""

    arbre = mille_pattes(3)
    solutions = backward_induction_tous(arbre)

    assert len(solutions) == 1
    assert solutions[0]["gains"] == [1, 0]


@pytest.mark.parametrize("n", [0, -1, 201, 2.5, True])
def test_mille_pattes_rejette_n_invalide(n):
    """Vérifie le rejet des valeurs de n invalides."""

    with pytest.raises(ValueError):
        mille_pattes(n)
