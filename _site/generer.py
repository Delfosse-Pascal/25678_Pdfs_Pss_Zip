# -*- coding: utf-8 -*-
"""Générateur du site « Partitions — salle de concert » (25678_Pdfs_Pss_Zip).

Relance (depuis n'importe où) :  python _site\\generer.py
Requis : Python 3.12, Pillow, PyMuPDF (rendu des PDF), mido (durées et rouleaux MIDI), numpy,
         ffmpeg/ffprobe dans le PATH (MP3), Chrome (capture apercu.jpg, facultatif).

Étapes : scan des 1 348 dossiers de 1358_Pdfs_Pss regroupés en œuvres (suffixes _A4_Pdfs, _Let_Pdfs,
_A4_Pss, _Let_Pss, _Lys, _Mids) · métadonnées LilyPond (\\header) et PDF · durées MIDI/MP3 (cache
durees.json) · visuels (1re page des PDF, aperçus Mutopia, rouleaux de pianola dessinés depuis les MIDI) ·
couleurs dominantes · ondes des MP3 · pages (accueil, une page par compositeur, page musique, lecteur) ·
donnees.js · site.json · contrôle du contraste · capture apercu.jpg · actualisation du registre des sites.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from urllib.parse import quote

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SITE)
BUREAU = os.path.dirname(RACINE)
BIBLIO = os.path.join(BUREAU, "11111111", "_Bibliotheque_Sites")
PARTITIONS = "1358_Pdfs_Pss"
ARCHIVES = "1358_Pdfs_Pss_Zip"
MUSIQUE = "musique"
CACHE = os.path.join(SITE, "durees.json")
PAR_PAGE = 50
MIN_PAGE_COMPOSITEUR = 3  # en dessous : regroupé dans « Autres compositeurs »

FORMATS = [  # (clé, suffixe de dossier, libellé, icône, extensions montrées)
    ("A4_Pdfs", "PDF A4", "📄", (".pdf",)),
    ("Let_Pdfs", "PDF Letter", "📄", (".pdf",)),
    ("A4_Pss", "PostScript A4", "🖨", (".ps", ".eps")),
    ("Let_Pss", "PostScript Letter", "🖨", (".ps", ".eps")),
    ("Mids", "MIDI", "🎹", (".mid", ".midi")),
    ("Lys", "LilyPond", "🎼", (".ly",)),
    ("autre", "Fichiers", "📁", (".pdf", ".ps", ".mid", ".midi", ".ly")),
]
SUFFIXE = re.compile(r"_(A4_Pdfs|A4_Pss|Let_Pdfs|Let_Pss|Lys|Mids)$")
REFERENCE = re.compile(r"^(menu|theme|th[eè]me|curseur|pellicule|reference|ref[_ -])", re.I)

POLICES = [
    ["Calligraphie", "'Segoe Script','Brush Script MT',cursive"],
    ["Georgia", "Georgia,'Times New Roman',serif"],
    ["Segoe UI", "'Segoe UI',system-ui,sans-serif"],
    ["Cambria", "Cambria,Georgia,serif"],
    ["Palatino Linotype", "'Palatino Linotype',Palatino,serif"],
    ["Trebuchet MS", "'Trebuchet MS',sans-serif"],
    ["Garamond", "Garamond,'Times New Roman',serif"],
    ["Verdana", "Verdana,Geneva,sans-serif"],
    ["Consolas", "Consolas,'Courier New',monospace"],
]

DISPOSITIONS = ["grille", "masonry", "pellicule", "mosaique", "decalee", "serree", "carrousel"]

# Noms lisibles des compositeurs (code Mutopia → nom), époque de repli
NOMS = {
    "BachJS": "Jean-Sébastien Bach", "MozartWA": "Wolfgang Amadeus Mozart", "BeethovenLv": "Ludwig van Beethoven",
    "ChopinFF": "Frédéric Chopin", "HaydnFJ": "Joseph Haydn", "CzernyC": "Carl Czerny", "HandelGF": "Georg Friedrich Haendel",
    "LullyJB": "Jean-Baptiste Lully", "MertzJK": "Johann Kaspar Mertz", "CouperinF": "François Couperin",
    "GervasioGB": "Giovanni Battista Gervasio", "CarulliF": "Ferdinando Carulli", "VivaldiA": "Antonio Vivaldi",
    "BlakeB": "Benjamin Blake", "TelemannGP": "Georg Philipp Telemann", "BarbellaE": "Emanuele Barbella",
    "PaganiniN": "Niccolò Paganini", "RollaA": "Alessandro Rolla", "DvorakA": "Antonín Dvořák", "SchubertF": "Franz Schubert",
    "SorF": "Fernando Sor", "SchumannR": "Robert Schumann", "BuxtehudeD": "Dietrich Buxtehude", "SatieE": "Erik Satie",
    "GiulianoG": "Giuseppe Giuliano", "GiulianiM": "Mauro Giuliani", "CosteN": "Napoléon Coste", "CarcassiM": "Matteo Carcassi",
    "Mendelssohn-BartholdyF": "Felix Mendelssohn", "RegerM": "Max Reger", "GriegE": "Edvard Grieg", "JoplinS": "Scott Joplin",
    "PorporaN": "Nicola Porpora", "PachelbelJ": "Johann Pachelbel", "DebussyC": "Claude Debussy", "GossecFJ": "François-Joseph Gossec",
    "RameauJP": "Jean-Philippe Rameau", "JapartJ": "Jean Japart", "TarregaF": "Francisco Tárrega", "ManciniF": "Francesco Mancini",
    "ClementiM": "Muzio Clementi", "CharpentierMA": "Marc-Antoine Charpentier", "RossiniG": "Gioachino Rossini",
    "DelmetP": "Paul Delmet", "AmendolaA": "Antonio Amendola", "FranckC": "César Franck", "FaureG": "Gabriel Fauré",
    "UgolinoV": "Vincenzo Ugolini", "CaudiosoD": "Domenico Caudioso", "CecereC": "Carlo Cecere", "CocchiG": "Gioacchino Cocchi",
    "GabelloneG": "Gaspare Gabellone", "SittH": "Hans Sitt", "Ippolitov-IvanovM": "Mikhaïl Ippolitov-Ivanov",
    "SousaJP": "John Philip Sousa", "PurcellH": "Henry Purcell", "KoppraschG": "Georg Kopprasch", "CorelliA": "Arcangelo Corelli",
    "LoeilletJB": "Jean-Baptiste Loeillet", "SardainL": "L. Sardain", "MussorgskyM": "Modeste Moussorgski",
    "RoyerJNP": "Joseph-Nicolas-Pancrace Royer", "BoismortierJBd": "Joseph Bodin de Boismortier", "AriostiOA": "Attilio Ariosti",
    "DonizettiG": "Gaetano Donizetti", "AguadoD": "Dionisio Aguado", "BrahmsJ": "Johannes Brahms", "ChabrierE": "Emmanuel Chabrier",
    "DukasP": "Paul Dukas", "DussekJL": "Jan Ladislav Dussek", "StraussF": "Franz Strauss", "GlazunovA": "Alexandre Glazounov",
    "NielsenC": "Carl Nielsen", "RoberdayF": "François Roberday", "Saint-SaensC": "Camille Saint-Saëns", "TallisT": "Thomas Tallis",
    "ArbanJB": "Jean-Baptiste Arban", "Anonymous": "Anonyme", "Traditional": "Traditionnel",
}
# Nom libre (métadonnées, nom de dossier) → code. Appliqué dans l'ordre, sur du texte normalisé sans accents.
ALIAS = [
    (r"bach\b|bwv|anna.magdalena|lautensuite", "BachJS"), (r"mozart|^kv?\d|^k\d|\bkv\s?\d", "MozartWA"),
    (r"beethoven|drei.equali|quartet.o131", "BeethovenLv"), (r"handel|haendel|hwv|giulio.cesare", "HandelGF"),
    (r"tarrega", "TarregaF"), (r"aguado", "AguadoD"), (r"brahms", "BrahmsJ"), (r"chabrier", "ChabrierE"), (r"dukas", "DukasP"),
    (r"dussek", "DussekJL"), (r"strauss", "StraussF"), (r"glazunov|glazounov", "GlazunovA"), (r"mendelssohn", "Mendelssohn-BartholdyF"),
    (r"nielsen", "NielsenC"), (r"roberday", "RoberdayF"), (r"saint.?saens", "Saint-SaensC"), (r"schubert|ansylvia", "SchubertF"),
    (r"^sorf|\bsor\b", "SorF"), (r"tallis", "TallisT"), (r"telemann", "TelemannGP"), (r"arban", "ArbanJB"), (r"chopin", "ChopinFF"),
    (r"haydn", "HaydnFJ"), (r"vivaldi", "VivaldiA"), (r"grieg", "GriegE"), (r"schumann", "SchumannR"), (r"anonym", "Anonymous"),
]
EPOQUES = {"baroque": "Baroque", "classical": "Classique", "romantic": "Romantique", "renaissance": "Renaissance",
           "jazz": "Moderne", "avant-garde": "Moderne", "march": "Moderne"}
EPOQUE_REPLI = {"TallisT": "Renaissance", "RoberdayF": "Baroque", "AguadoD": "Classique", "DussekJL": "Classique",
                "BrahmsJ": "Romantique", "ChabrierE": "Romantique", "StraussF": "Romantique", "GlazunovA": "Romantique",
                "Saint-SaensC": "Romantique", "ArbanJB": "Romantique", "DukasP": "Moderne", "NielsenC": "Moderne",
                "TarregaF": "Romantique", "BachJS": "Baroque", "HandelGF": "Baroque", "MozartWA": "Classique",
                "BeethovenLv": "Classique", "SchubertF": "Romantique", "Mendelssohn-BartholdyF": "Romantique", "SorF": "Classique"}
INSTRUMENTS = [  # anglais → français, plus long d'abord
    ("String Quartet", "Quatuor à cordes"), ("String Ensemble", "Ensemble à cordes"), ("Basso Continuo", "Basse continue"),
    ("Basse Continue", "Basse continue"), ("Viola di gamba", "Viole de gambe"), ("Double Bass", "Contrebasse"),
    ("Violino piccolo", "Violon piccolo"), ("Violone grosso", "Violone"), ("Horn Duet", "Duo de cors"), ("Voice", "Voix"),
    ("Violins", "Violons"), ("Violin", "Violon"), ("Violino", "Violon"), ("Violas", "Altos"), ("Viola", "Alto"),
    ("Viole", "Violes"), ("'Cello", "Violoncelle"), ("Violoncello", "Violoncelle"), ("Violincello", "Violoncelle"),
    ("Cello", "Violoncelle"), ("Guitar", "Guitare"), ("Harpsichord", "Clavecin"), ("Clavichord", "Clavicorde"),
    ("Organ", "Orgue"), ("Orchestra", "Orchestre"), ("Horns", "Cors"), ("Horn", "Cor"), ("Corno", "Cor"),
    ("Mandolins", "Mandolines"), ("Mandolin", "Mandoline"), ("Flute", "Flûte"), ("Recorder", "Flûte à bec"),
    ("Oboes", "Hautbois"), ("Oboe", "Hautbois"), ("Bassoons", "Bassons"), ("Bassoon", "Basson"), ("Fagotto", "Basson"),
    ("Trumpet", "Trompette"), ("Clarinet", "Clarinette"), ("Choir", "Chœur"), ("Strings", "Cordes"), ("Lute", "Luth"),
    ("Tenor", "Ténor"), ("Bass", "Basse"), ("Two", "Deux"), ("and", "et"), ("in F", "en fa"), ("in Es", "en mi♭"),
]
COULEURS_ROULEAU = [(122, 20, 48), (35, 48, 94), (47, 93, 70), (138, 106, 20), (90, 42, 106), (106, 58, 26), (30, 90, 90), (58, 58, 58)]


# ---------------------------------------------------------------- utilitaires
def e(s):
    return html.escape(str(s), quote=True)


def url(chemin):
    """Chemin relatif → URL encodée (espaces, accents, parenthèses)."""
    return "/".join(quote(p) for p in chemin.replace("\\", "/").split("/"))


def poids(o):
    for u, d in (("Go", 1 << 30), ("Mo", 1 << 20), ("Ko", 1 << 10)):
        if o >= d:
            return f"{o / d:.1f} {u}".replace(".", ",")
    return f"{o} o"


def mmss(s):
    s = int(round(s or 0))
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", sans_accents(s).lower()).strip("-") or "x"


def cle_naturelle(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def humaniser(base):
    t = re.sub(r"([a-z])([A-Z0-9])", r"\1 \2", base.replace("_", " "))
    return re.sub(r"\s+", " ", t).strip()


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenu)


def relatif(cible, depuis_dossier):
    return os.path.relpath(cible, depuis_dossier).replace("\\", "/")


assert url("a b/(1).mp3") == "a%20b/%281%29.mp3" and slug("Saint-Saëns C") == "saint-saens-c" and mmss(3725) == "1:02:05"


# ---------------------------------------------------------------- scan des œuvres
def scanner_oeuvres():
    racine = os.path.join(RACINE, PARTITIONS)
    groupes = {}
    for d in sorted(os.listdir(racine), key=cle_naturelle):
        if not os.path.isdir(os.path.join(racine, d)) or d.startswith("."):
            continue
        m = SUFFIXE.search(d)
        base, fmt = (d[:m.start()], m.group(1)) if m else (d, "autre")
        groupes.setdefault(base, {})[fmt] = d
    archives = os.path.join(RACINE, ARCHIVES)
    zips = {os.path.splitext(z)[0]: z for z in os.listdir(archives) if z.lower().endswith(".zip")} if os.path.isdir(archives) else {}
    oeuvres, ids = [], set()
    for base, dossiers in groupes.items():
        o = {"base": base, "dossiers": dossiers, "fichiers": {}, "zips": [], "taille": 0, "nb_fichiers": 0}
        for fmt, d in dossiers.items():
            exts = next(f[3] for f in FORMATS if f[0] == fmt)
            liste = []
            for b, sous, fs in os.walk(os.path.join(racine, d)):
                sous[:] = sorted((x for x in sous if not x.startswith(".")), key=cle_naturelle)
                for f in sorted(fs, key=cle_naturelle):
                    p = os.path.join(b, f)
                    t = os.path.getsize(p)
                    o["taille"] += t
                    o["nb_fichiers"] += 1
                    if f.lower().endswith(exts) and not REFERENCE.match(f):
                        liste.append({"chemin": relatif(p, RACINE), "nom": f, "taille": t})
            o["fichiers"][fmt] = liste
            if d in zips:
                z = os.path.join(archives, zips[d])
                o["zips"].append({"chemin": f"{ARCHIVES}/{zips[d]}", "nom": zips[d], "taille": os.path.getsize(z), "fmt": fmt})
        i = "m-" + slug(base)
        while i in ids:
            i += "-b"
        ids.add(i)
        o["id"] = i
        oeuvres.append(o)
    return oeuvres


CHAMP = re.compile(r'\b(title|composer|mutopiacomposer|mutopiainstrument|instrument|style|opus|date|mutopiatitle|subtitle|mutopiaopus)\s*=\s*"((?:[^"\\]|\\.)*)"', re.I)


def entete_lilypond(o):
    info = {}
    d = o["dossiers"].get("Lys") or o["dossiers"].get("autre")
    if not d:
        return info
    for b, sous, fs in os.walk(os.path.join(RACINE, PARTITIONS, d)):
        sous.sort()
        for f in sorted(fs):
            if not f.endswith((".ly", ".ily")):
                continue
            try:
                t = open(os.path.join(b, f), encoding="utf-8", errors="ignore").read(40000)
            except OSError:
                continue
            if "header" not in t:
                continue
            for k, v in CHAMP.findall(t):
                v = v.replace('\\"', '"').strip()
                if v and "\\" not in v:
                    info.setdefault(k.lower(), v)
    return info


def code_depuis(texte):
    t = sans_accents(texte or "").lower()
    for motif, code in ALIAS:
        if re.search(motif, t):
            return code
    return None


def nom_lisible(code, libre):
    if code in NOMS:
        return NOMS[code]
    if libre:
        return re.sub(r"\s*\(.*?\)\s*", " ", libre).strip()
    m = re.match(r"([A-Z][a-z\-]+(?:-[A-Z][a-z]+)?)([A-Z]+[a-z]?)$", code or "")
    return f"{'. '.join(m.group(2))}. {m.group(1)}" if m else (code or "Compositeur non renseigné")


def traduire_instrument(s):
    if not s:
        return ""
    for en, fr in INSTRUMENTS:
        s = re.sub(r"(?<![\w'])" + re.escape(en) + r"(?!\w)", fr, s, flags=re.I)
    return s[:1].upper() + s[1:]


def pdf_principal(o):
    for fmt in ("A4_Pdfs", "Let_Pdfs", "autre"):
        pdfs = [f for f in o["fichiers"].get(fmt, []) if f["nom"].lower().endswith(".pdf")]
        if pdfs:
            pref = [f for f in pdfs if re.search(r"all|score|full|partitur|complete|conductor|tutti", f["nom"], re.I)]
            return (pref or pdfs)[0]
    return None


def midi_principal(o):
    mids = [f for f in o["fichiers"].get("Mids", []) + o["fichiers"].get("autre", []) if f["nom"].lower().endswith((".mid", ".midi"))]
    if not mids:
        return None, []
    pref = [f for f in mids if re.search(r"all|score|full|complete|tutti", f["nom"], re.I)]
    return (pref[0] if pref else max(mids, key=lambda f: f["taille"])), mids


def metadonnees(oeuvres):
    import pymupdf
    styles_par_code = {}
    for o in oeuvres:
        h = entete_lilypond(o)
        pdf = pdf_principal(o)
        pdfmeta = {}
        if pdf:
            try:
                with pymupdf.open(os.path.join(RACINE, pdf["chemin"])) as doc:
                    pdfmeta = doc.metadata or {}
                    o["pages"] = len(doc)
            except Exception:
                pass
        code = h.get("mutopiacomposer")
        libre = h.get("composer") or pdfmeta.get("author") or ""
        if code and code not in NOMS:
            code = code_depuis(code) or code
        if not code:
            code = code_depuis(libre) or code_depuis(o["base"])
        o["code"] = code or "Inconnu"
        o["compositeur"] = nom_lisible(code, libre) if code else (re.sub(r"\s*\(.*?\)", "", libre).strip() or "Compositeur non renseigné")
        o["titre"] = h.get("mutopiatitle") or h.get("title") or pdfmeta.get("title") or humaniser(o["base"])
        o["sous_titre"] = h.get("subtitle", "")
        o["opus"] = h.get("opus") or h.get("mutopiaopus") or ""
        o["date"] = h.get("date", "")
        o["instrument"] = traduire_instrument(h.get("mutopiainstrument") or h.get("instrument") or "")
        st = EPOQUES.get((h.get("style") or "").lower())
        o["epoque"] = st
        if st:
            styles_par_code.setdefault(o["code"], []).append(st)
    for o in oeuvres:
        if not o["epoque"]:
            vus = styles_par_code.get(o["code"])
            o["epoque"] = max(set(vus), key=vus.count) if vus else EPOQUE_REPLI.get(o["code"], "Époque non renseignée")


# ---------------------------------------------------------------- durées
def charger_cache():
    try:
        return json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        return {}


def duree_midi(chemin):
    import mido
    try:
        return float(mido.MidiFile(os.path.join(RACINE, chemin), clip=True).length)
    except Exception:
        return 0.0


def duree_ffprobe(chemin):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        os.path.join(RACINE, chemin)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def durees(oeuvres, morceaux):
    cache, neuf = charger_cache(), {}

    def mesurer(f, fn):
        c = cache.get(f["chemin"])
        d = c[1] if c and c[0] == f["taille"] else fn(f["chemin"])
        neuf[f["chemin"]] = [f["taille"], round(d, 3)]
        return d

    for k, o in enumerate(oeuvres):
        principal, mids = midi_principal(o)
        longs = [mesurer(f, duree_midi) for f in mids]
        if not longs:
            o["duree"] = 0.0
        elif principal and re.search(r"all|score|full|complete|tutti", principal["nom"], re.I):
            o["duree"] = longs[mids.index(principal)]
        elif len(longs) > 1 and min(longs) > 0 and max(longs) / min(longs) < 1.05:
            o["duree"] = max(longs)  # parties séparées d'une même pièce
        else:
            o["duree"] = sum(longs)  # mouvements successifs
        if k % 50 == 0:
            print(f"  durées MIDI : {k}/{len(oeuvres)}", flush=True)
    for m in morceaux:
        m["duree"] = mesurer(m, duree_ffprobe)
    json.dump(neuf, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


# ---------------------------------------------------------------- visuels
def couleurs_dominantes(im):
    from PIL import Image
    p = im.convert("RGB").resize((64, 64)).quantize(colors=3, method=Image.Quantize.MEDIANCUT)
    pal, comptes = p.getpalette()[:9], sorted(p.getcolors(), reverse=True)
    return ["#%02x%02x%02x" % tuple(pal[i * 3:i * 3 + 3]) for _, i in comptes][:3]


def enregistrer_trois(im, ident, loupe=True):
    """grande 1000 px (visionneuse), miniature 384 px (grilles, pellicules), loupe 2000 px (si assez grande)."""
    from PIL import Image
    sorties = {}
    for dossier, larg, q in (("loupe", 2000, 70), ("grandes", 1000, 78), ("miniatures", 384, 80)):
        if dossier == "loupe" and (not loupe or im.width < 1600):
            continue
        dest = os.path.join(SITE, dossier, ident + ".webp")
        if not os.path.exists(dest):
            c = im.copy()
            if c.width > larg:
                c = c.resize((larg, round(c.height * larg / c.width)), Image.LANCZOS)
            c.save(dest, "WEBP", quality=q, method=4)
        sorties[dossier] = f"_site/{dossier}/{ident}.webp"
    return sorties


def rendre_pdf(o, pdf):
    import pymupdf
    from PIL import Image
    ident = o["id"][2:]
    if all(os.path.exists(os.path.join(SITE, d, ident + ".webp")) for d in ("loupe", "grandes", "miniatures")):
        with Image.open(os.path.join(SITE, "grandes", ident + ".webp")) as g:
            o["dims"] = g.size
            o["couleurs"] = couleurs_dominantes(g)
        return {d: f"_site/{d}/{ident}.webp" for d in ("loupe", "grandes", "miniatures")}
    with pymupdf.open(os.path.join(RACINE, pdf["chemin"])) as doc:
        page = doc[0]
        s = 2000 / page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(s, s), colorspace=pymupdf.csGRAY, alpha=False)
        im = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    sorties = enregistrer_trois(im, ident)
    o["dims"] = (1000, round(im.height * 1000 / im.width))
    o["couleurs"] = couleurs_dominantes(im)
    return sorties


def rouleau_midi(o, mid):
    """Rouleau de pianola vertical (le temps descend, la hauteur va de gauche à droite), 1000 × 1414 px."""
    import mido
    from PIL import Image, ImageDraw
    ident = o["id"][2:]
    if os.path.exists(os.path.join(SITE, "grandes", ident + ".webp")):
        with Image.open(os.path.join(SITE, "grandes", ident + ".webp")) as g:
            o["dims"] = g.size
            o["couleurs"] = couleurs_dominantes(g)
        return {d: f"_site/{d}/{ident}.webp" for d in ("grandes", "miniatures")}
    notes, ouvertes, t = [], {}, 0.0
    for msg in mido.MidiFile(os.path.join(RACINE, mid["chemin"]), clip=True):
        t += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            ouvertes[(msg.channel, msg.note)] = t
        elif msg.type in ("note_off", "note_on"):
            d = ouvertes.pop((msg.channel, msg.note), None)
            if d is not None:
                notes.append((d, t, msg.note, msg.channel))
    if not notes:
        return None
    W, H, marge = 1000, 1414, 70
    im = Image.new("RGB", (W, H), (243, 234, 214))
    dr = ImageDraw.Draw(im)
    bas, haut = min(n[2] for n in notes) - 2, max(n[2] for n in notes) + 2
    fin = max(n[1] for n in notes) or 1
    lx = (W - 2 * marge) / max(1, haut - bas)
    for p in range(bas, haut + 1):  # lignes de do (octaves)
        if p % 12 == 0:
            x = marge + (p - bas) * lx
            dr.line([(x, 0), (x, H)], fill=(222, 208, 180), width=2)
    for y in range(20, H, 46):  # perforations d'entraînement
        for x in (22, W - 22):
            dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(205, 190, 160))
    for d, f, p, c in notes:
        x = marge + (p - bas) * lx
        y0, y1 = 18 + d / fin * (H - 36), 18 + f / fin * (H - 36)
        dr.rounded_rectangle([x + 1, y0, x + max(3, lx - 1), max(y1, y0 + 3)], radius=2, fill=COULEURS_ROULEAU[c % 8])
    sorties = enregistrer_trois(im, ident, loupe=False)
    o["dims"] = (W, H)
    o["couleurs"] = couleurs_dominantes(im)
    return sorties


def apercu_mutopia(o):
    """Petite image d'aperçu fournie dans les sources LilyPond (preview.svg / *-preview.png)."""
    prev = []
    d = o["dossiers"].get("Lys")
    if not d:
        return None
    for b, sous, fs in os.walk(os.path.join(RACINE, PARTITIONS, d)):
        for f in fs:
            if re.search(r"preview\.(png|svg)$", f, re.I):
                prev.append(os.path.join(b, f))
    if not prev:
        return None
    prev.sort(key=lambda p: (not os.path.basename(p).lower().startswith("preview"), p))
    return relatif(prev[0], RACINE)


