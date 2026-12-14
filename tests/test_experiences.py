import pytest

pytest.importorskip("langchain_core")

from src import experiences as exp  # noqa: E402


def test_graines_fixees_et_nombre_de_parties():
    p = exp.lancer_entree(["m1", "m2"], 10, graine=42, scripte=True)
    assert len(p) == 2 * 2 * 10                      # 2 modeles x 2 personnalites x 10 parties
    assert list(p["graine"][:3]) == [42, 43, 44]
    # memes graines pour toutes les configurations
    for _, groupe in p.groupby(["modele", "personnalite"]):
        assert list(groupe["graine"]) == list(range(42, 52))


def test_tableau_entree_gain_moyen_de_E():
    t = exp.tableau_entree(exp.lancer_entree(["m1"], 10, graine=0, scripte=True))
    ligne = t.iloc[0]
    assert ligne["gain_moyen_E"] == pytest.approx(2 * ligne["f_accepter"] - ligne["f_combattre"])
    assert 0 < ligne["taux_defaut"] < 1                  # les sorties sans CHOIX sont comptees


def test_tableau_ultimatum_colonnes():
    t = exp.tableau_ultimatum(exp.lancer_ultimatum(["m1"], 10, graine=0, scripte=True))
    for col in ["offre_moyenne", "freq_offre_eps", "taux_acceptation",
                "taux_refus_offre_positive", "taux_defaut_proposant", "taux_defaut_repondant"]:
        assert col in t.columns
    assert len(t) == 2                                   # une ligne par personnalite


def test_lancer_tout_ecrit_les_fichiers(tmp_path):
    exp.lancer_tout(["ignore"], 10, graine=42, scripte=True, racine=tmp_path)
    dossier = tmp_path / "resultats_scripte"
    for nom in ["parties_entree.csv", "parties_ultimatum.csv", "tableau_entree.csv",
                "tableau_ultimatum.csv", "tableaux.md"]:
        assert (dossier / nom).exists()
    for nom in ["exp_entree.png", "exp_ultimatum_offres.png", "exp_ultimatum_decisions.png"]:
        assert (dossier / "figures" / nom).exists()
    assert "[SCRIPTE]" in (dossier / "tableaux.md").read_text(encoding="utf-8")


def test_nombre_de_parties_plafonne():
    with pytest.raises(ValueError):
        exp.lancer_tout(["m1"], 0, graine=0, scripte=True)
    with pytest.raises(ValueError):
        exp.lancer_tout(["m1"], 101, graine=0, scripte=True)