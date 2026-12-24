"""
src/outils_projet2.py - Outils @tool du Projet 2 (S6) : mille-pattes, ultimatum, sous-jeu simultane.

Les outils appellent les fonctions pures de src/jeux.py (une seule source de calcul), ont des types
annotes, une docstring claire, une sortie JSON (chaine) et des parametres plafonnes. Ils recoivent
des DONNEES (nombres, matrices), jamais du code : aucun eval()/exec().
Branchement a l'agent du cours : OUTILS_PROJET2 est une liste a ajouter aux outils de l'agent.
"""
import json
from typing import List, Optional

from langchain_core.tools import tool

from src import jeux

N_MAX_MILLE_PATTES = 200
TOTAL_MAX_ULTIMATUM = 100
TAILLE_MAX_MATRICE = 6


def _sortie(donnees):
    return json.dumps(jeux._json(donnees), ensure_ascii=False)


def _erreur(message):
    return json.dumps({"erreur": str(message)}, ensure_ascii=False)


@tool
def mille_pattes_eps(n: int = 3) -> str:
    """Resout le jeu du mille-pattes a n etapes (n entre 1 et 200) par induction a rebours.

    A chaque etape, le joueur qui decide choisit Stop ou Continuer. Retourne un JSON avec les gains
    a l'equilibre parfait en sous-jeux, le chemin joue, si Stop est predit des la premiere etape,
    et le plan complet (une action par noeud, y compris hors du chemin joue) quand n <= 20."""
    try:
        n = int(n)
        if not (1 <= n <= N_MAX_MILLE_PATTES):
            raise ValueError(f"n doit etre entre 1 et {N_MAX_MILLE_PATTES}")
        sol = jeux.resoudre_mille_pattes(n)
    except (TypeError, ValueError) as e:
        return _erreur(e)
    return _sortie({"n": n, "gains": sol["gains"], "chemin": sol["chemin"],
                    "stop_premiere_etape": sol["stop_premiere_etape"],
                    "nb_noeuds_plan": len(sol["plan"]),
                    "plan": sol["plan"] if n <= 20 else "omis (n > 20)"})


@tool
def ultimatum_eps(total: int = 10, accepte_indifference: Optional[bool] = None) -> str:
    """Equilibre parfait en sous-jeux du jeu de l'ultimatum (partage de `total` unites, entier de 1 a 100).

    accepte_indifference : true si le repondant accepte quand il est indifferent (offre 0),
    false s'il refuse (offre de 1 unite), null pour obtenir tous les equilibres.
    Retourne un JSON : offres d'equilibre, gains, nombre de plans."""
    try:
        total = int(total)
        if not (1 <= total <= TOTAL_MAX_ULTIMATUM):
            raise ValueError(f"total doit etre entre 1 et {TOTAL_MAX_ULTIMATUM}")
        r = jeux.ultimatum(total, accepte_indifference)
    except (TypeError, ValueError) as e:
        return _erreur(e)
    plans = [{"offre": int(p["chemin"][0].split("_")[1]), "gains": p["gains"],
              "action_repondant_a_offre_0": p["plan"]["racine/offre_0"]} for p in r["plans"]]
    return _sortie({"total": total, "accepte_indifference": accepte_indifference,
                    "offres_eps": r["offres_eps"], "nb_plans": r["nb_plans"], "plans": plans})


@tool
def sous_jeu_nash(A: List[List[float]], B: List[List[float]]) -> str:
    """Equilibres de Nash (purs et mixtes) d'un jeu a deux joueurs en forme normale.

    A = gains du joueur 1 (lignes), B = gains du joueur 2 (colonnes), memes dimensions, au plus 6 x 6.
    Indices a partir de 0. Retourne un JSON : liste des equilibres (x, y, gains, type), gains du
    premier equilibre et strategies eliminees par dominance."""
    try:
        if not (isinstance(A, list) and isinstance(B, list) and A and B):
            raise ValueError("A et B doivent etre des matrices non vides")
        if len(A) > TAILLE_MAX_MATRICE or len(A[0]) > TAILLE_MAX_MATRICE:
            raise ValueError(f"taille maximale : {TAILLE_MAX_MATRICE} x {TAILLE_MAX_MATRICE}")
        jeux.valider_arbre({"sous_jeu": {"A": A, "B": B}})          # verifie le format des matrices
        r = jeux.sous_jeu_simultane(A, B)
    except (TypeError, ValueError) as e:
        return _erreur(e)
    return _sortie(r)


OUTILS_PROJET2 = [mille_pattes_eps, ultimatum_eps, sous_jeu_nash]
