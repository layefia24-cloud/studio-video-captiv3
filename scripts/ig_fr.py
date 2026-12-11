#!/usr/bin/env python3
"""Outils du pack instagram-agent (MIT, Jake Schincariol) réglés pour le français.

Les cinq outils d'origine sont copiés tels quels dans .claude/skills/ig-*.
Ils sont écrits pour l'anglais : ils ne comptent pas « onze » comme un chiffre,
ne voient pas « tu » comme une adresse au spectateur, et minutent à 165 mots
par minute alors que nos voix off françaises en disent environ 240. Ce script
charge chaque outil, remplace ses listes de mots par des listes françaises,
puis lance l'outil sans toucher au fichier d'origine.

  python3 scripts/ig_fr.py hook --hook "Il existe onze assistants Claude gratuits"
  python3 scripts/ig_fr.py hook hooks.txt          # un hook par ligne, classés
  python3 scripts/ig_fr.py beats voix.txt --target 40
  python3 scripts/ig_fr.py human voix.txt -o voix_propre.txt --report
  python3 scripts/ig_fr.py detect voix.txt [voix_propre.txt]
  python3 scripts/ig_fr.py caption legende.txt --keywords "Claude,bourse"
  python3 scripts/ig_fr.py installer               # copie le pack dans ~/.claude

« Challenge IA. » et « Jour N du challenge IA. » en tête de texte sont retirés
avant la note du hook et du minutage : c'est l'ouverture fixe de la série, pas
le hook. Leur durée est rendue à part par « beats ».
"""
import importlib.util
import json
import os
import re
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(ICI)
SKILLS = os.path.join(KIT, ".claude", "skills")
LEX_FR = os.path.join(ICI, "ig_fr_slop.json")
WPM_FR = 240  # mesuré sur nos voix off : 219 à 262 mots par minute

OUVERTURE = re.compile(r"^\s*(?:jour\s+\S+\s+du\s+)?challenge\s+ia\s*[.!:,]?\s*", re.I)

LETTRES = "A-Za-zÀ-ÖØ-öø-ÿŒœ"
MOT = re.compile(rf"[{LETTRES}0-9$€%'’-]+")
MAJ = "A-ZÀ-ÖØ-ÞŒ"
MIN = "a-zà-öø-ÿœ"
NOMBRES_DITS = {
    "zéro", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf",
    "dix", "onze", "douze", "treize", "quatorze", "quinze", "seize", "vingt",
    "trente", "quarante", "cinquante", "soixante", "cent", "cents", "mille",
    "million", "millions", "milliard", "milliards", "moitié", "double", "triple",
    "dizaine", "dizaines", "centaine", "centaines", "milliers",
}
ARGENT = {
    "euro", "euros", "franc", "francs", "fcfa", "dollar", "dollars", "pourcent",
    "salaire", "loyer", "bénéfice", "bénéfices", "chiffre", "prix", "gratuit",
    "gratuits", "gratuite", "gratuites", "payant", "payante",
}
NOMBRE_RE = re.compile(
    r"\b\d[\d\s.,]*(?:\s?(?:%|€|\$|k\b|fcfa\b|h\b|min\b|minutes?\b|secondes?\b"
    r"|jours?\b|semaines?\b|mois\b|ans?\b|années?\b))?", re.I)
NOMBRE_DIT_RE = re.compile(r"\b(?:" + "|".join(sorted(NOMBRES_DITS, key=len, reverse=True)) + r")\b", re.I)
PROPRE_RE = re.compile(rf"(?<![.!?]\s)(?<!^)\b[{MAJ}][{MIN}]{{2,}}\b|\b[A-Z]{{2,}}\b", re.M)

