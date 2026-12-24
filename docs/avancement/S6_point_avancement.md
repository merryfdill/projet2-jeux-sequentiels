# Point d'avancement S6 - Tests et redaction

**Groupe 2 - Projet 2 : Jeux sequentiels**

Responsable du point : EDDOUS Yasmine

Presentation prevue : 27/12/2026

## 1. Travail realise

| Membre | Travail | Statut | Commit |
|---|---|---|---|
| Meryem | Finalisation du code et des tableaux | Fait | 390f26d |
| Yasmine | Finalisation des outils, agent et README | Fait | c3f863c |
| Zineb | Tests et analyse des ecarts a l'EPS | Fait | 91bc599 |
| Imane | Rapport a 80 % et Gantt realise | Fait | 0faabca |

## 2. Integration des outils LangChain

Les trois nouveaux outils sont :

- mille_pattes_eps : equilibre du jeu du mille-pattes.
- ultimatum_eps : equilibres du jeu de l'ultimatum.
- sous_jeu_nash : equilibres de Nash purs et mixtes.

Ils completent les outils resoudre_arbre et stackelberg.

L'agent dispose ainsi de cinq outils specialises, avec des
parametres controles et des sorties JSON structurees.

## 3. Resultats des tests

- Suite de tests S6 : 102 tests reussis.
- Suite actualisee apres les corrections S7 : 112 tests reussis.
- Preuve des derniers tests : docs/tests_S7.txt.
- Les tests avec le faux modele valident les appels d'outils
  sans necessiter de serveur Ollama.

## 4. Ecarts entre planning previsionnel et realise

- Fin initialement prevue pour S6 : 20/12/2026.
- Fin realisee des travaux S6 : 24/12/2026.
- Ecart : 4 jours.
- Le rapport a atteint 80 % et le Gantt a ete mis a jour.

## 5. Difficultes et limites

- Contraintes de format des reponses des LLM.
- Necessite de distinguer les tests scripts des tests
  avec un modele Ollama reel.
- Verification definitive du code zippe a effectuer sur
  l'archive finale de remise.

## 6. Objectifs S7

- Meryem : relecture finale du code et du depot.
- Yasmine : verification du code zippe et documentation.
- Zineb : relecture croisee et derniers tests.
- Imane : rapport final, Gantt realise et bilan collectif.

## 7. Bilan

Les travaux techniques de la S6 sont realises.
La S7 est consacree a la verification finale et a la remise.
