#!/usr/bin/env python3
"""Faire regarder une vidéo entière (images + son) par Gemini et récupérer sa réponse en texte.

Usage :
  python3 gemini_video.py VIDEO [-p "question"] [-m modele] [--fps N] [--debut 0:30 --fin 1:45] [--json]
  VIDEO = fichier local (mp4, mov, webm…) ou lien YouTube public.

Sans -p, Gemini rend un compte rendu complet horodaté (plans, texte à l'écran, paroles, musique, rythme).
Clé : variable GEMINI_API_KEY (ou GOOGLE_API_KEY). Aucune dépendance : bibliothèque standard seulement.
"""
import argparse, json, mimetypes, os, sys, time, urllib.error, urllib.request

API = "https://generativelanguage.googleapis.com"
MODELES = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]

PROMPT_DEFAUT = """Regarde cette vidéo en entier, image ET son, comme un monteur professionnel.
Rends un compte rendu en français, horodaté [mm:ss], avec :
1. Résumé en 3 phrases (sujet, public visé, objectif).
2. Déroulé plan par plan : ce qu'on voit (cadrage, personnes, décor, mouvements, transitions).
3. Tout le texte affiché à l'écran (sous-titres, titres, prix, boutons), mot pour mot.
4. Transcription de la parole, mot pour mot, avec qui parle.
5. Son : musique (style, moments forts), effets sonores, silences, qualité audio.
6. Rythme et montage : durée des plans, temps morts, moments où l'attention risque de décrocher.
7. Problèmes repérés (fautes, texte coupé, son trop fort/faible, image floue, désynchronisation).
N'invente rien : si un élément est illisible ou inaudible, dis-le."""


def cle():
    k = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not k:
        sys.exit("GEMINI_API_KEY manquante.")
    return k


def requete(url, data=None, headers=None, methode=None):
    h = {"x-goog-api-key": cle(), **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=h, method=methode)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def envoyer(chemin):
    """Envoie le fichier par l'API Files (envoi en plusieurs morceaux) et attend qu'il soit prêt."""
    taille = os.path.getsize(chemin)
    mime = mimetypes.guess_type(chemin)[0] or "video/mp4"
    st, h, b = requete(f"{API}/upload/v1beta/files", json.dumps({"file": {"display_name": os.path.basename(chemin)}}).encode(), {
        "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(taille), "X-Goog-Upload-Header-Content-Type": mime,
        "Content-Type": "application/json"}, "POST")
    url = {k.lower(): v for k, v in h.items()}.get("x-goog-upload-url")
    if st != 200 or not url:
        sys.exit(f"Envoi refusé ({st}) : {b[:400].decode(errors='replace')}")
    morceau, pos = 8 * 1024 * 1024, 0
    with open(chemin, "rb") as f:
        while True:
            data = f.read(morceau)
            fin = pos + len(data) >= taille
            st, _, b = requete(url, data, {"X-Goog-Upload-Offset": str(pos),
                                           "X-Goog-Upload-Command": "upload, finalize" if fin else "upload"}, "POST")
            pos += len(data)
            if fin:
                break
    if st != 200:
        sys.exit(f"Envoi échoué ({st}) : {b[:400].decode(errors='replace')}")
    fichier = json.loads(b)["file"]
    print(f"Envoyé ({taille / 1e6:.1f} Mo), traitement par Google…", file=sys.stderr)
    while fichier.get("state") == "PROCESSING":
        time.sleep(3)
        _, _, b = requete(f"{API}/v1beta/{fichier['name']}")
        fichier = json.loads(b)
    if fichier.get("state") != "ACTIVE":
        sys.exit(f"Google n'a pas pu traiter la vidéo : {fichier}")
    return fichier


def secondes(t):
    if t is None:
        return None
    s = 0.0
    for p in str(t).split(":"):
        s = s * 60 + float(p)
    return f"{s:g}s"


def analyser(partie_video, prompt, modeles, json_out):
    corps = {"contents": [{"parts": [partie_video, {"text": prompt}]}]}
    if json_out:
        corps["generationConfig"] = {"responseMimeType": "application/json"}
    derniere = ""
    for m in modeles:
        for essai in range(3):
            st, _, b = requete(f"{API}/v1beta/models/{m}:generateContent", json.dumps(corps).encode(),
                               {"Content-Type": "application/json"}, "POST")
            if st == 200:
                d = json.loads(b)
                cand = (d.get("candidates") or [{}])[0]
                texte = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
                if texte:
                    u = d.get("usageMetadata", {})
                    print(f"Modèle : {m} · jetons entrée {u.get('promptTokenCount')} / sortie {u.get('candidatesTokenCount')}", file=sys.stderr)
                    return texte
                derniere = f"{m}: réponse vide ({cand.get('finishReason')})"
                break
            derniere = f"{m}: HTTP {st} {b[:300].decode(errors='replace')}"
            if st in (500, 503) and essai < 2:
                time.sleep(5 * (essai + 1))
                continue
            break  # 404/429/400 : on passe au modèle suivant
        print(f"… {derniere.splitlines()[0][:200]}", file=sys.stderr)
    sys.exit(f"Aucun modèle n'a pu analyser la vidéo. Dernière erreur : {derniere}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("video")
    a.add_argument("-p", "--prompt", help="question à poser sur la vidéo (défaut : compte rendu complet)")
    a.add_argument("-m", "--modele", help="modèle Gemini à essayer en premier")
    a.add_argument("--fps", type=float, help="images analysées par seconde (défaut Google : 1). Monter à 2-5 pour un montage rapide.")
    a.add_argument("--debut", help="ne regarder qu'à partir de (ex. 1:30)")
    a.add_argument("--fin", help="ne regarder que jusqu'à (ex. 2:45)")
    a.add_argument("--json", action="store_true", help="exiger une réponse JSON")
    a.add_argument("--garder", action="store_true", help="ne pas supprimer la vidéo des serveurs Google après analyse")
    o = a.parse_args()

    modeles = ([o.modele] if o.modele else []) + [m for m in MODELES if m != o.modele]
    fichier = None
    if o.video.startswith(("http://", "https://")):
        partie = {"file_data": {"file_uri": o.video}}
    else:
        if not os.path.isfile(o.video):
            sys.exit(f"Fichier introuvable : {o.video}")
        fichier = envoyer(o.video)
        partie = {"file_data": {"file_uri": fichier["uri"], "mime_type": fichier["mimeType"]}}
    meta = {k: v for k, v in {"fps": o.fps, "start_offset": secondes(o.debut), "end_offset": secondes(o.fin)}.items() if v}
    if meta:
        partie["video_metadata"] = meta
    try:
        print(analyser(partie, o.prompt or PROMPT_DEFAUT, modeles, o.json))
    finally:
        if fichier and not o.garder:
            requete(f"{API}/v1beta/{fichier['name']}", methode="DELETE")


if __name__ == "__main__":
    main()
