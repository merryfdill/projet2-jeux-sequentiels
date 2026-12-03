
import pytest

from src.jeux import stackelberg, backward_induction_tous


# --------------------------------------------------
# Tests complémentaires de Stackelberg
# --------------------------------------------------

def test_stackelberg_autres_parametres():
    """Vérifie les formules analytiques avec d'autres paramètres."""

    resultat = stackelberg(120, 2, 20, verifier=False)

    assert resultat["q_meneur"] == pytest.approx(25)
    assert resultat["q_suiveur"] == pytest.approx(12.5)
    assert resultat["Q"] == pytest.approx(37.5)
    assert resultat["prix"] == pytest.approx(45)
    assert resultat["profit_meneur"] == pytest.approx(625)
    assert resultat["profit_suiveur"] == pytest.approx(312.5)

    assert "verification_grille" not in resultat


def test_stackelberg_verification_grille_personnalisee():
    """Vérifie la concordance avec une grille personnalisée."""

    resultat = stackelberg(
        120, 2, 20,
        verifier=True,
        pas_meneur=5,
        pas_suiveur=2.5
    )

    verification = resultat["verification_grille"]

    assert verification["q_meneur_grille"] == pytest.approx(25)
    assert verification["q_suiveur_grille"] == pytest.approx(12.5)
    assert verification["coincide"] is True


@pytest.mark.parametrize(
    "a, b, c",
    [
        (10, 1, 10),    # a égal à c
        (5, 1, 10),     # a inférieur à c
        (100, 0, 10),   # b nul
        (100, -1, 10),  # b négatif
    ]
)
def test_stackelberg_rejette_parametres_invalides(a, b, c):
    """Vérifie le contrôle des paramètres économiques."""

    with pytest.raises(ValueError):
        stackelberg(a, b, c)


# --------------------------------------------------
# Tests complémentaires des égalités
# --------------------------------------------------

def test_backward_induction_tous_prefere_une_action():
    """Vérifie le départage d'une égalité avec prefere."""

    arbre = {
        "joueur": 0,
        "actions": {
            "Gauche": {"gains": [5, 2]},
            "Droite": {"gains": [5, 4]}
        }
    }

    solutions = backward_induction_tous(
        arbre,
        prefere=["Droite"]
    )

    assert len(solutions) == 1
    assert solutions[0]["plan"]["racine"] == "Droite"
    assert solutions[0]["gains"] == [5, 4]


def test_backward_induction_tous_limite_nombre_de_plans():
    """Vérifie la protection contre une explosion du nombre de plans."""

    arbre = {
        "joueur": 0,
        "actions": {
            "A": {
                "joueur": 1,
                "actions": {
                    "A1": {"gains": [0, 1]},
                    "A2": {"gains": [0, 1]}
                }
            },
            "B": {
                "joueur": 1,
                "actions": {
                    "B1": {"gains": [0, 2]},
                    "B2": {"gains": [0, 2]}
                }
            }
        }
    }

    with pytest.raises(ValueError):
        backward_induction_tous(arbre, max_plans=3)
