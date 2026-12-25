# Gantt réalisé – Projet 2 : Jeux séquentiels (Groupe 2)

Version : réalisée, mise à jour chaque semaine (version finale, fin de S7, 25/12/2026). Le plan de départ est dans `gantt_previsionnel.md`.

Le prof ne fixe pas de séance hebdomadaire : il donne un délai pour chaque étape. Les dates « réalisées » ci-dessous sont donc celles des commits sur le dépôt. Les semaines S5 à S7 sont **replanifiées** (7 jours chacune à partir du 14/12) et seront ajustées aux délais donnés par le prof.

Légende des barres : gris = fait, bleu = en cours, rouge = tâche ou jalon critique. L'explication détaillée des écarts est dans `docs/explication_ecarts_gantt.md`.

```mermaid
gantt
    title Projet 2 - Jeux séquentiels - Planning réalisé (au 25/12/2026, fin de S7)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    todayMarker off

    section S1 Cadrage et théorie
    Dépôt GitHub et planning prévisionnel (Meryem)     :done, s1a, 2026-11-09, 4d
    Fiche de lecture (Meryem)                          :done, s1b, 2026-11-09, 4d
    Relecture backward_induction et src/jeux.py (Yasmine) :done, s1c, 2026-11-09, 4d
    Installation Ollama et test agent (Zineb)          :done, s1d, 2026-11-09, 4d
    Installation pytest et cas de test (Imane)         :done, s1e, 2026-11-09, 4d
    Point S1 et fiche de lecture (Meryem)              :done, milestone, m1, 2026-11-12, 0d

    section S2 Prototype Python
    Formules et hypothèses (Meryem)                    :done, s2a, 2026-11-13, 7d
    Fonctions induction, stackelberg, ultimatum (Yasmine) :done, s2b, 2026-11-13, 7d
    Squelette des outils et prototype chaîne (Zineb)   :done, s2c, 2026-11-13, 7d
    Vérification notebook des résultats du cours (Imane) :done, s2d, 2026-11-13, 7d
    Point S2 (Yasmine)                                 :done, milestone, m2, 2026-12-03, 0d

    section S3 Outils LangChain
    Mise à jour planning et théorie mille-pattes (Meryem) :done, s3a, 2026-11-20, 14d
    Mille-pattes à n étapes (Yasmine)                  :done, s3b, 2026-11-20, 14d
    Outils resoudre_arbre et stackelberg (Zineb)       :done, s3c, 2026-11-20, 14d
    Premiers tests pytest et invoke (Imane)            :done, s3d, 2026-11-20, 14d
    Point S3 (Zineb)                                   :done, milestone, m3, 2026-12-04, 0d

    section S4 Agent et mi-parcours
    Planning prévu contre réalisé (Meryem)             :done, s4a, 2026-12-05, 9d
    Finalisation des fonctions pures (Yasmine)         :done, s4b, 2026-12-05, 9d
    Agent avec faux modèle puis Ollama (Zineb)         :done, s4c, 2026-12-05, 9d
    Tests hors ligne et premières expériences (Imane)  :done, s4d, 2026-12-05, 9d
    Point S4 (Imane)                                   :done, milestone, m4, 2026-12-14, 0d
    ROTATION DES RÔLES                                 :crit, done, milestone, rot, 2026-12-14, 0d

    section S5 Expériences
    Chaîne ultimatum LLM (Yasmine Dév agent)           :done, s5b, 2026-12-13, 1d
    Script experiences et graphiques (Meryem Quant)    :done, s5a, 2026-12-14, 1d
    10 parties par configuration (Zineb Testeuse)      :done, s5c, 2026-12-14, 1d
    Début du rapport et Gantt (Imane Chef de projet)   :done, s5d, 2026-12-14, 1d
    Point S5 (Meryem)                                  :done, milestone, m5, 2026-12-24, 0d

    section S6 Tests et rédaction (replanifiée)
    Finalisation code et tableaux (Meryem)             :done, s6a, 2026-12-21, 4d
    Finalisation agent et README (Yasmine)             :done, s6b, 2026-12-21, 4d
    Tests et analyse des écarts à l EPS (Zineb)        :done, s6c, 2026-12-21, 4d
    Rapport à 80 pourcent avec planning (Imane)        :crit, done, s6d, 2026-12-21, 2d
    Point S6 déposé (Yasmine)                          :done, milestone, m6, 2026-12-24, 0d

    section S7 Rapport final et bilan (replanifiée)
    Relecture finale du code et du dépôt (Meryem)      :done, s7a, 2026-12-24, 1d
    Prompt, README et vérification du code zippé (Yasmine) :done, s7b, 2026-12-24, 1d
    Derniers tests, 112 réussis (Zineb)                :done, s7c, 2026-12-24, 1d
    Relecture croisée du rapport (Zineb)               :done, s7e, 2026-12-25, 1d
    Rapport final, Gantt et bilan (Imane)              :crit, done, s7d, 2026-12-25, 1d
    Remise rapport et code zippé (Imane)               :crit, milestone, m7, 2027-01-03, 0d
```

