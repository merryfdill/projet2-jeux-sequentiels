# Relecture finale du code et du dépôt – S7

**Groupe 2 – Projet 2 : Jeux séquentiels** · Meryem (Quant / Python) · Relecture du 24/12/2026, à confirmer avant la remise

## 1. Corrigé

| Fichier | Problème | Correction |
|---|---|---|
| `src/jeux.py` | Jeu d'entrée : E gagnait 0 si M combat, mais −1 dans `src/agents_llm.py` | Aligné sur −1 (formule du sujet : gain de E = 2·f_acc − f_comb) ; un test compare les deux. L'EPS ne change pas |
| `src/jeux.py` | En-tête : mille-pattes encore « À FAIRE » | Mis à jour |
| `src/experiences.py` | Second modèle par défaut mistral, alors que les parties utilisent llama3.2:3b | Corrigé |
| `src/experiences.py` | Impossible de refaire les tableaux sans Ollama | Option `--recalculer` |
| `src/jeux.py` | `stackelberg` : grille fixe (pas de 5), trop grossière pour un petit marché. Avec a = 12, b = 1, c = 10, elle donnait (0 ; 0) au lieu de (1 ; 0,5) et affichait quand même « coincide » | Grille adaptée à la taille du marché ; test sur 6 marchés |
| `resultats/tableaux.md` | Pas de mesures hors défaut pour l'ultimatum | Tableau ajouté |

## 2. Vérifié le 24/12/2026

| Vérification | Résultat |
|---|---|
| Installation propre, tests et démonstrations (`scripts/verifier_livraison.py`) | 0 ECHEC |
| Induction à rebours comparée à une énumération complète, sur 500 arbres aléatoires | 0 différence |
| `--recalculer` : tableaux refaits à partir des parties enregistrées | identiques |
| Les deux notebooks exécutés du début à la fin | sans erreur |
| Agent avec faux modèle, 3 scénarios | outil appelé à chaque fois |
| Chiffres de `docs/analyse_ecarts_S6.md` comparés aux tableaux | identiques |

Non vérifié ici : l'agent et les parties avec un vrai modèle Ollama.

## 3. À traiter par les autres membres

| Point | Responsable |
|---|---|
| README : la phrase « Le jeu du mille-pattes sera vérifié […] en S3 » est dépassée ; `ollama pull llama3.2:3b` manque ; nombre de tests à mettre à jour | Yasmine |
| `agent_tj_sma.py` : le system prompt ne cite pas les 3 outils ajoutés en S6 | Yasmine |
| `docs/analyse_ecarts_S6.md` : nombre de tests à mettre à jour ; le modèle par défaut est maintenant llama3.2:3b | Zineb |
| `notebooks/experiences_s2.ipynb` : à réexécuter (affiche l'ancien gain du jeu d'entrée) | Imane |
| Sources du rapport (Word ou LaTeX) absentes du dépôt | Imane |
| Point d'avancement S4 absent de `docs/avancement/` | Imane |

## 4. À refaire juste avant la remise

- [ ] `git pull`, puis `python -m pytest -q` : tout passe.
- [ ] `python -m src.experiences --recalculer`, puis `git status` : `tableaux.md` et les CSV ne changent pas.
- [ ] `python scripts/verifier_livraison.py` : aucun ECHEC.
- [ ] Les chiffres du rapport sont ceux de `resultats/tableaux.md`.
