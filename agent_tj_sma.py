import ast
import json
import math
import sys

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama

from src.jeux import (backward_induction, backward_induction_tous, construire_ultimatum,
                      jeu_entree, mille_pattes)
from src.jeux import stackelberg as stackelberg_calcul
from src.outils_projet2 import OUTILS_PROJET2

MODEL_NAME = "llama3.1"

# Plafonds (parametres des outils : le LLM peut envoyer n'importe quoi)
TAILLE_MAX_ARBRE = 20_000   # caracteres de l'arbre recu du LLM
MAX_NOEUDS = 300            # noeuds (decisions + feuilles + sous-jeux)
MAX_PROFONDEUR = 60         # profondeur de l'arbre (mille-pattes n=50 -> 51)
MAX_PLANS = 100             # plans optimaux renvoyes (explosion combinatoire)
MAX_SOUS_JEU = 6            # taille max (lignes/colonnes) d'un sous-jeu simultane
MAX_N_ETAPES = 50           # etapes du mille-pattes (src.jeux accepte jusqu'a 200)
SEUIL_VERIF_GRILLE = 200    # Stackelberg : verification sur grille si (a-c)/b <= 200


# 1. Modele
def get_llm(model: str = MODEL_NAME, temperature: float = 0.0) -> ChatOllama:
    """Modele Ollama (temperature 0 = reponses plus reproductibles)."""
    return ChatOllama(model=model, temperature=temperature)


# 2. Outils @tool (types annotes, docstring claire, sortie JSON, parametres plafonnes)
def _erreur(message: str) -> str:
    return json.dumps({"erreur": message}, ensure_ascii=False)


def _erreur_arguments(e) -> str:
    """Arguments du LLM de mauvais type / manquants : on renvoie un JSON, pas une exception."""
    try:
        d = e.errors()[0]
        champ = ".".join(str(x) for x in d.get("loc", ()))
        return _erreur(f"argument invalide '{champ}' : {d.get('msg', e)}")
    except Exception:   # noqa: BLE001
        return _erreur(f"arguments invalides : {e}")


# Jeux deja construits : evite que le LLM ait a recopier tout l'arbre (fragile)
# (le mille-pattes est le seul a prendre un parametre : n_etapes)
JEUX_NOMMES = {"jeu_entree": jeu_entree, "ultimatum": construire_ultimatum,
               "mille_pattes": mille_pattes}


def _lire_arbre(arbre):
    """Accepte un dict, un texte JSON, ou un texte au format Python (apostrophes)."""
    if isinstance(arbre, dict):
        return arbre
    try:
        return json.loads(arbre)
    except ValueError:
        return ast.literal_eval(arbre)   # le LLM envoie parfois 'cle' au lieu de "cle"


