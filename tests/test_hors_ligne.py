
import json

from agent_tj_sma import (
    ETIQUETTE_SCRIPTE,
    FauxModele,
    executer_agent,
)


def test_agent_appelle_resoudre_arbre():
    """L'agent doit appeler l'outil de résolution du jeu d'entrée."""
    modele = FauxModele([
        {
            "name": "resoudre_arbre",
            "args": {"nom_jeu": "jeu_entree"},
        }
    ])

    resultat = executer_agent("Résous le jeu d'entrée.", llm=modele)

    assert resultat["outil_appele"] is True
    assert len(resultat["appels"]) == 1
    assert resultat["appels"][0]["nom"] == "resoudre_arbre"

    sortie = json.loads(resultat["appels"][0]["resultat"])
    assert sortie["gains"] == [2, 2]


def test_agent_appelle_stackelberg():
    """L'agent doit transmettre les bons paramètres à Stackelberg."""
    modele = FauxModele([
        {
            "name": "stackelberg",
            "args": {"a": 100, "b": 1, "c": 10},
        }
    ])

    resultat = executer_agent("Résous le duopole de Stackelberg.", llm=modele)

    assert resultat["outil_appele"] is True
    assert resultat["appels"][0]["nom"] == "stackelberg"
    assert resultat["appels"][0]["args"] == {
        "a": 100, "b": 1, "c": 10
    }

    sortie = json.loads(resultat["appels"][0]["resultat"])
    assert sortie["q_meneur"] == 45


def test_agent_recupere_resultat_outil():
    """Le résultat de l'outil doit être transmis au modèle."""
    modele = FauxModele([
        {
            "name": "resoudre_arbre",
            "args": {"nom_jeu": "jeu_entree"},
        }
    ])

    resultat = executer_agent("Résous le jeu.", llm=modele)

    assert resultat["outil_appele"] is True
    assert "Resultat de l'outil" in resultat["reponse"]
    assert '"gains": [2, 2]' in resultat["reponse"]


def test_agent_rappelle_modele_sans_appel_outil():
    """L'agent doit rappeler le modèle s'il n'utilise aucun outil."""
    modele = FauxModele()

    resultat = executer_agent(
        "Résous un jeu.",
        llm=modele,
        max_tours=4,
        max_rappels=2,
    )

    assert resultat["outil_appele"] is False
    assert resultat["rappels"] == 2
    assert resultat["tours"] == 3


def test_agent_gere_un_outil_inconnu():
    """Un outil inconnu doit produire un résultat d'erreur."""
    modele = FauxModele([
        {
            "name": "outil_inexistant",
            "args": {},
        }
    ])

    resultat = executer_agent("Test outil inconnu.", llm=modele)

    assert resultat["outil_appele"] is True
    assert resultat["appels"][0]["nom"] == "outil_inexistant"

    sortie = json.loads(resultat["appels"][0]["resultat"])
    assert "erreur" in sortie
    assert sortie["erreur"] == "outil inconnu"


def test_agent_respecte_max_tours():
    """La boucle ne doit pas dépasser le nombre maximal de tours."""
    modele = FauxModele()

    resultat = executer_agent(
        "Résous un jeu.",
        llm=modele,
        max_tours=2,
        max_rappels=5,
    )

    assert resultat["tours"] == 2
    assert resultat["rappels"] == 2


def test_reponse_faux_modele_etiquetee():
    """Toute réponse du faux modèle doit porter l'étiquette scriptée."""
    modele = FauxModele([
        {
            "name": "resoudre_arbre",
            "args": {"nom_jeu": "jeu_entree"},
        }
    ])

    resultat = executer_agent("Résous le jeu.", llm=modele)

    assert resultat["scripte"] is True
    assert resultat["reponse"].startswith(ETIQUETTE_SCRIPTE)
