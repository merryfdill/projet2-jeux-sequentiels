"""src/experiences.py - Projet 2 (S5) : protocole d'experiences avec les agents LLM.

Protocole (guide du prof) :
  * 2 jeux : jeu d'entree (le LLM joue M) et ultimatum (proposant et repondant LLM) ;
  * 2 personnalites : rationnelle / agressive ;
  * 2 modeles Ollama (par defaut llama3.1 et llama3.2:3b) ;
  * au moins 10 parties par configuration, avec des GRAINES FIXEES (graine + i pour la partie i,
    les memes graines pour toutes les configurations, donc les configurations sont comparables) ;
  * les sorties sans ligne "CHOIX :" (valeurs par defaut) sont comptees A PART.

Sorties :
  resultats/parties_entree.csv, resultats/parties_ultimatum.csv  (une ligne par partie)
  resultats/tableau_entree.csv, resultats/tableau_ultimatum.csv  (une ligne par configuration)
  resultats/tableaux.md                                          (tableaux prets pour le rapport)
  docs/figures/exp_*.png                                         (graphiques)

Lancer :
  python -m src.experiences --modeles llama3.1 llama3.2:3b --n 10  (vrais modeles Ollama)
  python -m src.experiences --recalculer                           (tableaux et graphiques a partir
                                                                    des CSV existants, sans Ollama)
  python -m src.experiences --scripte --n 10                       (faux modele, test sans Ollama)
Avec --scripte, tout est ecrit dans resultats_scripte/ et marque [SCRIPTE] :
ces chiffres ne disent rien sur un LLM, ils prouvent seulement que le protocole tourne.
"""
import argparse
import pathlib

import matplotlib
matplotlib.use("Agg")                       # pas de fenetre : on enregistre des fichiers
import matplotlib.pyplot as plt
import pandas as pd

from src.agents_llm import (ETIQUETTE_SCRIPTE, PERSONNALITES, analyser_entree,
                            analyser_ultimatum, jouer_entree, jouer_ultimatum, modele_ollama,
                            modele_scripte, modele_scripte_roles)

RACINE = pathlib.Path(__file__).resolve().parents[1]
MODELES_PAR_DEFAUT = ["llama3.1", "llama3.2:3b"]
N_PAR_DEFAUT = 10
GRAINE_PAR_DEFAUT = 42
TOTAL = 10                                  # ultimatum : partage de 10 unites


# ----------------------------------------------------------------------------
# 1. Modeles : vrai modele Ollama ou faux modele scripte
# ----------------------------------------------------------------------------
def fabrique_ollama(nom, graine):
    """Renvoie une fonction i -> modele Ollama avec la graine (graine + i)."""
    return lambda i: modele_ollama(nom, seed=graine + i)


def fabrique_scripte(jeu):
    """Faux modele SCRIPTE (meme modele pour toutes les parties). Sert uniquement aux tests."""
    if jeu == "entree":
        llm = modele_scripte(["Je partage.\nCHOIX : ACCEPTER",
                              "Je me bats.\nCHOIX : COMBATTRE",
                              "Je ne sais pas."])                       # sans CHOIX -> defaut
    else:
        llm = modele_scripte_roles({
            "tu es le PROPOSANT": ["Je garde presque tout.\nCHOIX : 1",
                                   "Partage equitable.\nCHOIX : 5",
                                   "Pas de format."],
            "tu es le REPONDANT": ["J'accepte.\nCHOIX : ACCEPTER",
                                   "Trop bas !\nCHOIX : REFUSER"]})
    return lambda i: llm


# ----------------------------------------------------------------------------
# 2. Lancer les parties : une ligne par partie
# ----------------------------------------------------------------------------
def lancer_entree(modeles, n, graine, scripte=False):
    """Jeu d'entree : n parties par (modele, personnalite de M)."""
    lignes = []
    for nom in modeles:
        for perso in PERSONNALITES:
            fabrique = fabrique_scripte("entree") if scripte else fabrique_ollama(nom, graine)
            for i in range(n):
                p = jouer_entree(fabrique(i), personnalite=perso, nom_modele=nom)
                p["partie"], p["graine"] = i, graine + i
                p["gain_E"], p["gain_M"] = p.pop("gains")
                lignes.append(p)
    return pd.DataFrame(lignes)


