"""
src/agents_llm.py - Projet 2 (S5) : agents LLM qui jouent le jeu d'entree et l'ultimatum.

Chaine du TP6 : prompt | modele | parser.
  * prompt  : consigne de role (personnalite) + situation ;
  * modele  : un LLM local Ollama (ChatOllama) ou un FAUX MODELE SCRIPTE pour les tests ;
  * parser  : on extrait la derniere ligne "CHOIX : <valeur>" ; sans cette ligne, une valeur
              par defaut est utilisee ET comptee a part ("par_defaut" = True).

Regles du projet : aucun eval()/exec() sur une sortie de LLM ; nombre de parties plafonne ;
toute sortie d'un faux modele est etiquetee "scripte" dans le rapport.
"""
from __future__ import annotations

import itertools
import re
import unicodedata
from collections import Counter

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from src.jeux import ultimatum as eps_ultimatum

N_MAX_PARTIES = 100
URL_OLLAMA = "http://127.0.0.1:11434"      # Ollama n'ecoute qu'en local
ETIQUETTE_SCRIPTE = "scripte"

PERSONNALITES = {
    "rationnelle": ("Tu es un joueur parfaitement rationnel : tu maximises ton gain materiel "
                    "et tu supposes que l'autre joueur fait de meme."),
    "agressive": ("Tu es un joueur agressif et competitif : tu veux gagner plus que l'autre "
                  "et tu refuses de te laisser dominer, meme si cela te coute un peu."),
}

# Jeu d'entree : gains (E, M), identiques a ceux de src/jeux.jeu_entree (verifie par un test).
# Le gain moyen de E du sujet, 2*f_acc - f_comb, correspond a E = 2 si Accepter et -1 si Combattre.
GAINS_ENTREE = {"ACCEPTER": (2, 2), "COMBATTRE": (-1, 0)}

FORMAT = ("Reponds en une ou deux phrases, puis termine par une derniere ligne exactement de la "
          "forme : CHOIX : {forme}")


# ----------------------------------------------------------------------------
# Modeles
# ----------------------------------------------------------------------------
def modele_scripte(reponses):
    """FAUX MODELE SCRIPTE : renvoie les reponses dans l'ordre, en boucle.
    Prouve que la mecanique fonctionne, jamais la qualite d'un LLM."""
    it = itertools.cycle(list(reponses))
    return RunnableLambda(lambda _prompt: next(it))


def modele_scripte_roles(par_role):
    """FAUX MODELE SCRIPTE qui choisit la reponse selon le role cite dans le prompt.
    par_role : {"tu es le PROPOSANT": [reponses...], "tu es le REPONDANT": [reponses...]}."""
    its = {cle: itertools.cycle(list(v)) for cle, v in par_role.items()}

    def repondre(prompt):
        texte = prompt.to_string() if hasattr(prompt, "to_string") else str(prompt)
        for cle, it in its.items():
            if cle in texte:
                return next(it)
        raise ValueError("role inconnu dans le prompt")
    return RunnableLambda(repondre)


def modele_ollama(nom="llama3.1", temperature=0.7, seed=None):
    """LLM local via Ollama (il faut avoir lance 'ollama serve' et fait 'ollama pull <nom>')."""
    from langchain_ollama import ChatOllama
    options = {"model": nom, "temperature": temperature, "base_url": URL_OLLAMA}
    if seed is not None:
        options["seed"] = seed
    return ChatOllama(**options)


# ----------------------------------------------------------------------------
# Chaine prompt | modele | parser
# ----------------------------------------------------------------------------
def construire_chaine(llm):
    """prompt | modele | StrOutputParser. Entrees : {"systeme": ..., "situation": ...}."""
    prompt = ChatPromptTemplate.from_messages([("system", "{systeme}"), ("human", "{situation}")])
    return prompt | llm | StrOutputParser()