Source éditable : `docs/gantt_realise.mmd` · Image : `docs/gantt_realise.png`

## Prévu contre réalisé

| Semaine | Fin prévue | Fin réalisée | Écart | Statut | Commentaire |
|---|---|---|---|---|---|
| S1 Cadrage et théorie | 15/11 | 12/11 | −3 j | fait | En avance : dépôt, fiche de lecture, Gantt, Ollama et tests livrés le 12/11 |
| S2 Prototype Python | 22/11 | 19/11 | −3 j | fait | Tâches finies le 19/11 ; point d'avancement S2 déposé le 03/12 (+11 j) |
| S3 Outils LangChain | 29/11 | 03/12 | +4 j | fait | Pas de séance la semaine du 26/11 ; point S3 déposé le 04/12 |
| S4 Agent et mi-parcours | 06/12 | 13/12 | +7 j | fait | 4 tâches livrées le 13/12 ; point S4 présenté par Imane |
| S5 Expériences | 13/12 | 14/12 | +1 j | fait | Quatre tâches finies le 14/12 ; point d'avancement S5 déposé le 24/12 (+11 j) |
| S6 Tests et rédaction | 20/12 | 24/12 | +4 j | fait | Rapport à 80 % le 22/12 ; code, tableaux, agent, README et analyse des écarts le 24/12 ; point S6 à déposer (Yasmine, prévu le 27/12) |
| S7 Rapport final et bilan | 27/12 | 25/12 | −2 j | fait | Relecture du code, vérification du code zippé, tests (112 réussis) le 24/12 ; relecture croisée du rapport (Zineb), rapport final, Gantt et bilan le 25/12 ; remise le 03/01 au plus tard |

**Analyse des écarts.** Voir `docs/explication_ecarts_gantt.md` : le projet termine avec 2 jours d'avance sur la date prévue initialement (27/12), malgré un retard maximal de 7 jours en S4.

## Tâches (responsable, début, fin réelle, statut)