def lancer_ultimatum(modeles, n, graine, scripte=False):
    """Ultimatum : n parties par (modele, personnalite) ; proposant et repondant ont la meme
    personnalite et le meme modele."""
    lignes = []
    for nom in modeles:
        for perso in PERSONNALITES:
            fabrique = fabrique_scripte("ultimatum") if scripte else fabrique_ollama(nom, graine)
            for i in range(n):
                p = jouer_ultimatum(fabrique(i), personnalite_proposant=perso,
                                    personnalite_repondant=perso, total=TOTAL, nom_modele=nom)
                p["partie"], p["graine"] = i, graine + i
                p["personnalite"] = perso
                p["gain_proposant"], p["gain_repondant"] = p.pop("gains")
                lignes.append(p)
    return pd.DataFrame(lignes)


# ----------------------------------------------------------------------------
# 3. Tableaux de resultats : une ligne par configuration
# ----------------------------------------------------------------------------
def _remettre_gains(parties, cle_1, cle_2):
    """Les fonctions d'analyse de src/agents_llm attendent une cle 'gains' = [g1, g2]."""
    ps = parties.to_dict("records")
    for p in ps:
        p["gains"] = [p[cle_1], p[cle_2]]
    return ps


def tableau_entree(parties):
    lignes = []
    for (nom, perso), groupe in parties.groupby(["modele", "personnalite"], sort=False):
        r = analyser_entree(_remettre_gains(groupe, "gain_E", "gain_M"))
        lignes.append({"modele": nom, "personnalite": perso, "n": r["n"],
                       "f_accepter": r["f_accepter"], "f_combattre": r["f_combattre"],
                       "gain_moyen_E": r["gain_moyen_E"],          # = 2*f_acc - f_comb
                       "taux_defaut": r["taux_defaut"],
                       "f_accepter_hors_defaut": r["f_accepter_hors_defaut"]})
    return pd.DataFrame(lignes)


def tableau_ultimatum(parties):
    lignes = []
    for (nom, perso), groupe in parties.groupby(["modele", "personnalite"], sort=False):
        r = analyser_ultimatum(_remettre_gains(groupe, "gain_proposant", "gain_repondant"),
                               total=TOTAL)
        lignes.append({"modele": nom, "personnalite": perso, "n": r["n"],
                       "offre_moyenne": r["offre_moyenne"],
                       "freq_offre_eps": r["freq_offre_eps"],
                       "taux_acceptation": r["taux_acceptation"],
                       "taux_refus_offre_positive": r["taux_refus_offre_positive"],
                       "gain_moyen_proposant": r["gain_moyen_proposant"],
                       "gain_moyen_repondant": r["gain_moyen_repondant"],
                       "taux_defaut_proposant": r["taux_defaut_proposant"],
                       "taux_defaut_repondant": r["taux_defaut_repondant"]})
    return pd.DataFrame(lignes)


def tableau_ultimatum_hors_defaut(parties):
    """Memes mesures sans les valeurs par defaut (sorties ou la ligne CHOIX manque)."""
    lignes = []
    for (nom, perso), groupe in parties.groupby(["modele", "personnalite"], sort=False):
        r = analyser_ultimatum(_remettre_gains(groupe, "gain_proposant", "gain_repondant"),
                               total=TOTAL)
        lignes.append({"modele": nom, "personnalite": perso,
                       "n_offres_lues": r["n_offres_lues"],
                       "offre_moyenne": r["offre_moyenne_hors_defaut"],
                       "freq_offre_eps": r["freq_offre_eps_hors_defaut"],
                       "n_reponses_lues": r["n_reponses_lues"],
                       "taux_refus_offre_positive": r["taux_refus_hors_defaut"]})
    return pd.DataFrame(lignes)


