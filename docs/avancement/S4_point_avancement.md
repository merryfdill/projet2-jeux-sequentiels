# Point d'avancement S4 – Agent et mi-parcours

**Groupe 2 – Projet 2 : Jeux séquentiels** · Présenté par : Imane (Testeuse / Expérimentatrice) · Semaine 4

## 1. Travail réalisé

| Attendu S4 | Responsable | Statut | Preuve dans le dépôt |
|---|---|---|---|
| Gantt prévu contre réalisé, rotation des rôles | Meryem | fait (13/12) | `docs/gantt_realise.md` |
| Validation des arbres, graphiques, finalisation des fonctions pures | Yasmine | fait (13/12) | `src/jeux.py`, `src/graphiques.py`, `tests/test_jeux_s4.py` |
| Agent avec *system prompt*, faux modèle, mode `verbose` | Zineb | fait (13/12) | `agent_tj_sma.py` |
| Tests hors ligne de l'agent et premières expériences | Imane | fait (13/12) | `tests/test_hors_ligne.py` |

Tests : 89 réussis (7 hors ligne). Premiers essais avec Ollama sur trois scénarios (jeu d'entrée, mille-pattes, Stackelberg).

## 2. Écarts prévu / réalisé

- Quatre tâches livrées le 13/12 pour une fin prévue le 06/12 : **+7 jours**.
- Point S4 déposé le 14/12 : **+8 jours**.

## 3. Difficultés

- Pas de séance fixe : le professeur donne un délai par étape.
- Les essais Ollama sont peu nombreux : ils montrent que la chaîne fonctionne, sans mesurer la fiabilité du modèle.

## 4. Plan de la semaine 5 (Expériences)

| Membre (nouveau rôle) | Tâche S5 |
|---|---|
| Meryem (Quant) | Script d'expériences, tableaux et graphiques |
| Yasmine (Dév. agent) | Chaîne LLM pour l'ultimatum et le jeu d'entrée |
| Zineb (Testeuse) | 10 parties par configuration avec deux modèles |
| Imane (Chef de projet) | Début du rapport et Gantt |

Rotation des rôles effectuée à la fin de S4.

## 5. État du dépôt Git

- Chaque membre a au moins un commit en S4.
- Les tests passent avec `python -m pytest`.
