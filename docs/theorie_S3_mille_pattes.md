# Théorie S3 – Mille-pattes généralisé à n étapes

**Groupe 2 – Projet 2 : Jeux séquentiels** · Rédigé par : Meryem (chef de projet / théorie) · Semaine 3

Objectif (guide du prof) : généraliser le mille-pattes à n étapes **en gardant la structure des gains du cours** et **vérifier que Stop dès la première étape reste prédit**.

---

## 1. Le jeu

- Deux joueurs jouent à tour de rôle : **J1 aux étapes impaires** (1, 3, 5, …), **J2 aux étapes paires** (2, 4, …).
- À chaque étape $k$, le joueur qui a la main choisit **Stop** (le jeu s'arrête) ou **Continuer** (la main passe à l'autre).
- Si personne ne s'arrête, le jeu se termine après l'étape $n$.

## 2. Gains : la structure du cours généralisée

Le cours donne le mille-pattes à 3 étapes, avec Stop dès la première étape → gains $(1, 0)$. On garde cette structure et on la prolonge avec une règle simple (fonctions `gains_arret` et `gains_fin` de `src/jeux.py`) :

| Situation | Gain du joueur qui a la main | Gain de l'autre joueur |
|---|---|---|
| Stop à l'étape $k$ | $k$ | $\max(0,\ k-2)$ |
| Tout le monde continue jusqu'au bout (après l'étape $n$) | $n - 1$ | $n + 1$ |

Ici, « le joueur qui a la main » à la fin est celui qui joue l'étape $n$.

**Vérification pour n = 3** : on retrouve l'arbre du cours.

| Feuille | Qui | Gains (J1, J2) |
|---|---|---|
| Stop à l'étape 1 | J1 | $(1, 0)$ ← gain du cours |
| Stop à l'étape 2 | J2 | $(0, 2)$ |
| Stop à l'étape 3 | J1 | $(3, 1)$ |
| Tout le monde continue | — | $(2, 4)$ |

**Idée de la structure** : le « gâteau » total grossit à chaque étape (1, 2, 4, 6…), mais celui qui s'arrête prend toujours la plus grosse part. C'est ce qui crée la tension du jeu.

## 3. Démonstration : Stop est prédit à chaque nœud

On raisonne par **induction à rebours**, de la dernière étape vers la première.

**Dernière étape ($k = n$).** Le joueur qui a la main compare :
- Stop : il gagne $n$ ;
- Continuer : le jeu se termine, il gagne $n - 1$.

Comme $n \gt n - 1$, il choisit **Stop**.

**Étape $k \lt n$ (en supposant que l'autre joueur s'arrête à l'étape $k+1$).** Le joueur qui a la main compare :
- Stop : il gagne $k$ ;
- Continuer : l'autre s'arrête à l'étape $k+1$, et lui reçoit le gain de « l'autre joueur », soit $\max(0,\ (k+1) - 2) = k - 1$.

Comme $k \gt k - 1$, il choisit **Stop**.

**Conclusion.** Par récurrence, **Stop est la meilleure action à chaque nœud**, pour tout $n \geq 1$. L'EPS est donc :
- **plan** : Stop à **tous** les nœuds, y compris ceux qui ne sont jamais atteints ;
- **chemin joué** : `["Stop"]` (J1 s'arrête dès l'étape 1) ;
- **gains** : $(1, 0)$, quel que soit $n$.

**L'EPS est unique** : à chaque nœud, Stop rapporte **strictement** plus que Continuer (écart de 1). Il n'y a aucune égalité, donc `backward_induction_tous` doit renvoyer **un seul plan**.

### Condition générale (pour d'autres gains)

Stop reste prédit dès la première étape tant que, à chaque étape, le joueur qui a la main gagne **plus** en s'arrêtant tout de suite qu'en laissant l'autre s'arrêter au coup suivant :

```math
\text{gain}_{\text{Stop}}(k) \gt \text{gain}_{\text{si l'autre s'arrête en } k+1}(k)
\quad \text{pour tout } k \lt n,
\qquad
\text{gain}_{\text{Stop}}(n) \gt \text{gain}_{\text{fin}}(n)
```

Avec notre règle : $k \gt k - 1$ et $n \gt n - 1$, la condition est toujours vérifiée.

## 4. Le paradoxe du mille-pattes

| Issue | Gains (J1, J2) pour n = 3 | Pour n = 10 |
|---|---|---|
| EPS : Stop dès l'étape 1 | $(1, 0)$ | $(1, 0)$ |
| Tout le monde continue | $(2, 4)$ | $(11, 9)$ |

Si les deux joueurs continuaient jusqu'au bout, **ils gagneraient tous les deux plus**. Plus $n$ est grand, plus l'écart est énorme, et pourtant la théorie prédit toujours l'arrêt immédiat. Le raisonnement exige que chaque joueur anticipe parfaitement $n$ coups à l'avance et soit sûr que l'autre en fait autant (rationalité commune).

**Lien avec les expériences (S5)** : dans les expériences avec des humains, les joueurs continuent souvent plusieurs étapes. On vérifiera si les agents LLM s'arrêtent dès l'étape 1 (comme l'EPS) ou continuent (comme les humains).

## 5. Validation du code de Yasmine (commit S3 du 03/12)

| Vérification | Attendu (théorie) | Obtenu par le code |
|---|---|---|
| `mille_pattes(3)` | arbre du cours : $(1,0)$, $(0,2)$, $(3,1)$, $(2,4)$ | identique ✅ |
| `resoudre_mille_pattes(n)` pour n = 1 à 5, 10, 50, 200 | chemin `["Stop"]`, gains $(1, 0)$ | `stop_premiere_etape = True` ✅ |
| Plan complet | Stop à **chaque** nœud, même hors chemin | Stop partout ✅ |
| `backward_induction_tous(mille_pattes(n))` | un seul plan (pas d'égalité) | 1 plan pour n = 3, 4, 7 ✅ |
| Limite | $n$ entre 1 et 200 (paramètre plafonné) | `ValueError` sinon ✅ |

**Conclusion** : le code est conforme à la théorie. **Stop dès la première étape reste prédit pour tout n.**

### Tests à ajouter (Imane)
- `mille_pattes(3)` donne exactement les 4 feuilles du tableau de la partie 2.
- Pour n = 3 puis plusieurs n : chemin `["Stop"]`, gains `[1, 0]`, Stop à tous les nœuds du plan.
- `backward_induction_tous` renvoie un seul plan.