def en_markdown(df):
    """Tableau markdown simple (sans dependance externe), nombres arrondis a 2 decimales."""
    def cellule(v):
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return "-"
        return f"{v:.2f}" if isinstance(v, float) else str(v)
    entete = "| " + " | ".join(df.columns) + " |"
    separation = "|" + "---|" * len(df.columns)
    corps = ["| " + " | ".join(cellule(v) for v in ligne) + " |" for ligne in df.itertuples(index=False)]
    return "\n".join([entete, separation] + corps)


# ----------------------------------------------------------------------------
# 4. Graphiques
# ----------------------------------------------------------------------------
def _etiquettes(tab):
    return [f"{m}\n{p}" for m, p in zip(tab["modele"], tab["personnalite"])]


def graphe_entree(tab, titre=""):
    """Frequence d'acceptation (EPS = 1) et taux de sorties sans CHOIX, par configuration."""
    x = range(len(tab))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar([i - 0.2 for i in x], tab["f_accepter"], width=0.4, label="f(ACCEPTER)")
    ax.bar([i + 0.2 for i in x], tab["taux_defaut"], width=0.4, label="taux sans CHOIX (defaut)")
    ax.axhline(1, ls="--", color="red", alpha=0.6, label="EPS : ACCEPTER (f = 1)")
    ax.set(xticks=list(x), xticklabels=_etiquettes(tab), ylim=(0, 1.1), ylabel="frequence",
           title=f"{titre}Jeu d'entree : M accepte-t-il l'entree ?")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def graphe_offres(parties, titre=""):
    """Repartition des offres de l'ultimatum par configuration (EPS : offre 0 ou 1)."""
    configs = list(parties.groupby(["modele", "personnalite"], sort=False))
    fig, axes = plt.subplots(1, len(configs), figsize=(3.2 * len(configs), 3.5), sharey=True,
                             squeeze=False)
    for ax, ((nom, perso), groupe) in zip(axes[0], configs):
        comptes = groupe["offre"].value_counts().reindex(range(TOTAL + 1), fill_value=0)
        ax.bar(comptes.index, comptes.values)
        for o in (0, 1):
            ax.axvline(o, ls="--", color="red", alpha=0.6)
        ax.set(title=f"{nom} - {perso}", xlabel="offre x", xticks=range(0, TOTAL + 1, 2))
    axes[0][0].set_ylabel("nombre de parties")
    fig.suptitle(f"{titre}Ultimatum : offres du proposant (traits rouges = EPS)")
    fig.tight_layout()
    return fig


def graphe_ultimatum(tab, titre=""):
    """Taux d'acceptation et taux de refus d'une offre >= 1 (ecart a l'EPS)."""
    x = range(len(tab))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar([i - 0.2 for i in x], tab["taux_acceptation"], width=0.4, label="taux d'acceptation")
    ax.bar([i + 0.2 for i in x], tab["taux_refus_offre_positive"].fillna(0), width=0.4,
           label="refus d'une offre >= 1 (hors EPS)")
    ax.set(xticks=list(x), xticklabels=_etiquettes(tab), ylim=(0, 1.1), ylabel="frequence",
           title=f"{titre}Ultimatum : decisions du repondant")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


# ----------------------------------------------------------------------------
# 5. Tout enchainer
# ----------------------------------------------------------------------------
def lancer_tout(modeles, n, graine, scripte=False, racine=RACINE):
    """Lance les parties, ecrit les CSV, les tableaux markdown et les graphiques."""
    if not 1 <= n <= 100:
        raise ValueError("n doit etre entre 1 et 100")
    if scripte:
        modeles = [ETIQUETTE_SCRIPTE]
    p_entree = lancer_entree(modeles, n, graine, scripte)
    p_ultim = lancer_ultimatum(modeles, n, graine, scripte)
    return ecrire_resultats(p_entree, p_ultim, scripte, racine)


