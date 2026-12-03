
import json
import pytest

from agent_tj_sma import resoudre_arbre, stackelberg


# ==========================================
# Tests de l'outil resoudre_arbre
# ==========================================

def test_resoudre_jeu_entree():
    resultat = json.loads(
        resoudre_arbre.invoke({"nom_jeu": "jeu_entree"})
    )

    assert resultat["gains"] == [2, 2]
    assert resultat["plan"]["racine"] == "Entrer"
    assert resultat["chemin"] == ["Entrer", "Accepter"]


def test_resoudre_mille_pattes():
    resultat = json.loads(
        resoudre_arbre.invoke({
            "nom_jeu": "mille_pattes",
            "n_etapes": 5
        })
    )

    assert resultat["gains"] == [1, 0]
    assert resultat["chemin"] == ["Stop"]
    assert len(resultat["plan"]) == 5


def test_resoudre_tous_les_plans_optimaux():
    arbre = {
        "joueur": 0,
        "actions": {
            "G": {"gains": [1, 0]},
            "D": {"gains": [1, 5]}
        }
    }

    resultat = json.loads(
        resoudre_arbre.invoke({
            "arbre_json": json.dumps(arbre),
            "tous_les_plans": True
        })
    )

    assert resultat["nb_plans"] == 2
    assert resultat["plans"][0]["plan"]["racine"] == "G"
    assert resultat["plans"][1]["plan"]["racine"] == "D"


def test_resoudre_jeu_inconnu():
    resultat = json.loads(
        resoudre_arbre.invoke({"nom_jeu": "jeu_inexistant"})
    )

    assert "erreur" in resultat


def test_resoudre_arbre_invalide():
    arbre = {
        "joueur": 3,
        "actions": {"A": {"gains": [1, 2]}}
    }

    resultat = json.loads(
        resoudre_arbre.invoke({
            "arbre_json": json.dumps(arbre)
        })
    )

    assert "erreur" in resultat


def test_resoudre_mille_pattes_n_invalide():
    resultat = json.loads(
        resoudre_arbre.invoke({
            "nom_jeu": "mille_pattes",
            "n_etapes": 51
        })
    )

    assert "erreur" in resultat


# ==========================================
# Tests de l'outil stackelberg
# ==========================================

def test_stackelberg_resultats():
    resultat = json.loads(
        stackelberg.invoke({
            "a": 100,
            "b": 1,
            "c": 10
        })
    )

    assert resultat["q_meneur"] == pytest.approx(45)
    assert resultat["q_suiveur"] == pytest.approx(22.5)
    assert resultat["Q"] == pytest.approx(67.5)
    assert resultat["prix"] == pytest.approx(32.5)
    assert resultat["profit_meneur"] == pytest.approx(1012.5)
    assert resultat["profit_suiveur"] == pytest.approx(506.25)


def test_stackelberg_verification_grille():
    resultat = json.loads(
        stackelberg.invoke({
            "a": 100,
            "b": 1,
            "c": 10
        })
    )

    verification = resultat["verification_grille"]

    assert verification["coincide"] is True
    assert verification["q_meneur_grille"] == pytest.approx(45)
    assert verification["q_suiveur_grille"] == pytest.approx(22.5)


@pytest.mark.parametrize(
    "arguments",
    [
        {"a": 10, "b": 1, "c": 10},
        {"a": 100, "b": 0, "c": 10},
        {"a": 100, "b": -1, "c": 10},
        {"a": 1001, "b": 1, "c": 10},
    ]
)
def test_stackelberg_parametres_invalides(arguments):
    resultat = json.loads(stackelberg.invoke(arguments))

    assert "erreur" in resultat


def test_stackelberg_argument_mauvais_type():
    resultat = json.loads(
        stackelberg.invoke({
            "a": "abc",
            "b": 1,
            "c": 10
        })
    )

    assert "erreur" in resultat