ENJEU = {
    "jamais", "personne", "rien", "pas", "plus", "faux", "fausse", "erreur", "erreurs",
    "perdu", "perdre", "perds", "coûte", "coûtent", "gratuit", "gratuits", "gratuite",
    "payé", "payer", "paies", "secret", "secrets", "caché", "cachée", "interdit",
    "avant", "sans", "seulement", "juste", "mais", "sauf", "problème", "risque",
    "danger", "attention", "arrête", "stop", "remplace", "remplacé", "remplacer",
    "supprime", "supprimé", "viré", "pire", "déteste", "arnaque", "vérité", "mensonge",
    "déjà", "encore", "vraiment", "fini", "terminé", "oublie", "piège", "premier",
    "première", "dernier", "dernière", "toujours", "aucun", "aucune", "moins", "contre",
    "enfin", "ni", "jusqu'à", "au lieu", "plutôt", "personne", "regrette",
}
OUVERTURES_MOLLES = [
    "alors", "donc", "bon", "ok", "okay", "salut", "bonjour", "hello", "coucou",
    "aujourd'hui", "en gros", "franchement", "écoute", "écoutez", "euh", "bref",
    "je voulais", "je vais", "dans cette", "dans ce", "il y a", "c'est", "voici",
    "est-ce que", "tu sais", "vous savez", "on va", "petite", "petit", "hey",
]
IMPERATIFS = {
    "arrête", "arrêtez", "vole", "copie", "supprime", "essaie", "regarde", "lis",
    "enregistre", "sauvegarde", "utilise", "construis", "fais", "écris", "envoie",
    "prends", "commence", "mets", "lance", "teste", "installe", "tape", "colle",
    "oublie", "ne", "n'", "jamais", "toujours", "garde", "change", "demande",
}
VIDE = {
    "le", "la", "les", "l", "un", "une", "des", "de", "du", "d", "et", "ou", "mais",
    "si", "à", "au", "aux", "en", "dans", "sur", "pour", "par", "avec", "que", "qu",
    "qui", "ce", "c", "ça", "cet", "cette", "ces", "il", "elle", "on", "ils", "elles",
    "tu", "te", "t", "toi", "ton", "ta", "tes", "je", "j", "me", "m", "moi", "mon", "ma",
    "mes", "nous", "vous", "votre", "vos", "est", "sont", "a", "as", "ai", "ne", "n",
    "pas", "plus", "y", "se", "s", "son", "sa", "ses", "leur", "leurs", "tout", "tous",
    "juste", "même", "the", "a", "and",
}
# Chiffre, nombre dit (sans tenir compte des majuscules) ou nom propre.
CONCRET_RE = re.compile(r"\d|(?i:" + NOMBRE_DIT_RE.pattern + ")|" + PROPRE_RE.pattern, re.M)
TU_RE = re.compile(r"\b(?:tu|toi|ton|ta|tes|te|t'|t’|vous|votre|vos|toi-même)", re.I)
JE_RE = re.compile(r"\b(?:je|j'|j’|moi|mon|ma|mes|nous|notre|nos|on)\b", re.I)
# Marques de l'oral : le français écrit n'a pas de contractions, mais un texte dit
# à voix haute en a d'autres (ça, t'as, y'a, on, du coup, genre, hein…).
ORAL_RE = re.compile(
    r"\b(?:ça|t'as|t’as|t'es|t’es|y'a|y’a|j'te|j’te|du coup|genre|carrément|franchement"
    r"|en vrai|hein|bref|ouais|truc|trucs|grave|perso|pile|direct)\b|\bon\b", re.I)