def recalculer(racine=RACINE):
    """Refait les tableaux et graphiques a partir des parties deja jouees (sans Ollama)."""
    dossier = racine / "resultats"
    return ecrire_resultats(pd.read_csv(dossier / "parties_entree.csv"),
                            pd.read_csv(dossier / "parties_ultimatum.csv"), racine=racine)


def ecrire_resultats(p_entree, p_ultim, scripte=False, racine=RACINE):
    """Ecrit les CSV, les tableaux markdown et les graphiques."""
    modeles = list(p_entree["modele"].unique())
    n = int(p_entree["partie"].max()) + 1
    graine = int(p_entree["graine"].min())
    titre = "[SCRIPTE] " if scripte else ""
    dossier = racine / ("resultats_scripte" if scripte else "resultats")
    figures = dossier / "figures" if scripte else racine / "docs" / "figures"
    dossier.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)

    t_entree, t_ultim = tableau_entree(p_entree), tableau_ultimatum(p_ultim)
    t_hors = tableau_ultimatum_hors_defaut(p_ultim)

    p_entree.to_csv(dossier / "parties_entree.csv", index=False)
    p_ultim.to_csv(dossier / "parties_ultimatum.csv", index=False)
    t_entree.to_csv(dossier / "tableau_entree.csv", index=False)
    t_ultim.to_csv(dossier / "tableau_ultimatum.csv", index=False)
    t_hors.to_csv(dossier / "tableau_ultimatum_hors_defaut.csv", index=False)
    (dossier / "tableaux.md").write_text(
        f"# {titre}Resultats des experiences\n\n"
        f"Modeles : {', '.join(modeles)} · {n} parties par configuration · graines {graine} a "
        f"{graine + n - 1}\n\n## Jeu d'entree (EPS : ACCEPTER)\n\n{en_markdown(t_entree)}\n\n"
        f"## Ultimatum (EPS : offre 0 ou 1, toute offre >= 1 acceptee)\n\n{en_markdown(t_ultim)}\n\n"
        f"## Ultimatum hors defaut (sorties avec une ligne CHOIX)\n\n{en_markdown(t_hors)}\n",
        encoding="utf-8")

    for nom, fig in [("exp_entree", graphe_entree(t_entree, titre)),
                     ("exp_ultimatum_offres", graphe_offres(p_ultim, titre)),
                     ("exp_ultimatum_decisions", graphe_ultimatum(t_ultim, titre))]:
        fig.savefig(figures / f"{nom}.png", dpi=150)
        plt.close(fig)
    print(f"Resultats ecrits dans {dossier} et {figures}")
    return t_entree, t_ultim


def _principal():
    ap = argparse.ArgumentParser(description="Experiences du Projet 2 (entree + ultimatum)")
    ap.add_argument("--modeles", nargs="+", default=MODELES_PAR_DEFAUT,
                    help="modeles Ollama (deja telecharges avec 'ollama pull')")
    ap.add_argument("--n", type=int, default=N_PAR_DEFAUT, help="parties par configuration (>= 10)")
    ap.add_argument("--graine", type=int, default=GRAINE_PAR_DEFAUT)
    ap.add_argument("--scripte", action="store_true", help="faux modele (test sans Ollama)")
    ap.add_argument("--recalculer", action="store_true",
                    help="refaire tableaux et graphiques depuis les CSV (sans Ollama)")
    a = ap.parse_args()
    if a.recalculer:
        recalculer()
        return
    try:
        t_entree, t_ultim = lancer_tout(a.modeles, a.n, a.graine, a.scripte)
    except Exception as e:                                   # Ollama arrete, modele absent...
        raise SystemExit(f"Erreur : {e}\nLancer 'ollama serve' et 'ollama pull <modele>'.")
    print(en_markdown(t_entree))
    print()
    print(en_markdown(t_ultim))


if __name__ == "__main__":
    _principal()