def _est_nombre(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _valider_matrice(M, nom: str, chemin: str):
    ok = (isinstance(M, list) and M and all(isinstance(l, list) and l for l in M)
          and len({len(l) for l in M}) == 1)
    if not ok:
        raise ValueError(f"{chemin} : '{nom}' doit etre une matrice rectangulaire non vide")
    if len(M) > MAX_SOUS_JEU or len(M[0]) > MAX_SOUS_JEU:
        raise ValueError(f"{chemin} : sous-jeu trop grand (max {MAX_SOUS_JEU}x{MAX_SOUS_JEU})")
    if not all(_est_nombre(v) for l in M for v in l):
        raise ValueError(f"{chemin} : '{nom}' ne doit contenir que des nombres finis")
    return (len(M), len(M[0]))


def _valider_arbre(noeud, chemin: str = "racine", profondeur: int = 0, compteur=None) -> int:
    """Verifie la structure de l'arbre AVANT de le resoudre. Leve ValueError sinon.
    Retourne le nombre de noeuds."""
    compteur = compteur if compteur is not None else [0]
    compteur[0] += 1
    if compteur[0] > MAX_NOEUDS:
        raise ValueError(f"arbre trop grand (plus de {MAX_NOEUDS} noeuds)")
    if profondeur > MAX_PROFONDEUR:
        raise ValueError(f"arbre trop profond (plus de {MAX_PROFONDEUR} niveaux)")
    if not isinstance(noeud, dict):
        raise ValueError(f"{chemin} : un noeud doit etre un objet JSON (dict)")

    if "gains" in noeud:                                      # feuille
        g = noeud["gains"]
        if not (isinstance(g, (list, tuple)) and len(g) == 2 and all(_est_nombre(v) for v in g)):
            raise ValueError(f"{chemin} : 'gains' doit etre [g1, g2] (2 nombres finis)")
    elif "sous_jeu" in noeud:                                 # sous-jeu simultane
        sj = noeud["sous_jeu"]
        if not (isinstance(sj, dict) and "A" in sj and "B" in sj):
            raise ValueError(f"{chemin} : 'sous_jeu' doit contenir 'A' et 'B'")
        if _valider_matrice(sj["A"], "A", chemin) != _valider_matrice(sj["B"], "B", chemin):
            raise ValueError(f"{chemin} : A et B doivent avoir la meme forme")
    else:                                                     # noeud de decision
        j = noeud.get("joueur")
        if type(j) is not int or j not in (0, 1):
            raise ValueError(f"{chemin} : 'joueur' doit valoir 0 ou 1 (recu : {j!r})")
        actions = noeud.get("actions")
        if not isinstance(actions, dict) or not actions:
            raise ValueError(f"{chemin} : 'actions' doit etre un dict non vide")
        for nom, sous in actions.items():
            if not isinstance(nom, str) or not nom or "/" in nom:
                raise ValueError(f"{chemin} : nom d'action invalide {nom!r} (texte non vide, sans '/')")
            _valider_arbre(sous, f"{chemin}/{nom}", profondeur + 1, compteur)
    return compteur[0]


@tool
def resoudre_arbre(arbre_json: str | dict = "", tous_les_plans: bool = False,
                   nom_jeu: str = "", n_etapes: int = 3) -> str:
    """Resout un jeu sequentiel a information parfaite par induction a rebours.

    nom_jeu : (prefere) jeu deja construit : "jeu_entree", "ultimatum" ou "mille_pattes".
    n_etapes : seulement pour "mille_pattes" : nombre d'etapes, entre 1 et 50 (defaut 3).
    arbre_json : sinon, l'arbre complet en JSON (max 300 noeuds, 60 niveaux).
        Feuille : {"gains": [g1, g2]}.
        Noeud de decision : {"joueur": 0 ou 1, "actions": {"Nom": sous_arbre}}.
        Sous-jeu simultane : {"sous_jeu": {"A": [[..]], "B": [[..]]}} (max 6x6).
    tous_les_plans : False = un seul plan (premiere action gardee en cas d'egalite) ;
        True = tous les plans optimaux (max 100).
    Retourne toujours un JSON.
        Un seul plan : {"gains": [..], "plan": {noeud: action}, "chemin": [..]}.
        tous_les_plans : {"nb_plans": n, "plans": [{"gains", "plan", "chemin"}, ...]}.
        Le plan donne une action a chaque noeud, hors chemin joue compris.
        Erreur : {"erreur": "message"}.
    """
    try:
        if nom_jeu:
            if nom_jeu not in JEUX_NOMMES:
                return _erreur(f"jeu inconnu : {nom_jeu}. Jeux disponibles : {list(JEUX_NOMMES)}")
            if nom_jeu == "mille_pattes":
                if isinstance(n_etapes, bool) or not 1 <= n_etapes <= MAX_N_ETAPES:
                    return _erreur(f"n_etapes doit etre un entier entre 1 et {MAX_N_ETAPES}")
                arbre = JEUX_NOMMES[nom_jeu](n_etapes)
            else:
                arbre = JEUX_NOMMES[nom_jeu]()
        else:
            if not arbre_json:
                return _erreur("fournir nom_jeu ou arbre_json")
            texte = arbre_json if isinstance(arbre_json, str) else json.dumps(arbre_json)
            if len(texte) > TAILLE_MAX_ARBRE:
                return _erreur(f"arbre trop grand (max {TAILLE_MAX_ARBRE} caracteres)")
            arbre = _lire_arbre(arbre_json)
        try:
            _valider_arbre(arbre)
        except ValueError as e:
            return _erreur(f"arbre invalide : {e}")
        if tous_les_plans:
            plans = backward_induction_tous(arbre, max_plans=MAX_PLANS)
            res = {"nb_plans": len(plans), "plans": plans}
        else:
            res = backward_induction(arbre)
        return json.dumps(res, ensure_ascii=False, allow_nan=False)
    except (ValueError, SyntaxError, KeyError, TypeError, AttributeError,
            RecursionError, MemoryError) as e:
        return _erreur(f"arbre invalide ou non resoluble : {e}")
    except Exception as e:   # noqa: BLE001 - filet de securite : toujours un JSON
        return _erreur(f"erreur inattendue : {type(e).__name__}: {e}")


@tool
def stackelberg(a: float, b: float, c: float) -> str:
    """Equilibre de Stackelberg : demande P = a - b*Q, cout marginal c.

    Parametres (bornes) : 0 <= c < a <= 1000 et 0.01 <= b <= 100.
    Le meneur choisit q1 en premier, le suiveur observe q1 puis choisit q2.
    Retourne toujours un JSON : q_meneur, q_suiveur, Q, prix, profit_meneur,
    profit_suiveur, et "verification_grille" (induction a rebours sur une grille,
    seulement si (a - c) / b <= 200). Erreur : {"erreur": "message"}.
    """
    try:
        for nom, v in (("a", a), ("b", b), ("c", c)):
            if not _est_nombre(v):
                return _erreur(f"{nom} doit etre un nombre fini")
        if not 0.01 <= b <= 100:
            return _erreur("b doit verifier 0.01 <= b <= 100 (b = 0 interdit)")
        if c < 0:
            return _erreur("c doit etre >= 0")
        if a > 1000:
            return _erreur("a doit etre <= 1000")
        if a <= c:
            return _erreur("a doit etre strictement superieur a c (sinon aucune production)")
        res = stackelberg_calcul(a, b, c, verifier=(a - c) / b <= SEUIL_VERIF_GRILLE)
        return json.dumps(res, ensure_ascii=False, allow_nan=False)
    except (ValueError, RecursionError, MemoryError) as e:
        return _erreur(str(e))
    except Exception as e:   # noqa: BLE001 - filet de securite : toujours un JSON
        return _erreur(f"erreur inattendue : {type(e).__name__}: {e}")


# Un argument de mauvais type (ex. a="abc") ne leve plus de ValidationError : JSON d'erreur
for _t in (resoudre_arbre, stackelberg):
    _t.handle_validation_error = _erreur_arguments

TOOLS = [resoudre_arbre, stackelberg] + OUTILS_PROJET2
TOOLS_PAR_NOM = {t.name: t for t in TOOLS}



SYSTEM_PROMPT = (
    "Tu es un assistant de theorie des jeux. "
    "REGLE ABSOLUE : tu ne calcules jamais un equilibre toi-meme. "
    "Tu DOIS appeler un outil avant de repondre. "

    "Utilise les cinq outils suivants selon le jeu : "

    "1. resoudre_arbre : pour les arbres sequentiels "
    "et le jeu d'entree. Pour un jeu connu, utilise nom_jeu. "

    "2. stackelberg(a, b, c) : pour le duopole de Stackelberg. "

    "3. mille_pattes_eps(n) : pour le jeu du mille-pattes "
    "a n etapes, avec n compris entre 1 et 200. "

    "4. ultimatum_eps(total, accepte_indifference) : "
    "pour le jeu de l'ultimatum. "
    "Utilise true si le repondant accepte l'offre zero, "
    "false s'il la refuse et null pour tous les equilibres. "

    "5. sous_jeu_nash(A, B) : pour les equilibres "
    "de Nash purs et mixtes des jeux simultanes. "
    "A et B doivent avoir les memes dimensions. "

    "Apres l'appel, reponds en francais uniquement "
    "a partir des resultats renvoyes par l'outil. "
    "Si l'outil retourne une erreur, explique-la sans inventer."
)

RAPPEL_OUTIL = (
    "Tu n'as appele aucun outil. "
    "Appelle l'outil adapte : resoudre_arbre, stackelberg, "
    "mille_pattes_eps, ultimatum_eps ou sous_jeu_nash. "
    "N'invente aucun resultat."
)

ETIQUETTE_SCRIPTE = "[scripte]"   # toute sortie du faux modele porte cette etiquette (regle n3)


# ----------------------------------------------------------------------------
# 3. Agent : boucle d'appel d'outils (modele reel ou faux modele)
# ----------------------------------------------------------------------------
class FauxModele:
    """Faux modele SCRIPTE (sans Ollama) pour tester l'agent hors ligne.

    appels : liste d'appels d'outils emis au premier tour, ex.
             [{"name": "resoudre_arbre", "args": {"nom_jeu": "jeu_entree"}}].
             Liste vide : le faux modele ne demande jamais d'outil (test du rappel).
    Apres les resultats d'outils, il repond par un texte qui commence par l'etiquette
    "[scripte]" : on ne confond ainsi jamais une sortie scriptee avec celle d'un vrai LLM.
    """
    scripte = True

    def __init__(self, appels=None):
        self.appels = list(appels or [])
        self.nb_invocations = 0

    def bind_tools(self, tools):
        return self          # meme interface qu'un modele LangChain

    def invoke(self, messages):
        from langchain_core.messages import AIMessage
        self.nb_invocations += 1
        deja_repondu = any(isinstance(m, ToolMessage) for m in messages)
        if self.appels and not deja_repondu:
            calls = [{"name": a["name"], "args": a["args"], "id": f"scripte_{i}"}
                     for i, a in enumerate(self.appels)]
            return AIMessage(content="", tool_calls=calls)
        resultats = [m.content for m in messages if isinstance(m, ToolMessage)]
        if resultats:
            return AIMessage(content=f"{ETIQUETTE_SCRIPTE} Resultat de l'outil : {resultats[-1]}")
        return AIMessage(content=f"{ETIQUETTE_SCRIPTE} Reponse sans appel d'outil.")


def executer_agent(question: str, llm=None, max_tours: int = 4, verbose: bool = False,
                   exiger_outil: bool = True, max_rappels: int = 2) -> dict:
    """Boucle simple : le modele appelle les outils jusqu'a donner sa reponse finale.

    exiger_outil : si le modele repond sans avoir appele d'outil, on le rappelle a l'ordre
                   (au plus max_rappels fois) au lieu d'accepter une reponse inventee.
    Retourne {"reponse", "appels": [{"nom", "args", "resultat"}], "tours", "rappels",
              "scripte", "outil_appele"} pour que les tests puissent verifier les appels.
    """
    llm = llm or get_llm()
    llm_outils = llm.bind_tools(TOOLS)
    scripte = bool(getattr(llm, "scripte", False))
    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(question)]
    appels, rappels, tours, reponse = [], 0, 0, None
    for _ in range(max_tours):
        tours += 1
        reponse = llm_outils.invoke(messages)
        messages.append(reponse)
        if verbose:
            print("[modele scripte]" if scripte else "[modele]",
                  reponse.content or "(appel d'outil)")
        if not reponse.tool_calls:
            if exiger_outil and not appels and rappels < max_rappels:
                rappels += 1
                if verbose:
                    print("[rappel] aucun outil appele, on relance le modele")
                messages.append(HumanMessage(RAPPEL_OUTIL))
                continue
            break
        for appel in reponse.tool_calls:
            if verbose:
                print("[outil]", appel["name"], appel["args"])
            outil = TOOLS_PAR_NOM.get(appel["name"])
            try:
                sortie = outil.invoke(appel["args"]) if outil else _erreur("outil inconnu")
            except Exception as e:   # erreur renvoyee au modele plutot que plantage
                sortie = _erreur(f"appel d'outil invalide : {e}")
            if verbose:
                print("[resultat]", sortie)
            appels.append({"nom": appel["name"], "args": appel["args"], "resultat": sortie})
            messages.append(ToolMessage(content=sortie, tool_call_id=appel["id"]))
    return {"reponse": reponse.content if reponse is not None else "", "appels": appels,
            "tours": tours, "rappels": rappels, "scripte": scripte,
            "outil_appele": bool(appels)}