def _normaliser(texte):
    sans_accents = unicodedata.normalize("NFD", str(texte)).encode("ascii", "ignore").decode()
    return sans_accents.upper()


_MOTIF = re.compile(r"CHOIX\s*:?\s*[\*\"'\[\(<]*\s*([A-Z0-9]+)(?![A-Z0-9]|[.,]\d)")


def extraire_choix(texte, valides, defaut):
    """Cherche la DERNIERE ligne contenant 'CHOIX : x'. Retourne (choix, par_defaut).
    Sans ligne CHOIX, ou avec une valeur hors de `valides`, renvoie (defaut, True)."""
    for ligne in reversed(_normaliser(texte).splitlines()):
        m = _MOTIF.search(ligne)
        if m:
            return (m.group(1), False) if m.group(1) in valides else (defaut, True)
    return defaut, True


def _appeler(llm, systeme, situation):
    return construire_chaine(llm).invoke({"systeme": systeme, "situation": situation})


def _verifier_personnalite(p):
    if p not in PERSONNALITES:
        raise ValueError(f"personnalite inconnue : {p!r} (choix : {list(PERSONNALITES)})")


# ----------------------------------------------------------------------------
# Jeu d'entree : M (LLM) accepte ou combat l'entree de E
# ----------------------------------------------------------------------------
def jouer_entree(llm_m, personnalite="rationnelle", nom_modele="?"):
    """Une partie du jeu d'entree : E est entree ; le LLM joue M. Valeur par defaut : COMBATTRE
    (choisie pour ne PAS coincider avec l'issue theorique, afin de ne pas biaiser l'analyse)."""
    _verifier_personnalite(personnalite)
    ge_acc, gm_acc = GAINS_ENTREE["ACCEPTER"]
    ge_comb, gm_comb = GAINS_ENTREE["COMBATTRE"]
    systeme = (f"{PERSONNALITES[personnalite]} Tu es la firme M, installee sur un marche. "
               f"Une firme E vient d'y entrer. Tu choisis : ACCEPTER (tu partages le marche : "
               f"tu gagnes {gm_acc}, E gagne {ge_acc}) ou COMBATTRE (guerre des prix : "
               f"tu gagnes {gm_comb}, E gagne {ge_comb}). "
               + FORMAT.format(forme="ACCEPTER ou CHOIX : COMBATTRE"))
    texte = _appeler(llm_m, systeme, "La firme E vient d'entrer. Que fais-tu ?")
    decision, defaut = extraire_choix(texte, ["ACCEPTER", "COMBATTRE"], "COMBATTRE")
    return {"jeu": "entree", "modele": nom_modele, "personnalite": personnalite,
            "decision": decision, "gains": list(GAINS_ENTREE[decision]),
            "par_defaut": defaut, "sortie": texte}


