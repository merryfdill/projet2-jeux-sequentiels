"""
scripts/verifier_livraison.py - Verifie qu'une livraison zippee s'installe et se lance (S7).

Usage (depuis la racine du depot, tout etant commite et pousse) :
    python scripts/verifier_livraison.py                    # git archive -> venv propre -> pip -> tests -> demos
    python scripts/verifier_livraison.py --zip ..\\projet2_groupe2_code.zip   # verifier un zip deja cree
    python scripts/verifier_livraison.py --sans-installation                 # saute venv/pip (environnement courant)

Etapes : (1) contenu du zip, (2) audit statique de l'agent, (3) installation dans un venv propre,
(4) tests pytest, (5) demonstrations. Code de sortie 0 si tout est OK (les [ATTENTION] ne bloquent pas).
"""
import argparse
import ast
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

RACINE_DEPOT = pathlib.Path(__file__).resolve().parents[1]

OBLIGATOIRES = ["README.md", "requirements.txt", "agent_tj_sma.py", "src/__init__.py", "src/jeux.py",
                "src/agents_llm.py", "src/outils_projet2.py", "tests"]
LIVRABLES_PROF = [                       # exiges par le sujet : signales mais non bloquants ici
    ("fiche de lecture", ["docs/fiche_de_lecture*"]),
    ("Gantt previsionnel", ["docs/gantt_previsionnel*"]),
    ("Gantt realise", ["docs/gantt_realise*"]),
    ("source editable du Gantt", ["docs/gantt*.mmd", "docs/gantt*.xlsx", "docs/gantt*.gan"]),
    ("sources du rapport (LaTeX/Word)", ["docs/rapport/**/*.tex", "docs/rapport/**/*.docx", "docs/**/*.tex",
                                         "docs/**/*.docx", "rapport/**/*.tex"]),
]
OUTILS_ATTENDUS = ["mille_pattes_eps", "ultimatum_eps", "sous_jeu_nash"]
DEMOS = [["-m", "src.jeux"],
         ["-m", "src.agents_llm", "--jeu", "ultimatum", "--n", "3"],
         ["-m", "src.agents_llm", "--jeu", "entree", "--n", "3"],
         ["-m", "src.graphiques"]]

resultats = []


def noter(statut, message):
    resultats.append(statut)
    print(f"[{statut}] {message}")


def lancer(cmd, cwd, delai=900):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=delai, env=env)
    except subprocess.TimeoutExpired:
        return False, "delai depasse"
    return r.returncode == 0, (r.stdout or "") + (r.stderr or "")


def fin_sortie(texte, n=8):
    return "\n      ".join(texte.strip().splitlines()[-n:])


def creer_zip(dossier_tmp):
    chemin = pathlib.Path(dossier_tmp) / "livraison.zip"
    ok, sortie = lancer(["git", "archive", "--format=zip", "-o", str(chemin), "HEAD"], RACINE_DEPOT)
    if not ok:
        sys.exit("git archive a echoue (depot git requis, tout commite) :\n" + sortie)
    return chemin


def extraire(zip_path, dossier):
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(dossier)


def verifier_fichiers(racine):
    print("\n== 1. Contenu de la livraison ==")
    for chemin in OBLIGATOIRES:
        noter("OK" if (racine / chemin).exists() else "ECHEC", f"present : {chemin}")
    for nom, motifs in LIVRABLES_PROF:
        trouve = any(list(racine.glob(m)) for m in motifs)
        noter("OK" if trouve else "ATTENTION", f"{nom}" + ("" if trouve else " : introuvable (a ajouter avant la remise)"))
    for parasite in (".venv", "__pycache__", ".pytest_cache"):
        if any(racine.rglob(parasite)):
            noter("ATTENTION", f"dossier inutile dans le zip : {parasite}")


