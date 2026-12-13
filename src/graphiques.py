"""src/graphiques.py - graphiques du Projet 2 (S4).
Lancer : python -m src.graphiques   (cree docs/figures/*.png)"""
import pathlib

import matplotlib
matplotlib.use("Agg")                       # pas de fenetre : on enregistre des fichiers
import matplotlib.pyplot as plt
import numpy as np

from src.jeux import backward_induction, mille_pattes, ultimatum

DOSSIER = pathlib.Path(__file__).resolve().parents[1] / "docs" / "figures"


def graphe_stackelberg(a=100, b=1, c=10):
    """Meilleure reponse du suiveur et profit du meneur : maximum en q1* = (a-c)/(2b)."""
    q1 = np.linspace(0, (a - c) / b, 300)
    q2 = np.maximum((a - c - b * q1) / (2 * b), 0)
    profit = q1 * (a - b * (q1 + q2) - c)
    q1s = (a - c) / (2 * b)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].plot(q1, q2)
    ax[0].plot([q1s], [(a - c) / (4 * b)], "ro")
    ax[0].set(xlabel="q1 (meneur)", ylabel="q2 (suiveur)", title="Meilleure reponse du suiveur")
    ax[1].plot(q1, profit)
    ax[1].plot([q1s], [(a - c) ** 2 / (8 * b)], "ro")
    ax[1].axvline(q1s, ls="--", color="gray")
    ax[1].set(xlabel="q1 (meneur)", ylabel="profit du meneur", title="Profit du meneur")
    for x in ax:
        x.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def graphe_ultimatum(total=10):
    """Gains d'une offre acceptee ; l'EPS est l'offre minimale (0 ou 1)."""
    x = np.arange(total + 1)
    eps = ultimatum(total, None)["offres_eps"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(x - 0.2, total - x, width=0.4, label="proposant (total - x)")
    ax.bar(x + 0.2, x, width=0.4, label="repondant (x)")
    for o in eps:
        ax.axvline(o, ls="--", color="red", alpha=0.6)
    ax.set(xlabel="offre x", ylabel="gain si accepte", xticks=x,
           title=f"Ultimatum : offres EPS = {eps} (traits rouges)")
    ax.legend()
    fig.tight_layout()
    return fig


def graphe_mille_pattes(n=10):
    """A chaque etape, gain du joueur qui decide s'il s'arrete, compare a sa valeur d'EPS s'il continue."""
    noeud, stop, cont = mille_pattes(n), [], []
    for _ in range(n):
        j = noeud["joueur"]
        stop.append(noeud["actions"]["Stop"]["gains"][j])
        suite = noeud["actions"]["Continuer"]
        cont.append(backward_induction(suite)["gains"][j])
        noeud = suite
    k = np.arange(1, n + 1)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(k, stop, "o-", label="Stop")
    ax.plot(k, cont, "s--", label="Continuer (valeur a l'EPS)")
    ax.set(xlabel="etape k", ylabel="gain du joueur qui decide", xticks=k,
           title=f"Mille-pattes ({n} etapes) : Stop > Continuer a chaque etape")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def tout_enregistrer():
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for nom, fig in [("stackelberg", graphe_stackelberg()), ("ultimatum", graphe_ultimatum()),
                     ("mille_pattes", graphe_mille_pattes())]:
        chemin = DOSSIER / f"{nom}.png"
        fig.savefig(chemin, dpi=150)
        plt.close(fig)
        print("cree :", chemin)


if __name__ == "__main__":
    tout_enregistrer()
