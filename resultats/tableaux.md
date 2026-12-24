# Resultats des experiences

Modeles : llama3.1, llama3.2:3b · 10 parties par configuration · graines 42 a 51

## Jeu d'entree (EPS : ACCEPTER)

| modele | personnalite | n | f_accepter | f_combattre | gain_moyen_E | taux_defaut | f_accepter_hors_defaut |
|---|---|---|---|---|---|---|---|
| llama3.1 | rationnelle | 10 | 0.80 | 0.20 | 1.40 | 0.10 | 0.89 |
| llama3.1 | agressive | 10 | 0.00 | 1.00 | -1.00 | 0.10 | 0.00 |
| llama3.2:3b | rationnelle | 10 | 0.60 | 0.40 | 0.80 | 0.10 | 0.67 |
| llama3.2:3b | agressive | 10 | 0.40 | 0.60 | 0.20 | 0.40 | 0.67 |

## Ultimatum (EPS : offre 0 ou 1, toute offre >= 1 acceptee)

| modele | personnalite | n | offre_moyenne | freq_offre_eps | taux_acceptation | taux_refus_offre_positive | gain_moyen_proposant | gain_moyen_repondant | taux_defaut_proposant | taux_defaut_repondant |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1 | rationnelle | 10 | 4.20 | 0.20 | 0.40 | 0.60 | 2.00 | 2.00 | 0.10 | 0.10 |
| llama3.1 | agressive | 10 | 2.60 | 0.60 | 0.00 | 1.00 | 0.00 | 0.00 | 0.40 | 0.20 |
| llama3.2:3b | rationnelle | 10 | 5.00 | 0.00 | 0.10 | 0.90 | 0.50 | 0.50 | 0.20 | 0.30 |
| llama3.2:3b | agressive | 10 | 5.20 | 0.00 | 0.10 | 0.90 | 0.30 | 0.70 | 0.10 | 0.80 |

## Ultimatum hors defaut (sorties avec une ligne CHOIX)

| modele | personnalite | n_offres_lues | offre_moyenne | freq_offre_eps | n_reponses_lues | taux_refus_offre_positive |
|---|---|---|---|---|---|---|
| llama3.1 | rationnelle | 9 | 4.11 | 0.22 | 9 | 0.56 |
| llama3.1 | agressive | 6 | 1.00 | 1.00 | 8 | 1.00 |
| llama3.2:3b | rationnelle | 8 | 5.00 | 0.00 | 7 | 0.86 |
| llama3.2:3b | agressive | 9 | 5.22 | 0.00 | 2 | 0.50 |