| Sem. | Tâche | Responsable | Début | Fin | Statut |
|---|---|---|---|---|---|
| S1 | Dépôt GitHub et planning prévisionnel | Meryem | 09/11 | 12/11 | fait |
| S1 | Fiche de lecture | Meryem | 09/11 | 12/11 | fait |
| S1 | Relecture backward_induction et src/jeux.py | Yasmine | 09/11 | 12/11 | fait |
| S1 | Installation Ollama et test agent | Zineb | 09/11 | 12/11 | fait |
| S1 | Installation pytest et cas de test | Imane | 09/11 | 12/11 | fait |
| S2 | Formules et hypothèses | Meryem | 13/11 | 19/11 | fait |
| S2 | Fonctions induction, stackelberg, ultimatum, sous-jeu simultané | Yasmine | 13/11 | 19/11 | fait |
| S2 | Squelette des outils et prototype chaîne | Zineb | 13/11 | 19/11 | fait |
| S2 | Notebook de vérification des résultats du cours | Imane | 13/11 | 19/11 | fait |
| S3 | Théorie du mille-pattes à n étapes + Gantt | Meryem | 20/11 | 03/12 | fait |
| S3 | Mille-pattes à n étapes | Yasmine | 20/11 | 03/12 | fait |
| S3 | Outils resoudre_arbre et stackelberg | Zineb | 20/11 | 03/12 | fait |
| S3 | Tests pytest et tests des outils avec invoke | Imane | 20/11 | 03/12 | fait |
| S4 | Gantt prévu contre réalisé + rotation des rôles | Meryem | 05/12 | 13/12 | fait |
| S4 | Finalisation des fonctions pures, graphiques | Yasmine | 05/12 | 13/12 | fait |
| S4 | Agent (system prompt, faux modèle puis Ollama) | Zineb | 05/12 | 13/12 | fait |
| S4 | tests/test_hors_ligne.py et premières expériences | Imane | 05/12 | 13/12 | fait |
| S4 | Point d'avancement S4 | Imane | 13/12 | 14/12 | fait |
| S5 | Chaîne ultimatum et jeu d'entrée avec agents LLM | Yasmine | 13/12 | 13/12 | fait |
| S5 | Script d'expériences et graphiques (src/experiences.py) | Meryem | 14/12 | 14/12 | fait |
| S5 | 10 parties par configuration, 2 modèles Ollama | Zineb | 14/12 | 14/12 | fait |
| S5 | Début du rapport et mise à jour du Gantt | Imane | 14/12 | 14/12 | fait |
| S5 | Point d'avancement S5 | Meryem | 14/12 | 24/12 | fait |
| S6 | Rapport à 80 % (résultats, discussion, conclusion, Gantt) | Imane | 21/12 | 22/12 | fait |
| S6 | Finalisation du code et des tableaux | Meryem | 21/12 | 24/12 | fait |
| S6 | Outils, agent et README | Yasmine | 21/12 | 24/12 | fait |
| S6 | Analyse des écarts à l'EPS | Zineb | 21/12 | 24/12 | fait |
| S6 | Point d'avancement S6 (déposé ; présentation prévue le 27/12) | Yasmine | 24/12 | 24/12 | fait |
| S7 | Relecture du code et du dépôt, correction de la grille Stackelberg | Meryem | 24/12 | 24/12 | fait |
| S7 | Correction du prompt, du README et vérification du code zippé | Yasmine | 24/12 | 24/12 | fait |
| S7 | Dernière exécution des tests (112 réussis) | Zineb | 24/12 | 24/12 | fait |
| S7 | Relecture croisée du rapport | Zineb | 25/12 | 25/12 | fait |
| S7 | Rapport final, Gantt réalisé final, explication des écarts, bilan | Imane | 25/12 | 25/12 | fait |

## Rotation des rôles (fin de S4)

| Personne | S1 à S4 | S5 à S7 (après rotation) |
|---|---|---|
| Meryem | Chef de projet / Théorie | Quant / Python |
| Yasmine | Quant / Python | Développeur agent |
| Zineb | Développeur agent | Testeur / Expérimentateur |
| Imane | Testeur / Expérimentateur | Chef de projet / Théorie |

## Jalons

| Jalon | Date prévue | Date réalisée | Responsable | Statut |
|---|---|---|---|---|
| Dépôt GitHub + Gantt prévisionnel | 15/11 | 12/11 | Meryem | fait |
| Fiche de lecture | 15/11 | 12/11 | Meryem | fait |
| Point d'avancement S1 | 15/11 | 12/11 | Meryem | fait |
| Point d'avancement S2 | 22/11 | 03/12 | Yasmine | fait (en retard) |
| Point d'avancement S3 | 29/11 | 04/12 | Zineb | fait (en retard) |
| Point d'avancement S4 + rotation des rôles | 06/12 | 14/12 | Imane | fait (en retard) |
| Point d'avancement S5 | 13/12 | 24/12 | Meryem | fait (en retard) |
| Rapport à 80 % | 20/12 | 22/12 | Imane | fait (en retard) |
| Point d'avancement S6 | 20/12 | 24/12 (présentation le 27/12) | Yasmine | fait (en retard) |
| Rapport final, Gantt final et bilan prêts | 27/12 | 25/12 | Imane | fait (en avance) |
| Remise rapport + code zippé | 27/12 (délai du prof : 03/01) | — | Imane | à faire |
