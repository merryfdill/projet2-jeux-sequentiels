# Point d'avancement S5 – Expériences

**Groupe 2 – Projet 2 : Jeux séquentiels** · Présenté par : Meryem (Quant / Python) · Semaine 5

## 1. Travail réalisé

| Attendu S5 | Responsable | Statut | Preuve dans le dépôt |
|---|---|---|---|
| Chaîne LLM pour l'ultimatum et le jeu d'entrée | Yasmine | fait (13/12) | `src/agents_llm.py`, `tests/test_agents_llm.py` |
| Script d'expériences, tableaux et graphiques | Meryem | fait (14/12) | `src/experiences.py`, `tests/test_experiences.py` |
| 10 parties par configuration, 2 modèles | Zineb | fait (14/12) | `resultats/parties_entree.csv`, `resultats/parties_ultimatum.csv` |
| Début du rapport et Gantt | Imane | fait (14/12) | `notebooks/S5_exploration_ultimatum.ipynb`, `docs/gantt_realise.md` |

**Protocole** : 2 jeux, 2 personnalités (rationnelle, agressive), 2 modèles (llama3.1, llama3.2:3b), 10 parties par configuration, graines 42 à 51. Total : 80 parties, 120 décisions.

**Premiers résultats** (valeurs par défaut comprises) :

| Modèle | Personnalité | M accepte l'entrée | Offre moyenne | Refus d'une offre ≥ 1 |
|---|---|---|---|---|
| EPS | – | 1,00 | 0 ou 1 | 0,00 |
| llama3.1 | rationnelle | 0,80 | 4,2 | 0,60 |
| llama3.1 | agressive | 0,00 | 2,6 | 1,00 |
| llama3.2:3b | rationnelle | 0,60 | 5,0 | 0,90 |
| llama3.2:3b | agressive | 0,40 | 5,2 | 0,90 |

Les agents s'écartent nettement de l'EPS, surtout dans le rôle du répondant.

## 2. Écarts prévu / réalisé

- Tâches finies le 14/12 pour une fin prévue le 13/12 : **+1 jour**.
- Point S5 déposé le 24/12 au lieu du 13/12 : **+11 jours**.
- Le script prévoyait mistral comme second modèle ; les parties ont été jouées avec llama3.2:3b.

## 3. Difficultés et blocages

- Les modèles oublient parfois la ligne « CHOIX : … » : 29 décisions sur 120. Une valeur par défaut est alors enregistrée et comptée à part.
- 10 parties par configuration, c'est peu : les intervalles de confiance sont larges.

## 4. Plan de la semaine 6 (Tests et rédaction)

| Membre | Tâche S6 |
|---|---|
| Meryem | Finaliser le code et les tableaux (mesures hors défaut) |
| Yasmine | Finaliser l'agent et le README ; point S6 |
| Zineb | Tests et analyse des écarts à l'EPS |
| Imane | Rapport à 80 % avec le planning |

Prochain point d'avancement : **Yasmine**.

## 5. État du dépôt Git

- Chaque membre a au moins un commit en S5.
- Les tests passent avec `python -m pytest`.

## Livrable concret

`resultats/tableaux.md` et les trois graphiques `docs/figures/exp_*.png`.