def visuels(oeuvres):
    from PIL import Image
    for d in ("loupe", "grandes", "miniatures"):
        os.makedirs(os.path.join(SITE, d), exist_ok=True)
    for k, o in enumerate(oeuvres):
        pdf = pdf_principal(o)
        o["visuel"] = None
        try:
            if pdf:
                o["visuel"], o["type_visuel"] = rendre_pdf(o, pdf), "pdf"
                o["original"] = pdf["chemin"]
            else:
                prev = apercu_mutopia(o)
                principal, _ = midi_principal(o)
                if principal:
                    v = rouleau_midi(o, principal)
                    if v:
                        o["visuel"], o["type_visuel"] = v, "rouleau"
                if not o["visuel"] and prev:
                    o["visuel"], o["type_visuel"] = {"grandes": prev, "miniatures": prev}, "apercu"
                    if prev.lower().endswith(".png"):
                        with Image.open(os.path.join(RACINE, prev)) as im:
                            o["dims"] = im.size
                            o["couleurs"] = couleurs_dominantes(im)
        except Exception as x:  # un fichier abîmé ne bloque pas la génération
            print(f"  ⚠ visuel impossible pour {o['base']} : {x}")
            o["visuel"] = None
        if k % 50 == 0:
            print(f"  visuels : {k}/{len(oeuvres)}", flush=True)