def charger(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sans_ouverture(texte):
    m = OUVERTURE.match(texte)
    return (texte[m.end():], m.group(0).strip()) if m else (texte, "")


def mots(texte):
    return MOT.findall(re.sub(r"(?<=\d)[\s,.](?=\d{3}\b)", "", texte))


def bas(liste):
    return [m.lower().strip("'’") for m in liste]


# ---------------------------------------------------------------- hookscore
def hook(argv):
    h = charger(os.path.join(SKILLS, "ig-reel", "hookscore.py"), "hookscore")
    h.WORD_RE = MOT
    h.NUMBER_RE = NOMBRE_RE
    h.PROPER_RE = re.compile(rf"(?<!^)\b[{MAJ}][{MIN}]{{2,}}\b|\b[A-Z]{{2,}}\b")
    h.SPOKEN_NUMBERS = NOMBRES_DITS | h.SPOKEN_NUMBERS
    h.MONEY_WORDS = ARGENT | h.MONEY_WORDS
    h.STAKES = ENJEU | h.STAKES
    h.WEAK_OPENERS = OUVERTURES_MOLLES + h.WEAK_OPENERS
    h.IMPERATIVES = IMPERATIFS | h.IMPERATIVES
    h.words = mots
    h.DEALBREAKERS = [
        (re.compile(r"(?i)^\s*(?:arrête de scroller|ne scrolle pas|stop scrolling)"),
         "Commence par « arrête de scroller ». Demander l'attention prouve qu'on ne l'a pas encore."),
        (re.compile(r"(?i)\b(?:dans (?:cette|la) vidéo|dans ce reel|je vais te montrer|je vais vous montrer)\b"),
         "Préambule de vidéo. Supprime-le et ouvre sur le résultat."),
        (re.compile(r"(?i)^\s*(?:salut|bonjour|coucou|hello|hey)\b"),
         "Salutation. Personne n'est venu sur le fil pour être salué."),
        (h.HASHTAG_RE, "Hashtag dans le hook."),
        (h.EMOJI_RE, "Emoji dans le hook."),
    ]

    def longueur(texte):
        n = len(mots(texte))
        secs = n / (WPM_FR / 60)
        chars = len(texte.strip())
        # Le français met plus de mots (articles, « ne… pas ») pour la même idée.
        if 5 <= n <= 14:
            score = 100.0
        elif n < 5:
            score = h.clamp(100 - (5 - n) * 20)
        else:
            score = h.clamp(100 - (n - 14) * 11)
        if chars > 75:
            score -= 12
        return h.clamp(score), f"{n} mots, {chars} caractères, ~{secs:.1f} s dit (5 à 14 mots)"

    def adresse(texte):
        w = bas(mots(texte))
        if TU_RE.search(texte):
            return 100.0, "parle au spectateur (tu / vous)"
        if w and w[0] in IMPERATIFS:
            return 90.0, f"ouvre sur un impératif (« {w[0]} »)"
        if JE_RE.search(texte):
            return 70.0, "première personne, sans s'adresser au spectateur"
        return 35.0, "troisième personne, personne dans la pièce"

    h.check_length = longueur
    h.check_address = adresse

    # Retire l'ouverture fixe de la série avant de noter.
    run = h.run
    h.run = lambda texte: run(sans_ouverture(texte)[0] or texte)
    sys.argv = ["hookscore.py"] + argv
    h.main()


# ---------------------------------------------------------------- beats
def beats(argv):
    b = charger(os.path.join(SKILLS, "ig-reel", "beats.py"), "beats")
    b.WORD_RE = MOT
    b.words = mots
    b.CONCRETE_RE = CONCRET_RE
    b.STOPWORDS = VIDE | b.STOPWORDS
    if "--wpm" not in argv:
        argv = argv + ["--wpm", str(WPM_FR)]
    # Retire l'ouverture fixe et dit combien elle prend.
    fichiers = [a for a in argv if not a.startswith("-") and os.path.isfile(a)]
    if fichiers:
        brut = open(fichiers[0], encoding="utf-8").read()
        reste, ouv = sans_ouverture(brut)
        if ouv:
            wpm = float(argv[argv.index("--wpm") + 1])
            d = len(mots(ouv)) / (wpm / 60)
            print(f"Ouverture fixe « {ouv} » retirée du minutage (~{d:.1f} s à ajouter).")
            tmp = fichiers[0] + ".sans_ouverture.txt"
            open(tmp, "w", encoding="utf-8").write(reste)
            argv = [tmp if a == fichiers[0] else a for a in argv]
            if "--target" in argv:
                i = argv.index("--target") + 1
                argv[i] = f"{max(float(argv[i]) - d, 1):.1f}"
    sys.argv = ["beats.py"] + argv
    try:
        b.main()
    finally:
        if fichiers and os.path.exists(fichiers[0] + ".sans_ouverture.txt"):
            os.remove(fichiers[0] + ".sans_ouverture.txt")


# ---------------------------------------------------------------- humanizer
def lexique_fr():
    en = json.load(open(os.path.join(SKILLS, "ig-human", "slop.json"), encoding="utf-8"))
    fr = json.load(open(LEX_FR, encoding="utf-8"))
    # Caractères invisibles et typographie : ceux d'origine, sans les guillemets
    # et apostrophes courbes, qui sont la typographie normale en français.
    typo = [t for t in en["typographic"] if t["from"] not in "‘’“”"]
    return {"version": fr.get("version", 1), "note": fr.get("note", ""),
            "invisible": en["invisible"], "typographic": typo,
            "words": fr["words"], "phrases": fr["phrases"],
            "structures": fr["structures"]}


def _lex_temp():
    chemin = os.path.join(os.environ.get("TMPDIR", "/tmp"), "ig_fr_lexique.json")
    json.dump(lexique_fr(), open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    return chemin


def human(argv):
    m = charger(os.path.join(SKILLS, "ig-human", "humanize.py"), "humanize")
    m.LEX = _lex_temp()

    def majuscules(original, texte):
        # Même règle que l'original, avec les lettres accentuées (ça, à, été…).
        debuts = re.findall(rf"(?:^|[.!?]\s+|\n)\s*([{LETTRES}])", original)
        if not debuts or sum(1 for c in debuts if c.isupper()) * 2 < len(debuts):
            return texte
        return re.sub(rf"(?:^|(?<=[.!?] )|(?<=[.!?]\n)|(?<=\n))\s*([{MIN}])",
                      lambda x: x.group(0)[:-1] + x.group(1).upper(), texte)

    m.restore_capitals = majuscules

    lexical = m.pass_lexical

    def lexical_fr(texte, lex):
        # L'original colle « : ? ! ; » au mot d'avant (règle anglaise). En français,
        # on garde l'espace qui les précède.
        proteges = {" :": "\x01", " ?": "\x02", " !": "\x03", " ;": "\x04",
                    " :": "\x05", " ?": "\x06", " !": "\x07", " ;": "\x0e"}
        for a, b in proteges.items():
            texte = texte.replace(a, b)
        texte, hits = lexical(texte, lex)
        for a, b in proteges.items():
            texte = texte.replace(b, a)
        return texte, hits

    m.pass_lexical = lexical_fr
    if "--lexicon" not in argv:
        argv = argv + ["--lexicon", m.LEX]
    sys.argv = ["humanize.py"] + argv
    m.main()


def detect(argv):
    d = charger(os.path.join(SKILLS, "ig-human", "detect.py"), "detect")
    d.WORD_RE = re.compile(rf"[{LETTRES}'’]+")
    d.CONTRACTIONS = ORAL_RE
    d.PRONOUNS = re.compile(TU_RE.pattern + r"|" + JE_RE.pattern, re.I)
    d.NUMBERS = re.compile(r"\b\d[\d,.]*\s?%?|" + NOMBRE_DIT_RE.pattern, re.I)
    d.PROPER = PROPRE_RE
    empreinte = d.check_fingerprint

    def empreinte_fr(texte):
        # Les espaces insécables avant : ; ! ? et dans « » sont la règle en français.
        return empreinte(re.sub(r"[  ](?=[:;!?»])|(?<=«)[  ]", " ", texte))

    d.check_fingerprint = empreinte_fr
    if "--lexicon" not in argv:
        argv = argv + ["--lexicon", _lex_temp()]
    sys.argv = ["detect.py"] + argv
    d.main()


# ---------------------------------------------------------------- caption
def caption(argv):
    c = charger(os.path.join(SKILLS, "ig-caption", "caption.py"), "caption")
    c.CONCRETE_RE = CONCRET_RE
    c.HASHTAG_RE = re.compile(rf"(?:^|\s)(#[{LETTRES}0-9_]+)")
    c.ASKS = [
        (re.compile(r"(?i)\bcommente(?:z)?\s+(?:le mot\s+)?[«\"]?\s*[A-Z0-9]{2,}\b"), "commenter un mot-clé"),
        (re.compile(r"(?i)\b(?:écris|écrivez)[- ]moi\b|\ben (?:dm|mp|message privé)\b"), "message privé"),
        (re.compile(r"(?i)\b(?:enregistre|sauvegarde)(?:-la|-le|z)?\b"), "enregistrer"),
        (re.compile(r"(?i)\b(?:partage|envoie)(?:-la|-le)? à\b"), "partager"),
        (re.compile(r"(?i)\babonne[- ]toi\b|\bsuis[- ]moi\b"), "s'abonner"),
        (re.compile(r"(?i)\blien (?:dans|en) (?:ma )?bio\b"), "lien en bio"),
        (re.compile(r"(?i)\bdis[- ]moi\b|\btu préfères\b|\blequel\b|\blaquelle\b"), "répondre à une question"),
    ] + c.ASKS
    sys.argv = ["caption.py"] + argv
    c.main()


# ---------------------------------------------------------------- installer
def installer(argv):
    """Copie le pack dans ~/.claude (skills globales + voice.md de la marque)."""
    dest = os.path.expanduser("~/.claude/skills")
    os.makedirs(dest, exist_ok=True)
    for nom in sorted(os.listdir(SKILLS)):
        if nom.startswith("ig-"):
            shutil.copytree(os.path.join(SKILLS, nom), os.path.join(dest, nom), dirs_exist_ok=True)
    voix = os.path.join(KIT, "references", "ig-voice.md")
    cible = os.path.expanduser("~/.claude/instagram/voice.md")
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    print(f"✓ 13 skills ig-* copiées dans {dest}")
    if os.path.exists(voix):
        shutil.copy(voix, cible)
        print(f"✓ voix de la marque copiée dans {cible}")
    else:
        print(f"✗ {voix} introuvable : voix de la marque non copiée")


OUTILS = {"hook": hook, "beats": beats, "human": human, "detect": detect,
          "caption": caption, "installer": installer}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in OUTILS:
        print(__doc__)
        sys.exit(1)
    OUTILS[sys.argv[1]](sys.argv[2:])