def auditer_agent(racine):
    print("\n== 2. Audit statique de l'agent ==")
    fichier = racine / "agent_tj_sma.py"
    if not fichier.exists():
        return
    texte = fichier.read_text(encoding="utf-8-sig", errors="replace")
    outils = re.findall(r"^@tool[^\n]*\n(?:@[^\n]*\n)*def\s+(\w+)\s*\(", texte, re.M)
    print(f"      outils @tool definis dans agent_tj_sma.py ({len(outils)}) : {', '.join(outils) or '-'}")
    doublons = {o for o in outils if outils.count(o) > 1}
    noter("ECHEC" if doublons else "OK", "pas de nom d'outil en double" if not doublons else f"doublons : {doublons}")
    relie = "OUTILS_PROJET2" in texte or all(o in texte for o in OUTILS_ATTENDUS)
    noter("OK" if relie else "ATTENTION",
          "les outils de src/outils_projet2.py sont branches a l'agent" if relie
          else "les outils de src/outils_projet2.py ne sont PAS branches dans agent_tj_sma.py")
    noter("OK" if len(outils) >= 10 else "ATTENTION",
          f"{len(outils)} outils @tool dans agent_tj_sma.py (le cours en a 10 : l'agent part-il bien du cours ?)")
    dangereux = []
    for f in list(racine.glob("*.py")) + list((racine / "src").glob("*.py")):
        try:
            arbre = ast.parse(f.read_text(encoding="utf-8-sig", errors="replace"))
        except SyntaxError as e:
            noter("ECHEC", f"syntaxe invalide dans {f.name} : {e}")
            continue
        for noeud in ast.walk(arbre):          # vrais appels eval()/exec(), pas les simples mentions
            if (isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Name)
                    and noeud.func.id in ("eval", "exec")):
                dangereux.append(f"{f.name}:{noeud.lineno}")
    noter("ECHEC" if dangereux else "OK", "aucun eval()/exec()" if not dangereux else f"eval/exec trouves : {dangereux}")


def installer(racine, tmp, sans_installation):
    print("\n== 3. Installation ==")
    if sans_installation:
        noter("OK", "installation sautee (--sans-installation) : environnement courant utilise")
        return sys.executable
    venv = pathlib.Path(tmp) / "venv"
    ok, sortie = lancer([sys.executable, "-m", "venv", str(venv)], racine)
    noter("OK" if ok else "ECHEC", "creation d'un environnement virtuel propre")
    if not ok:
        print("      " + fin_sortie(sortie))
        return None
    py = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    ok, sortie = lancer([str(py), "-m", "pip", "install", "-q", "-r", "requirements.txt"], racine)
    noter("OK" if ok else "ECHEC", "pip install -r requirements.txt")
    if not ok:
        print("      " + fin_sortie(sortie))
        return None
    return str(py)


def executer(racine, py):
    print("\n== 4. Tests ==")
    ok, sortie = lancer([py, "-c", "import ast,sys; ast.parse(open('agent_tj_sma.py', encoding='utf-8-sig').read())"], racine)
    noter("OK" if ok else "ECHEC", "agent_tj_sma.py : syntaxe valide")
    ok, sortie = lancer([py, "-m", "pytest", "-q"], racine)
    resume = sortie.strip().splitlines()[-1] if sortie.strip() else ""
    noter("OK" if ok else "ECHEC", f"pytest : {resume}")
    if not ok:
        print("      " + fin_sortie(sortie, 15))
    print("\n== 5. Demonstrations ==")
    for args in DEMOS:
        ok, sortie = lancer([py] + args, racine)
        noter("OK" if ok else "ECHEC", "python " + " ".join(args))
        if not ok:
            print("      " + fin_sortie(sortie))


def principal():
    ap = argparse.ArgumentParser(description="Verifie la livraison zippee du projet")
    ap.add_argument("--zip", help="zip a verifier (sinon : git archive HEAD)")
    ap.add_argument("--sans-installation", action="store_true", help="ne cree pas de venv, n'installe rien")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        zip_path = pathlib.Path(a.zip).resolve() if a.zip else creer_zip(tmp)
        dossier = pathlib.Path(tmp) / "extrait"
        extraire(zip_path, dossier)
        racines = [p for p in dossier.iterdir()]
        racine = racines[0] if len(racines) == 1 and racines[0].is_dir() else dossier
        print(f"Livraison verifiee : {zip_path.name} ({sum(1 for _ in racine.rglob('*') if _.is_file())} fichiers)")
        verifier_fichiers(racine)
        auditer_agent(racine)
        py = installer(racine, tmp, a.sans_installation)
        if py:
            executer(racine, py)
    echecs, attentions = resultats.count("ECHEC"), resultats.count("ATTENTION")
    print(f"\nBILAN : {resultats.count('OK')} OK, {attentions} ATTENTION, {echecs} ECHEC")
    print("LIVRAISON PRETE" if not echecs else "A CORRIGER avant la remise")
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    principal()