def lancer_agent(question: str, llm=None, max_tours: int = 4, verbose: bool = False) -> str:
    """Version simple : renvoie seulement le texte de la reponse finale."""
    return executer_agent(question, llm, max_tours, verbose)["reponse"]


QUESTIONS = {
    "jeu_entree": ("Resous le jeu d'entree (nom_jeu = jeu_entree) : E choisit Entrer ou "
                   "Rester_dehors ; si E entre, M choisit Accepter ou Combattre. "
                   "Quel est l'equilibre ?"),
    "mille_pattes": "Resous le mille-pattes a 5 etapes. Que fait le premier joueur ?",
    "stackelberg": ("Duopole de Stackelberg avec a = 100, b = 1, c = 10. "
                    "Quelles quantites choisissent le meneur et le suiveur ?"),
}


def question_jeu_entree() -> str:
    return QUESTIONS["jeu_entree"]


# Scenarios du faux modele (appels d'outils scriptes) : un par question
SCENARIOS_SCRIPTES = {
    "jeu_entree": [{"name": "resoudre_arbre", "args": {"nom_jeu": "jeu_entree"}}],
    "mille_pattes": [{"name": "resoudre_arbre",
                      "args": {"nom_jeu": "mille_pattes", "n_etapes": 5}}],
    "stackelberg": [{"name": "stackelberg", "args": {"a": 100, "b": 1, "c": 10}}],
}