# ---------------------------------------------------------------- musique (MP3)
def scanner_morceaux():
    d = os.path.join(RACINE, MUSIQUE)
    if not os.path.isdir(d):
        return []
    exts = (".mp3", ".ogg", ".wav", ".flac", ".m4a")
    return [{"nom": f, "chemin": f"{MUSIQUE}/{f}", "taille": os.path.getsize(os.path.join(d, f))}
            for f in sorted(os.listdir(d), key=cle_naturelle) if f.lower().endswith(exts)]


def onde(chemin, n=300):
    """Enveloppe RMS réelle : 300 fenêtres égales, normalisée 0–1 (8 kHz mono : pas de filtrage du signal)."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(RACINE, chemin), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                       capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32)
    if a.size < n:
        return [0.0] * n
    a = a[: a.size // n * n].reshape(n, -1)
    rms = np.sqrt((a ** 2).mean(axis=1))
    rms = rms / (rms.max() or 1)
    return [round(float(x), 3) for x in rms]


# ---------------------------------------------------------------- gabarits
def tete(dossier_page, titre, page, lecteur=None, description=""):
    racine = relatif(RACINE, dossier_page) + "/" if dossier_page != RACINE else "./"
    bureau = relatif(BUREAU, dossier_page) + "/"
    polices = json.dumps(POLICES, ensure_ascii=False)
    attr = f' data-lecteur="{lecteur}"' if lecteur else ""
    sites = url(relatif(os.path.join(BIBLIO, "sites.js"), dossier_page))
    return racine, f"""<!DOCTYPE html>