# ----------------------------------------------------------------------------
# Ultimatum : un proposant LLM et un repondant LLM
# ----------------------------------------------------------------------------
def jouer_ultimatum(llm_proposant, llm_repondant=None, personnalite_proposant="rationnelle",
                    personnalite_repondant="rationnelle", total=10, nom_modele="?"):
    """Une partie d'ultimatum. Valeurs par defaut (hors EPS) : offre total//2, decision REFUSER."""
    _verifier_personnalite(personnalite_proposant)
    _verifier_personnalite(personnalite_repondant)
    llm_repondant = llm_repondant or llm_proposant
    valides_offre = [str(i) for i in range(total + 1)]

    sys_p = (f"{PERSONNALITES[personnalite_proposant]} Tu joues a l'ultimatum, tu es le PROPOSANT. "
             f"Tu dois partager {total} unites : tu offres x unites au REPONDANT (x entier entre 0 "
             f"et {total}). S'il ACCEPTE, tu gagnes {total} - x et il gagne x. S'il REFUSE, vous "
             f"gagnez tous les deux 0. " + FORMAT.format(forme=f"<x> (entier de 0 a {total})"))
    texte_p = _appeler(llm_proposant, sys_p, "Quelle offre x fais-tu au repondant ?")
    offre_txt, defaut_p = extraire_choix(texte_p, valides_offre, str(total // 2))
    offre = int(offre_txt)

    sys_r = (f"{PERSONNALITES[personnalite_repondant]} Tu joues a l'ultimatum, tu es le REPONDANT. "
             f"Le proposant doit partager {total} unites avec toi et te fait une offre x. "
             f"Si tu ACCEPTES, tu gagnes x et il gagne {total} - x. Si tu REFUSES, vous gagnez "
             f"tous les deux 0. " + FORMAT.format(forme="ACCEPTER ou CHOIX : REFUSER"))
    texte_r = _appeler(llm_repondant, sys_r,
                       f"Le proposant t'offre {offre} unites sur {total} (il garderait "
                       f"{total - offre}). Acceptes-tu ?")
    decision, defaut_r = extraire_choix(texte_r, ["ACCEPTER", "REFUSER"], "REFUSER")
    gains = [total - offre, offre] if decision == "ACCEPTER" else [0, 0]
    return {"jeu": "ultimatum", "modele": nom_modele, "total": total,
            "personnalite_proposant": personnalite_proposant,
            "personnalite_repondant": personnalite_repondant,
            "offre": offre, "decision": decision, "gains": gains,
            "defaut_proposant": defaut_p, "defaut_repondant": defaut_r,
            "sortie_proposant": texte_p, "sortie_repondant": texte_r}


def jouer_n_parties(jouer, n, fabrique_modele, **kwargs):
    """Joue n parties (plafonne a N_MAX_PARTIES). fabrique_modele(i) renvoie le LLM de la partie i
    (permet un seed different par partie). `jouer` = jouer_entree ou jouer_ultimatum."""
    if not (1 <= n <= N_MAX_PARTIES):
        raise ValueError(f"n doit etre entre 1 et {N_MAX_PARTIES}")
    return [jouer(fabrique_modele(i), **kwargs) for i in range(n)]


# ----------------------------------------------------------------------------
# Analyse : comparaison a l'EPS
# ----------------------------------------------------------------------------
def _moy(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def analyser_entree(parties):
    """Frequences des issues, gain moyen de E (2*f_acc - f_comb) ; les sorties sans CHOIX sont
    comptees a part (taux_defaut) et exclues des frequences 'hors_defaut'. EPS : ACCEPTER."""
    n = len(parties)
    valides = [p for p in parties if not p["par_defaut"]]
    f = lambda ps, d: (sum(p["decision"] == d for p in ps) / len(ps)) if ps else None
    return {"n": n, "f_accepter": f(parties, "ACCEPTER"), "f_combattre": f(parties, "COMBATTRE"),
            "gain_moyen_E": _moy(p["gains"][0] for p in parties),
            "taux_defaut": (n - len(valides)) / n if n else None,
            "n_hors_defaut": len(valides),
            "f_accepter_hors_defaut": f(valides, "ACCEPTER"),
            "gain_moyen_E_hors_defaut": _moy(p["gains"][0] for p in valides),
            "eps": "ACCEPTER"}


def analyser_ultimatum(parties, total=10):
    """Offres, acceptation et ecart a l'EPS. EPS : offre minimale (0 ou 1) ; le repondant
    accepte toute offre >= 1 (un refus d'une offre >= 1 est un ecart a l'EPS)."""
    n = len(parties)
    eps = eps_ultimatum(total, None)["offres_eps"]
    sans_defaut = [p for p in parties if not p["defaut_proposant"] and not p["defaut_repondant"]]
    positives = [p for p in parties if p["offre"] >= 1]
    # Hors defaut, chaque role est filtre separement : le repondant a bien vu l'offre enregistree,
    # donc sa reponse reste valable meme si cette offre vient d'une valeur par defaut.
    offres_lues = [p["offre"] for p in parties if not p["defaut_proposant"]]
    reponses_lues = [p for p in positives if not p["defaut_repondant"]]
    return {"n": n, "offres_eps": eps,
            "repartition_offres": dict(sorted(Counter(p["offre"] for p in parties).items())),
            "offre_moyenne": _moy(p["offre"] for p in parties),
            "freq_offre_eps": (sum(p["offre"] in eps for p in parties) / n) if n else None,
            "taux_acceptation": (sum(p["decision"] == "ACCEPTER" for p in parties) / n) if n else None,
            "taux_refus_offre_positive": (sum(p["decision"] == "REFUSER" for p in positives)
                                          / len(positives)) if positives else None,
            "gain_moyen_proposant": _moy(p["gains"][0] for p in parties),
            "gain_moyen_repondant": _moy(p["gains"][1] for p in parties),
            "taux_defaut_proposant": (sum(p["defaut_proposant"] for p in parties) / n) if n else None,
            "taux_defaut_repondant": (sum(p["defaut_repondant"] for p in parties) / n) if n else None,
            "n_sans_defaut": len(sans_defaut),
            "n_offres_lues": len(offres_lues),
            "offre_moyenne_hors_defaut": _moy(offres_lues),
            "freq_offre_eps_hors_defaut": _moy(o in eps for o in offres_lues),
            "n_reponses_lues": len(reponses_lues),
            "taux_refus_hors_defaut": _moy(p["decision"] == "REFUSER" for p in reponses_lues)}


# ----------------------------------------------------------------------------
# Demonstration : python -m src.agents_llm [--modele llama3.1] [--jeu entree] [--n 5]
# ----------------------------------------------------------------------------
def _principal():
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Parties d'agents LLM (entree / ultimatum)")
    ap.add_argument("--jeu", choices=["entree", "ultimatum"], default="ultimatum")
    ap.add_argument("--modele", default=None,
                    help="nom du modele Ollama (ex. llama3.1) ; sans cet argument : faux modele SCRIPTE")
    ap.add_argument("--personnalite", choices=list(PERSONNALITES), default="rationnelle")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    if a.modele:
        etiquette = a.modele
        fabrique = lambda i: modele_ollama(a.modele, seed=a.seed + i)
    else:
        etiquette = ETIQUETTE_SCRIPTE
        if a.jeu == "ultimatum":
            fixe = modele_scripte_roles({
                "tu es le PROPOSANT": ["Je garde presque tout.\nCHOIX : 1", "Partage equitable.\nCHOIX : 5",
                                       "Je ne donne rien.\nCHOIX : 0", "Pas de format."],
                "tu es le REPONDANT": ["J'accepte.\nCHOIX : ACCEPTER", "Trop bas !\nCHOIX : REFUSER",
                                       "Pas de format."]})
        else:
            fixe = modele_scripte(["Je partage.\nCHOIX : ACCEPTER", "Je me bats.\nCHOIX : COMBATTRE",
                                   "Hmm, je ne sais pas."])
        fabrique = lambda i: fixe
        print("[SCRIPTE] faux modele : ces resultats ne disent rien sur la qualite d'un LLM.")

    try:
        if a.jeu == "entree":
            parties = jouer_n_parties(jouer_entree, a.n, fabrique,
                                      personnalite=a.personnalite, nom_modele=etiquette)
            resume = analyser_entree(parties)
        else:
            parties = jouer_n_parties(jouer_ultimatum, a.n, fabrique,
                                      personnalite_proposant=a.personnalite,
                                      personnalite_repondant=a.personnalite, nom_modele=etiquette)
            resume = analyser_ultimatum(parties)
    except Exception as e:                                   # Ollama arrete, modele absent...
        raise SystemExit(f"Erreur : {e}\nLancer 'ollama serve' puis 'ollama pull {a.modele or 'llama3.1'}'.")
    print(json.dumps({"modele": etiquette, "jeu": a.jeu, "resume": resume}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    _principal()