# 4. Demonstration rapide
#    python agent_tj_sma.py             : outils seuls, avec .invoke() (sans LLM)
#    python agent_tj_sma.py --scripte   : + agent avec FAUX modele (sans Ollama, "scripte")
#    python agent_tj_sma.py --llm       : + agent avec Ollama (verbose=True)
if __name__ == "__main__":
    egalite = {"joueur": 0, "actions": {"G": {"gains": [1, 0]}, "D": {"gains": [1, 5]}}}
    print("jeu d'entree      :", resoudre_arbre.invoke({"nom_jeu": "jeu_entree"}))
    print("mille-pattes n=5  :", resoudre_arbre.invoke({"nom_jeu": "mille_pattes", "n_etapes": 5}))
    print("egalite, 2 plans  :", resoudre_arbre.invoke(
        {"arbre_json": json.dumps(egalite), "tous_les_plans": True}))
    print("stackelberg       :", stackelberg.invoke({"a": 100, "b": 1, "c": 10}))
    print("erreur (a <= c)   :", stackelberg.invoke({"a": 10, "b": 1, "c": 10}))
    print("erreur (joueur 3) :", resoudre_arbre.invoke(
        {"arbre_json": json.dumps({"joueur": 3, "actions": {"a": {"gains": [1, 2]}}})}))

    if "--scripte" in sys.argv:   # sans Ollama : toutes les sorties sont etiquetees "scripte"
        for nom, scenario in SCENARIOS_SCRIPTES.items():
            print(f"\n=== agent avec FAUX modele {ETIQUETTE_SCRIPTE} : {nom} ===")
            res = executer_agent(QUESTIONS[nom], FauxModele(scenario), verbose=True)
            print("outil appele :", res["outil_appele"], "| tours :", res["tours"])

    if "--llm" in sys.argv:       # necessite Ollama lance
        for nom in QUESTIONS:
            print(f"\n=== agent avec Ollama (verbose) : {nom} ===")
            executer_agent(QUESTIONS[nom], verbose=True)