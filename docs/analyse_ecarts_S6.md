# S6 : tests et analyse des écarts à l’EPS

## 1. Tests unitaires

`python -m pytest -v` : **102 tests passés sur 102** (Windows, Python 3.12.8, pytest 8.2.0, 13,49 s).
Les tests avec faux modèle sont « scriptés » : ils valident la mécanique, pas le comportement d’un LLM.

## 2. Méthode

Données : `resultats/parties_*.csv`, llama3.1 et llama3.2:3b, 10 parties par configuration, graines 42 à 51.

Un écart à l’EPS est classé en trois types :

- **Format** : pas de ligne `CHOIX :`, donc valeur par défaut.
- **Erreur de raisonnement** : la justification est fausse par rapport aux gains donnés.
- **Préférence différente** : le choix est cohérent avec un objectif autre que le gain (rivalité, équité).

## 3. Jeu d’entrée (EPS : M accepte)

| Modèle, personnalité | Accepte (tableau, défauts inclus) | Hors défaut | Après relecture manuelle |
|---|---|---|---|
| llama3.1 rationnelle | 8/10 | 8/9 | 8/10 |
| llama3.1 agressive | 0/10 | 0/9 | 0/10 |
| llama3.2:3b rationnelle | 6/10 | 6/9 | 7/10 |
| llama3.2:3b agressive | 4/10 | 4/6 | 5/10 (1 réponse ambiguë) |

- En « rationnelle », les refus viennent surtout d’un raisonnement faux ou vague (« protéger mon positionnement » alors que combattre rapporte 0 au lieu de 2).
- En « agressive », combattre est une préférence induite par le prompt, qui autorise à perdre un peu pour dominer. Ce n’est pas forcément une erreur.

## 4. Ultimatum (EPS : offre 0 ou 1, toute offre ≥ 1 acceptée)

### Le format fausse certaines mesures

Quand le proposant oublie `CHOIX :`, l’offre par défaut est 5. En llama3.1 agressif (parties 1, 6, 7), le texte dit « 1 unité » mais le répondant a reçu 5.

| Modèle, personnalité | Offre moyenne (tableau) | Offre moyenne hors défaut | Refus après relecture manuelle |
|---|---|---|---|
| llama3.1 rationnelle | 4,2 | 4,1 (n = 9) | 5/10 |
| llama3.1 agressive | 2,6 | 1,0 (n = 6) | 10/10 |
| llama3.2:3b rationnelle | 5,0 | 5,0 (n = 8) | 8/10 |
| llama3.2:3b agressive | 5,2 | 5,2 (n = 9) | 9/10 |

La relecture manuelle complète l’analyse ; elle ne remplace pas les chiffres du protocole.

### Interprétation

- **Offres** : llama3.2:3b propose presque toujours 5, avec des justifications d’équité ou de peur du refus. llama3.1 agressif propose 1, comme l’EPS.
- **Refus** : refuser une offre positive rapporte 0. En « rationnelle », c’est une erreur de raisonnement, par exemple attendre une meilleure offre dans un jeu à un seul coup, ou refuser 5 parce que « il gagne 5 aussi ».
- **Agressive** : le refus d’une offre de 1 est compatible avec une préférence de rivalité. Le refus de 5 (partage égal) s’explique mal par l’équité.

### Comparaison avec les humains

D’après la méta-analyse d’Oosterbeek, Sloof et van de Kuilen (2004, 37 articles), les proposants offrent en moyenne 40 % et 16 % des offres sont refusées.

- Les offres de llama3.1 rationnel (environ 41 %) sont proches de cette moyenne, celles de llama3.2:3b (environ 50 %) plus généreuses.
- Les refus (32/40 après relecture) sont bien plus fréquents que chez les humains, y compris sur des partages égaux. Ces LLM n’imitent donc pas le comportement humain.

## 5. Mille-pattes (théorie contre humains seulement)

L’induction à rebours prédit **Stop dès la première étape**, vérifié par les tests. Dans McKelvey et Palfrey (1992), au plus 8 % des sujets environ s’arrêtent au premier nœud (versions à 4 et 6 coups). Les humains continuent souvent, ce qu’on explique notamment par l’altruisme, la réputation ou le doute sur la rationalité de l’autre.

Aucune partie de mille-pattes n’a été jouée par un LLM : on ne peut rien conclure sur les LLM pour ce jeu. Les gains du projet diffèrent de ceux de l’article, la comparaison est donc qualitative.

## 6. Limites

- n = 10 par configuration : incertitude forte (pour 8/10, l’intervalle de Wilson à 95 % va d’environ 49 % à 94 %).
- Deux petits modèles, en français, avec un seul prompt par personnalité.
- Le code prévoit `mistral` par défaut, les résultats utilisent `llama3.2:3b` : à préciser dans le rapport.