<html lang="fr" data-racine="{racine}" data-bureau="{bureau}" data-page="{page}"{attr}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(description or titre)}">
<script>
window.POLICES={polices};
(function(){{var d=document.documentElement,t=null,p=null;try{{t=localStorage.getItem('theme');p=localStorage.getItem('police')}}catch(x){{}}
if(!t)t=(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'sombre':'clair';d.setAttribute('data-theme',t);
for(var i=0;i<POLICES.length;i++)if(POLICES[i][0]===p)d.style.setProperty('--police',POLICES[i][1]);}})();
</script>
<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>
<!-- Nos fichiers APRÈS les externes : ils ont le dernier mot -->
<link rel="stylesheet" href="{racine}_site/site.css">
<script src="{sites}" defer></script>
<script src="{racine}_site/donnees.js" defer></script>
<script src="{racine}_site/site.js" defer></script>
<script src="{racine}_site/effets.js" defer></script>
"""


def barres(racine):
    return f"""<nav class="social-menu" aria-label="Réseaux sociaux">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>
<header class="toolbar">
  {'<button id="btn-musique" type="button">♫ Musique</button>' if AVEC_AUDIO else ''}
  <button id="btn-police" type="button">Aa Calligraphie</button>
  <a id="btn-accueil" href="{racine}index.html">⌂ Accueil</a>
  <button id="btn-themes" type="button" aria-expanded="false" aria-controls="panneau-themes">◐ Thèmes</button>
  <div id="panneau-themes" hidden></div>
</header>
"""


def entete(titre, sous_titre):
    return f"""<section class="entete">
  <h1>{e(titre)}</h1>
  <p class="sous-titre">{e(sous_titre)}</p>
  <div class="portee-anim" aria-hidden="true"><i>♪</i></div>
</section>
"""


def fin_page():
    return "</main>\n</body>\n</html>\n"


def nom_page(slug_groupe, n):
    return f"{slug_groupe}.html" if n == 1 else f"{slug_groupe}-{n}.html"


def pagination(slug_groupe, n, total, position):
    if total < 2:
        return ""
    h = [f'<nav class="pagination" aria-label="Pagination ({position})">']
    h.append(f'<a href="{nom_page(slug_groupe, n - 1)}">‹ Précédent</a>' if n > 1 else '<span aria-disabled="true">‹ Précédent</span>')
    for k in range(1, total + 1):
        cur = ' aria-current="page"' if k == n else ""
        h.append(f'<a href="{nom_page(slug_groupe, k)}"{cur}>{k}</a>')
    h.append(f'<a href="{nom_page(slug_groupe, n + 1)}">Suivant ›</a>' if n < total else '<span aria-disabled="true">Suivant ›</span>')
    return "\n".join(h) + "</nav>\n"


def svg_portee(o):
    """Carte sans visuel : portée, clé de sol et initiales (SVG inline, couleurs du thème)."""
    ini = "".join(w[0] for w in re.findall(r"[A-Za-zÀ-ÿ0-9]+", o["titre"])[:3]).upper()
    lignes = "".join(f'<line x1="14" x2="226" y1="{y}" y2="{y}"/>' for y in (118, 130, 142, 154, 166))
    return (f'<svg class="portee-svg" viewBox="0 0 240 320" role="img" aria-label="Pas d’aperçu : sources LilyPond seulement">'
            f'<g class="lignes">{lignes}</g>'
            '<path class="cle" d="M52 186c-14-3-22-15-18-28 4-15 22-22 34-14 10 7 8 23-4 25-9 2-14-6-9-11M48 196c26 0 34-30 22-52-9-17-10-35 2-49 '
            '6 10 2 27-8 41-12 17-22 30-18 48 4 15 22 22 34 14M58 70l10 150c1 12-8 18-16 14"/>'
            f'<text class="ini" x="150" y="258" text-anchor="middle">{e(ini)}</text></svg>')


def details_fichiers(libelle, icone, fichiers, dossier_page, ouvrir_nouvel=True):
    cible = ' target="_blank" rel="noopener"' if ouvrir_nouvel else ""
    if len(fichiers) == 1:
        f = fichiers[0]
        return f'<a class="fmt" href="{url(relatif(os.path.join(RACINE, f["chemin"]), dossier_page))}"{cible} title="{e(f["nom"])} · {poids(f["taille"])}">{icone} {e(libelle)}</a>'
    lis = "".join(f'<li><a href="{url(relatif(os.path.join(RACINE, f["chemin"]), dossier_page))}"{cible}>{e(f["nom"])}</a> <small>{poids(f["taille"])}</small></li>'
                  for f in fichiers)
    return f'<details class="fmt"><summary>{icone} {e(libelle)} <span class="nb">{len(fichiers)}</span></summary><ul>{lis}</ul></details>'


def carte(o, dossier_page, rang):
    rel = lambda p: url(relatif(os.path.join(RACINE, p), dossier_page))
    v = o.get("visuel")
    titre = o["titre"]
    info = " · ".join(x for x in (o["compositeur"], f"{o['pages']} page{'s' if o.get('pages', 0) > 1 else ''}" if o.get("pages") else "") if x)
    if v:
        loupe = f' data-loupe="{rel(v["loupe"])}"' if v.get("loupe") else ""
        coul = f' data-couleurs="{",".join(o["couleurs"])}"' if o.get("couleurs") else ""
        orig = f' data-original="{rel(o["original"])}"' if o.get("original") else ""
        quoi = {"pdf": "Première page de la partition", "rouleau": "Rouleau de pianola dessiné d’après le MIDI", "apercu": "Aperçu des premières mesures"}[o["type_visuel"]]
        w, h = o.get("dims", (0, 0))
        dims_attr = f' width="384" height="{round(384 * h / w)}"' if w else ""
        vign = (f'<button type="button" class="vignette visuel-{o["type_visuel"]}" data-lb="{rel(v["grandes"])}" data-type="image" data-nom="{e(titre)}" '
                f'data-info="{e(info)}"{loupe}{coul}{orig} aria-label="Agrandir : {e(titre)}">'
                f'<img src="{rel(v["miniatures"])}" alt="{e(quoi)} « {e(titre)} »" loading="{"eager" if rang < 6 else "lazy"}" decoding="async"{dims_attr}></button>')
        dims = f'<span class="dims" data-fixe>{w} × {h} px</span>' if w else '<span class="dims">…</span>'
    else:
        vign = f'<div class="vignette sans-visuel">{svg_portee(o)}</div>'
        dims = ""
    meta1 = " · ".join(x for x in (e(o["compositeur"]), e(o["opus"]), e(o["date"])) if x)
    meta2 = " · ".join(x for x in (e(o["epoque"]), e(o["instrument"])) if x)
    duree = f'⏱ <span class="duree">{mmss(o["duree"])}</span> · ' if o.get("duree") else ""
    pages = f' · {o["pages"]} p.' if o.get("pages") else ""
    formats = []
    for fmt, libelle, icone, _ in FORMATS:
        fs = o["fichiers"].get(fmt)
        if fs:
            formats.append(details_fichiers(libelle, icone, fs, dossier_page, ouvrir_nouvel=fmt not in ("Mids",)))
    if o["zips"]:
        zs = [{"chemin": z["chemin"], "nom": next(f[1] for f in FORMATS if f[0] == z["fmt"]) + " (.zip)", "taille": z["taille"]} for z in o["zips"]]
        formats.append(details_fichiers("ZIP", "⬇", zs, dossier_page, ouvrir_nouvel=False))
    sous = f'<span class="sous-titre-oeuvre">{e(o["sous_titre"])}</span>' if o["sous_titre"] else ""
    return f"""<article class="media oeuvre" id="{o['id']}">
  {vign}
  <div class="infos"><strong>{e(titre)}</strong>{sous}<span class="meta">{meta1}</span><span class="meta">{meta2}</span>
  <span class="meta">{duree}{poids(o['taille'])} · {o['nb_fichiers']} fichiers{pages}{(' · ' + dims) if dims else ''}</span>
  <div class="formats">{''.join(formats)}</div></div>
</article>"""


AIDE = """<section class="bloc aide" aria-label="Aide">
  <p><strong>Comment faire ?</strong> Cliquez une partition pour l’agrandir dans la visionneuse (← → pour naviguer,
  <kbd>Échap</kbd> pour fermer, <kbd>L</kbd> ou 🔍 pour la loupe). Chaque carte propose les fichiers : PDF (A4 ou Letter),
  PostScript, MIDI, sources LilyPond et archives ZIP. <kbd>Ctrl</kbd>+<kbd>K</kbd> cherche une œuvre partout.</p>
  <p class="actions-aide"><button type="button" id="btn-exposition">▷ Exposition</button>
  <span>diaporama plein écran des partitions de cette page</span></p>
</section>
"""


# Page sans aucune partition illustrée : ni visionneuse ni Exposition à annoncer
AIDE_SANS_EXPO = re.sub(r"Cliquez une partition.*?la loupe\)\. ", "",
                        re.sub(r'\s*<p class="actions-aide">.*?</p>', "", AIDE, flags=re.S), flags=re.S)
assert "btn-exposition" not in AIDE_SANS_EXPO and "Cliquez une partition" not in AIDE_SANS_EXPO


def page_groupe(g, n_global):
    dossier = os.path.join(RACINE, "compositeurs")
    total = max(1, -(-len(g["oeuvres"]) // PAR_PAGE))
    bilan = []
    for n in range(1, total + 1):
        lot = g["oeuvres"][(n - 1) * PAR_PAGE:n * PAR_PAGE]
        disp = DISPOSITIONS[(n_global + n - 1) % len(DISPOSITIONS)]
        nb_visuels = sum(1 for o in lot if o.get("visuel"))
        if disp == "carrousel" and nb_visuels < 3:  # anneau 3D sans images : mise en page suivante
            disp = DISPOSITIONS[0]
        for o in lot:
            o["lien"] = f"compositeurs/{nom_page(g['slug'], n)}#{o['id']}"
        corps = f'<div class="galerie disposition-{disp}">\n' + "\n".join(carte(o, dossier, i) for i, o in enumerate(lot)) + "\n</div>"
        nb_dur = sum(1 for o in g["oeuvres"] if o.get("duree"))
        sous = (f"{len(g['oeuvres'])} œuvre{'s' if len(g['oeuvres']) > 1 else ''} · {g['epoques']} · {poids(g['taille'])}"
                + (f" — page {n} / {total}" if total > 1 else ""))
        tri = ('<p class="tri">Ordre : de la plus longue à la plus courte (durée réelle des MIDI), '
               f'puis par ordre alphabétique pour les {len(g["oeuvres"]) - nb_dur} œuvres sans MIDI.</p>') if nb_dur else ""
        racine, t = tete(dossier, f"{g['nom']} — partitions" + (f" (page {n})" if total > 1 else ""), "galerie",
                         description=f"Partitions de {g['nom']} : PDF, PostScript, MIDI, LilyPond")
        page = (t + "</head>\n<body>\n" + barres(racine) + f'<main id="contenu" data-disposition="{disp}">\n'
                + entete(g["nom"], sous) + (AIDE if nb_visuels >= 2 else AIDE_SANS_EXPO) + tri + pagination(g["slug"], n, total, "haut") + corps + "\n"
                + pagination(g["slug"], n, total, "bas") + fin_page())
        ecrire(os.path.join(dossier, nom_page(g["slug"], n)), page)
        bilan.append((f"compositeurs/{nom_page(g['slug'], n)}", len(lot), disp))
    return bilan


def page_musique(morceaux):
    dossier = os.path.join(RACINE, MUSIQUE)
    racine, t = tete(dossier, "Musique — morceaux", "audio", description="Les morceaux MP3, du plus long au plus court")
    lis = []
    for k, m in enumerate(morceaux, 1):
        m["lien"] = f"{MUSIQUE}/index.html#m-{slug(os.path.splitext(m['nom'])[0])}"
        lis.append(f"""<li class="media audio" id="m-{slug(os.path.splitext(m['nom'])[0])}">
  <div class="vinyle" aria-hidden="true"></div>
  <div><div class="infos"><strong>{k}. {e(os.path.splitext(m['nom'])[0])}</strong><span class="meta">{poids(m['taille'])} · ⏱ <span class="duree">{mmss(m['duree'])}</span></span></div>
  <audio id="a-{k}" controls preload="metadata" src="{url(m['nom'])}" data-pics="{','.join(f'{x:g}' for x in m['pics'])}"></audio>
  <canvas class="onde" data-pour="a-{k}" width="600" height="64" aria-label="Onde sonore de {e(m['nom'])} : cliquez pour vous déplacer"></canvas></div>
</li>""")
    aide = """<section class="bloc aide" aria-label="Aide">
  <p><strong>Écouter</strong> : chaque morceau a son lecteur et son onde sonore réelle (cliquez l’onde pour vous déplacer).
  Lancer un morceau met les autres en pause. Pour écouter en continu pendant la visite, ouvrez <strong>♫ Musique</strong> :
  le lecteur reste dans sa propre fenêtre.</p>
</section>
"""
    page = (t + "</head>\n<body>\n" + barres(racine) + '<main id="contenu">\n'
            + entete("Musique", f"{len(morceaux)} morceaux · {mmss(sum(m['duree'] for m in morceaux))} · du plus long au plus court")
            + aide + '<ol class="liste-audio">\n' + "\n".join(lis) + "\n</ol>\n" + fin_page())
    ecrire(os.path.join(dossier, "index.html"), page)


def lecteur_musique(morceaux):
    pl = [{"t": os.path.splitext(m["nom"])[0], "s": url("../" + m["chemin"]), "o": round(m["duree"], 2), "z": mmss(m["duree"]), "pics": m["pics"]}
          for m in morceaux]
    _, t = tete(SITE, "♫ Musique", "lecteur", lecteur="audio")
    page = (t + f"<script>window.PLAYLIST={json.dumps(pl, ensure_ascii=False, separators=(',', ':'))};</script>\n"
            + '<script src="lecteur.js" defer></script>\n</head>\n<body>\n<main class="lecteur">\n'
            + '<h1>♫ Musique</h1>\n<div class="vinyle grand" aria-hidden="true"></div>\n<audio id="audio" preload="metadata"></audio>\n'
            + """<p id="titre-piste" aria-live="polite">—</p>
<canvas class="onde" data-pour="audio" width="600" height="70" aria-label="Onde sonore : cliquez pour vous déplacer"></canvas>
<div class="progression"><span id="temps-ecoule">0:00</span><input id="progression" type="range" min="0" max="1000" value="0" aria-label="Progression"><span id="temps-total">0:00</span></div>
<div class="commandes">
  <button type="button" id="btn-prec" aria-label="Précédent">⏮</button>
  <button type="button" id="btn-lecture" aria-label="Lecture">▶</button>
  <button type="button" id="btn-suiv" aria-label="Suivant">⏭</button>
  <button type="button" id="btn-alea" aria-pressed="false" aria-label="Aléatoire">🔀</button>
  <button type="button" id="btn-repet" aria-pressed="false" aria-label="Répéter la liste">🔁</button>
</div>
<label class="volume">🔊 Volume <input id="volume" type="range" min="0" max="1" step="0.01" value="1"> <span id="volume-val">100 %</span></label>
<p id="vide" class="vide" hidden>Aucune musique dans ce dossier</p>
<ol id="liste" class="playlist" aria-label="Liste de lecture"></ol>
</main>
</body>
</html>
""")
    ecrire(os.path.join(SITE, "musique.html"), page)


def echantillon(liste, n, decalage=0.0):
    if len(liste) <= n:
        return list(liste)
    pas = len(liste) / n
    return [liste[int(i * pas + decalage * pas) % len(liste)] for i in range(n)]


def accueil(groupes, oeuvres, morceaux, copeaux, total_octets, nb_fichiers):
    cases = []
    for g in groupes:
        avec = [o for o in g["oeuvres"] if o.get("visuel")]
        ech = echantillon(avec, 6, 0.3)
        if ech:
            fond = '<div class="mosaique" aria-hidden="true">' + "".join(
                f'<img src="{url(o["visuel"]["miniatures"])}" alt="" loading="lazy" decoding="async">' for o in ech) + "</div>"
        else:
            fond = '<div class="case-degrade" aria-hidden="true">♪</div>'
        image = f' data-image="{url(ech[0]["visuel"]["miniatures"])}"' if ech else ""
        large = " large" if len(g["oeuvres"]) >= 30 else ""
        cases.append(f"""<a class="case{large}" href="compositeurs/{g['slug']}.html" data-nb="{len(g['oeuvres'])}"{image}>{fond}
  <span class="legende"><strong>{e(g['nom'])}</strong>{len(g['oeuvres'])} œuvre{'s' if len(g['oeuvres']) > 1 else ''} · {poids(g['taille'])}</span></a>""")
    if morceaux:
        cases.append(f"""<a class="case case-musique" href="{MUSIQUE}/index.html" data-nb="{len(morceaux)}"><div class="case-degrade" aria-hidden="true">♫</div>
  <span class="legende"><strong>Musique</strong>{len(morceaux)} morceaux · {poids(sum(m['taille'] for m in morceaux))}</span></a>""")
    cartes = "\n".join(
        f'<a class="carte-pellicule" href="{url(o["lien"].split("#")[0])}#{o["id"]}"><div class="cadre"><img src="{url(o["visuel"]["miniatures"])}" '
        f'alt="{e(o["titre"])}" loading="lazy" decoding="async"></div><span>{e(o["titre"])}</span></a>' for o in copeaux)
    nb = lambda fmt: sum(len(o["fichiers"].get(fmt, [])) for o in oeuvres)
    avec_midi = sum(1 for o in oeuvres if o.get("duree"))
    pres = (f"<p>Une bibliothèque de <strong>{len(oeuvres)} œuvres</strong> de <strong>{len({o['code'] for o in oeuvres} - {'Inconnu'})} compositeurs identifiés</strong>, "
            f"de la Renaissance au XX<sup>e</sup> siècle : <strong>{nb('A4_Pdfs') + nb('Let_Pdfs')} partitions PDF</strong> (A4 et Letter), "
            f"{nb('A4_Pss') + nb('Let_Pss')} PostScript, <strong>{nb('Mids')} fichiers MIDI</strong>, les sources LilyPond de "
            f"{sum(1 for o in oeuvres if o['fichiers'].get('Lys'))} œuvres et {sum(len(o['zips']) for o in oeuvres)} archives ZIP — "
            f"{nb_fichiers} fichiers, <strong>{poids(total_octets)}</strong> — plus <strong>{len(morceaux)} morceaux MP3</strong>.</p>"
            f"<p>Chaque compositeur a sa page ; les œuvres y sont classées de la plus longue à la plus courte ({avec_midi} durées mesurées sur les MIDI). "
            "Une partition s’agrandit d’un clic (loupe ×3 avec <kbd>L</kbd>) ; quand il n’y a pas de PDF, un <em>rouleau de pianola</em> est dessiné d’après le MIDI. "
            "<strong>♫ Musique</strong> ouvre un lecteur qui continue pendant la navigation, <strong>Aa</strong> change la police, "
            "<strong>◐ Thèmes</strong> propose 23 ambiances, <kbd>Ctrl</kbd>+<kbd>K</kbd> cherche partout. Tout fonctionne hors-ligne.</p>")
    racine, t = tete(RACINE, "Partitions — salle de concert", "accueil", description="436 œuvres classiques en PDF, MIDI et LilyPond, et 9 morceaux")
    page = (t + "</head>\n<body>\n" + barres(racine) + '<main id="contenu">\n'
            + entete("Partitions — salle de concert", "De Bach à Satie : partitions gravées, MIDI et sources LilyPond")
            + f'<section class="bloc presentation" aria-label="Présentation">{pres}</section>\n'
            + '<h2 class="titre-section">Les compositeurs</h2>\n<section class="dossiers" aria-label="Les compositeurs">\n' + "\n".join(cases) + "\n</section>\n"
            + '<h2 class="titre-section">Copeaux de pellicule</h2>\n<div class="pellicule" tabindex="0" aria-label="Copeaux de pellicule : faites défiler avec la molette ou les flèches">\n'
            + cartes + "\n</div>\n" + fin_page())
    ecrire(os.path.join(RACINE, "index.html"), page)


# ---------------------------------------------------------------- contraste
def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


assert round(ratio("#000000", "#ffffff"), 1) == 21.0


def verifier_contraste():
    css = open(os.path.join(SITE, "site.css"), encoding="utf-8").read()
    themes = re.findall(r'html\[data-theme="(\w+)"\],\.apercu-\w+\{--fond:(#\w+);--fond-carte:(#\w+);--texte:(#\w+);--accent1:(#\w+);--accent2:(#\w+);--bordure:(#\w+)\}', css)
    encre, creme = "#1f1813", "#fff7e6"  # centre du curseur : point d'encre + liseré crème
    paires = [("texte/fond", 3, 1, 4.5), ("texte/carte", 3, 2, 4.5), ("acc1/fond", 4, 1, 4.5), ("acc1/carte", 4, 2, 4.5),
              ("fond/acc1", 1, 4, 4.5), ("carte/acc1", 2, 4, 4.5), ("acc2/fond", 5, 1, 3), ("acc2/carte", 5, 2, 3), ("curseur/fond", None, 1, 3)]
    echecs = []
    print("\nContraste (ratio WCAG) — seuil entre crochets")
    print("thème      " + " ".join(f"{p[0]:>13}" for p in paires))
    for t in themes:
        cells = []
        for nomp, a, b, seuil in paires:
            r = max(ratio(encre, t[b]), ratio(creme, t[b])) if a is None else ratio(t[a], t[b])
            ok = r >= seuil
            if not ok:
                echecs.append((t[0], nomp, round(r, 2)))
            cells.append(f"{r:>8.2f}[{seuil}]" + ("" if ok else "✗"))
        print(f"{t[0]:<10} " + " ".join(f"{c:>13}" for c in cells))
    fixes = [("Musique #2a1410/#f6c3cf", "#2a1410", "#f6c3cf", 4.5), ("Musique #2a1410/#f0cd72", "#2a1410", "#f0cd72", 4.5)]
    fixes += [(f"Accueil #1f1020/{c}", "#1f1020", c, 4.5) for c in ("#ffb3c7", "#ffd98a", "#b9f0c2", "#a8dcff", "#d6c2ff")]
    fixes += [("Légende #fff7ea/#0c0806", "#fff7ea", "#0c0806", 4.5), ("Légende titre #ffd88a/#0c0806", "#ffd88a", "#0c0806", 4.5),
              ("Visionneuse #fff7ea/#080604", "#fff7ea", "#080604", 4.5), ("Visionneuse bouton #fff7ea/#2a1410", "#fff7ea", "#2a1410", 4.5),
              ("Visionneuse lien #ffd88a/#080604", "#ffd88a", "#080604", 4.5),
              ("Message #fff7ea/#2a1410", "#fff7ea", "#2a1410", 4.5), ("Case dégradé #fff7ea/#7a1430", "#fff7ea", "#7a1430", 3),
              ("Constellation #fff7ea/#1d2340", "#fff7ea", "#1d2340", 4.5), ("Galaxie carte #fff7ea/#141a33", "#fff7ea", "#141a33", 4.5),
              ("Galaxie badge #1f1020/#ffd88a", "#1f1020", "#ffd88a", 4.5), ("Libellé curseur #fff7e6/#1f1813", "#fff7e6", "#1f1813", 4.5),
              ("Portée SVG encre/papier #1f1813/#f6efe0", "#1f1813", "#f6efe0", 4.5)]
    for nomp, a, b, s in fixes:
        r = ratio(a, b)
        print(f"  {nomp:<40} {r:6.2f} [{s}] {'OK' if r >= s else '✗'}")
        if r < s:
            echecs.append(("fixe", nomp, round(r, 2)))
    print(f"→ {len(themes)} thèmes × {len(paires)} paires + {len(fixes)} paires fixes, {len(echecs)} échec(s)" + (f" : {echecs}" if echecs else ""))
    return echecs, len(themes)


# ---------------------------------------------------------------- inscription au registre
def capture_apercu():
    chrome = next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") if os.path.exists(c)), None)
    if not chrome:
        print("  (Chrome introuvable : pas de capture apercu.jpg)")
        return False
    from PIL import Image
    png = os.path.join(SITE, "apercu-tmp.png")
    profil = os.path.join(SITE, "tests", ".profil-capture")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profil}",
                    "--host-resolver-rules=MAP * ~NOTFOUND", "--force-prefers-reduced-motion", "--virtual-time-budget=4000",
                    "--window-size=1280,800", f"--screenshot={png}", "file:///" + os.path.join(RACINE, "index.html").replace("\\", "/")],
                   capture_output=True, timeout=120)
    shutil.rmtree(profil, ignore_errors=True)
    if not os.path.exists(png):
        return False
    with Image.open(png) as im:
        im.convert("RGB").resize((640, 400), Image.LANCZOS).save(os.path.join(SITE, "apercu.jpg"), "JPEG", quality=85)
    os.remove(png)
    return True


# ---------------------------------------------------------------- principal
AVEC_AUDIO = True
CURSEUR = {
    "forme": "tête de note ronde inclinée −20° (24 × 17 px) au contour or, avec hampe, vibrato léger, inclinaison selon la vitesse",
    "centre": "point d'encre 4 px #1f1813 cerclé d'un liseré crème #fff7e6",
    "couleur": "or de loge #c9a23a + encre #1f1813 ; survol or clair #ffd88a",
    "trainee": "ruban de portée à 5 lignes qui suit le tracé et s'efface + notes ♪ qui montent en ondulant",
    "survol": "clé de sol dorée + libellé contextuel (Ouvrir, Écouter, Voir, Lire, Télécharger) ; viseur à barres de mesure sur les images ; caret sur les champs",
    "clic": "accord : 3 ondes concentriques or + gerbe de 8 à 14 notes",
}


def main():
    global AVEC_AUDIO
    print("Scan des œuvres…", flush=True)
    oeuvres = scanner_oeuvres()
    morceaux = scanner_morceaux()
    AVEC_AUDIO = bool(morceaux)
    metadonnees(oeuvres)
    print(f"{len(oeuvres)} œuvres, {len(morceaux)} morceaux. Durées…", flush=True)
    durees(oeuvres, morceaux)
    print("Visuels (PDF, aperçus, rouleaux MIDI)…", flush=True)
    visuels(oeuvres)
    for m in morceaux:
        m["pics"] = onde(m["chemin"])
    morceaux.sort(key=lambda m: -m["duree"])

    # Regroupement par compositeur ; tri : plus longue → plus courte, puis alphabétique
    par_code = {}
    for o in oeuvres:
        par_code.setdefault(o["code"], []).append(o)
    groupes, autres = [], []
    for code, liste in par_code.items():
        if code not in ("Inconnu", "Anonymous") and len(liste) >= MIN_PAGE_COMPOSITEUR:
            groupes.append({"nom": liste[0]["compositeur"], "oeuvres": liste})
        else:
            autres += liste
    groupes.sort(key=lambda g: (-len(g["oeuvres"]), g["nom"]))
    if autres:
        groupes.append({"nom": "Autres compositeurs", "oeuvres": autres})
    for g in groupes:
        g["slug"] = slug(g["nom"])
        g["oeuvres"] = sorted([o for o in g["oeuvres"] if o.get("duree")], key=lambda o: -o["duree"]) + \
            sorted([o for o in g["oeuvres"] if not o.get("duree")], key=lambda o: cle_naturelle(o["titre"]))
        g["taille"] = sum(o["taille"] for o in g["oeuvres"])
        ep = sorted({o["epoque"] for o in g["oeuvres"]} - {"Époque non renseignée"})
        g["epoques"] = ", ".join(ep) or "époque non renseignée"

    # Pages des compositeurs (mises en page en rotation sur tout le site)
    bilan, n_global = [], 0
    for g in groupes:
        b = page_groupe(g, n_global)
        n_global += len(b)
        bilan += b
    if morceaux:
        page_musique(morceaux)
        lecteur_musique(morceaux)

    avec_visuel = [o for o in sorted(oeuvres, key=lambda o: cle_naturelle(o["titre"])) if o.get("visuel")]
    pdfs = [o for o in avec_visuel if o["type_visuel"] == "pdf"]
    copeaux = echantillon(pdfs or avec_visuel, 24, 0.5)
    pied = echantillon(avec_visuel, 44, 0.15)  # pas de vidéo : échantillon sur tout l'alphabet, toutes sortes de visuels
    total_octets = sum(o["taille"] for o in oeuvres) + sum(z["taille"] for o in oeuvres for z in o["zips"]) + sum(m["taille"] for m in morceaux)
    nb_fichiers = sum(o["nb_fichiers"] for o in oeuvres) + sum(len(o["zips"]) for o in oeuvres) + len(morceaux)
    accueil(groupes, oeuvres, morceaux, copeaux, total_octets, nb_fichiers)

    # Profil → modules (matrice §3.3, décidée sans demander)
    nb_images = len(avec_visuel)
    grandes = sum(1 for o in avec_visuel if o.get("dims", (0, 0))[0] >= 256)
    nb_dossiers = len(groupes) + (1 if morceaux else 0)
    nb_pages = 1 + len(bilan) + (1 if morceaux else 0)
    MODULES = {
        "rideau": nb_pages >= 2, "ambilight": grandes > 0, "holo": True, "onde": bool(morceaux),
        "palette": len(oeuvres) + len(morceaux) > 100 or nb_dossiers >= 3, "carrousel": nb_images > 0,
        "loupe": any(o["visuel"].get("loupe") for o in avec_visuel), "exposition": nb_images >= 10, "revelations": True,
        "explosions": True, "constellation": 4 <= nb_dossiers <= 40, "carnet": nb_dossiers >= 3 or nb_pages >= 5,
        "minicarte": True, "gardefou": True,
    }
    recherche = ([{"t": o["titre"], "s": " · ".join(x for x in (o["compositeur"], o["epoque"], o["instrument"], o["opus"]) if x),
                   "l": url(o["lien"].split("#")[0]) + "#" + o["id"], "i": url(o["visuel"]["miniatures"]) if o.get("visuel") else "", "k": "œuvre"}
                  for o in oeuvres]
                 + [{"t": g["nom"], "s": f"{len(g['oeuvres'])} œuvres · {g['epoques']}", "l": f"compositeurs/{g['slug']}.html",
                     "i": url(next((o["visuel"]["miniatures"] for o in g["oeuvres"] if o.get("visuel")), "")), "k": "compositeur"} for g in groupes]
                 + [{"t": os.path.splitext(m["nom"])[0], "s": f"Morceau MP3 · {mmss(m['duree'])}", "l": url(m["lien"].split("#")[0]) + "#" + m["lien"].split("#")[1],
                     "i": "", "k": "morceau"} for m in morceaux]
                 + [{"t": "Accueil", "s": "Page d’accueil", "l": "index.html", "i": "", "k": "page"}]
                 + ([{"t": "Musique", "s": "Les morceaux MP3", "l": f"{MUSIQUE}/index.html", "i": "", "k": "page"}] if morceaux else []))
    pellicule = [{"n": o["titre"], "i": url(o["visuel"]["miniatures"]), "l": url(o["lien"].split("#")[0]) + "#" + o["id"]} for o in pied]
    ecrire(os.path.join(SITE, "donnees.js"),
           "/* Généré par generer.py — ne pas modifier à la main */\n"
           f"window.MODULES = {json.dumps(MODULES)};\n"
           "window.DONNEES_PELLICULE_TITRE = \"Défilé des partitions\";\n"
           f"window.DONNEES_PELLICULE = {json.dumps(pellicule, ensure_ascii=False, separators=(',', ':'))};\n"
           f"window.RECHERCHE = {json.dumps(recherche, ensure_ascii=False, separators=(',', ':'))};\n")

    print("\nPages produites :")
    print(f"  index.html  (accueil : {len(groupes)} compositeurs + musique, {len(copeaux)} copeaux)")
    for p, k, disp in bilan:
        print(f"  {p}  → {k} œuvres  [{disp}]")
    if morceaux:
        print(f"  {MUSIQUE}/index.html → {len(morceaux)} morceaux")
        print(f"  _site/musique.html → {len(morceaux)} morceaux (lecteur)")
    print("\nModules : " + ", ".join(f"{k}={'oui' if v else 'non'}" for k, v in MODULES.items()))
    print(f"Visuels : {sum(1 for o in oeuvres if o.get('type_visuel') == 'pdf')} PDF, "
          f"{sum(1 for o in oeuvres if o.get('type_visuel') == 'rouleau')} rouleaux MIDI, "
          f"{sum(1 for o in oeuvres if o.get('type_visuel') == 'apercu')} aperçus Mutopia, {sum(1 for o in oeuvres if not o.get('visuel'))} sans visuel")

    echecs, n_themes = verifier_contraste()
    medias = len(oeuvres) + len(morceaux)
    ecrire(os.path.join(SITE, "site.json"), json.dumps({
        "id": os.path.basename(RACINE), "titre": "Partitions — salle de concert", "date": __import__("datetime").date.today().isoformat(),
        "medias": medias, "types": ["partitions", "pdf", "midi", "lilypond", "zip", "audio"], "apercu": "_site/apercu.jpg",
        "curseur": CURSEUR}, ensure_ascii=False, indent=1))
    if "--sans-capture" not in sys.argv:
        print("Capture de l’aperçu :", "ok" if capture_apercu() else "échec")
        act = os.path.join(BIBLIO, "actualiser_sites.py")
        if os.path.exists(act):
            subprocess.run([sys.executable, act])
    if echecs:
        sys.exit(1)


if __name__ == "__main__":
    main()
