# Partitions — salle de concert

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 25678_Pdfs_Pss_Zip »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/25678_Pdfs_Pss_Zip/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · sous-dossiers (non versionnés) : 5 |
| `_site/` | HTML : 1 · images : 1 · code : 8 · textes : 1 · sous-dossiers (non versionnés) : 4 |
| `1358_Pdfs_Pss/` | sous-dossiers (non versionnés) : 1348 |
| `1358_Pdfs_Pss_Zip/` | archives : 1348 |
| `compositeurs/` | HTML : 36 |
| `musique/` | HTML : 1 · audio : 9 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Site statique local (HTML/CSS/JS pur, sans framework ni Internet) qui présente le tiroir
`25678_Pdfs_Pss_Zip` : **436 œuvres classiques** (bibliothèque Mutopia : PDF A4 et Letter, PostScript,
MIDI, sources LilyPond, archives ZIP) et **9 morceaux MP3**.

## Ouvrir le site
Double-cliquez sur **`index.html`** (Chrome, Edge ou Firefox récents). Tout fonctionne en `file://`.

Le bouton **♫ Musique** ouvre le lecteur dans une **fenêtre pop-up** : autorisez les pop-ups pour ce
site (icône dans la barre d'adresse) — sinon un message vous le demande. La musique continue pendant
que vous naviguez ; recliquer sur ♫ Musique ne relance pas le morceau.

## Structure
```
index.html                      accueil : présentation, « Les compositeurs » (constellation + cases), « Copeaux de pellicule »
compositeurs/<nom>.html         une page par compositeur (≥ 3 œuvres), « Autres compositeurs » pour les autres ; 50 œuvres max par page
musique/index.html              les 9 MP3 (vinyles, onde sonore réelle)
1358_Pdfs_Pss/                  vos partitions (jamais modifiées)
1358_Pdfs_Pss_Zip/              vos archives ZIP (jamais modifiées)
_site/                          code commun et fichiers générés
  site.css · site.js · effets.js · lecteur.js · donnees.js
  musique.html                  lecteur musique (fenêtre indépendante)
  miniatures/ grandes/ loupe/   1re page des PDF (384 / 1000 / 2000 px) et rouleaux de pianola dessinés d'après les MIDI
  generer.py                    le générateur ; durees.json = cache des durées
  univers.md                    fiche d'univers ; site.json + apercu.jpg = inscription au registre des sites
  tests/                        banc.mjs (Chrome headless), verifier_liens.py, captures/
```

## Fonctionnalités
- **Cartes d'œuvre** : 1re page de la partition (ou rouleau de pianola dessiné d'après le MIDI, ou portée
  stylisée quand il n'y a que des sources LilyPond), titre, compositeur, opus, date, époque, instrumentation
  (traduite), durée MIDI, poids, et tous les fichiers : PDF A4/Letter, PostScript, MIDI, LilyPond, ZIP.
- **Tri** : de l'œuvre la plus longue à la plus courte (durée réelle des MIDI), puis alphabétique.
- **Visionneuse** : clic sur une partition ; ← → , Échap ; lien « 📄 Ouvrir le PDF » ; halo coloré (ambilight) ;
  **loupe ×3** (touche `L` ou 🔍, molette = ×2 à ×6) qui charge la version 2000 px.
- **Barre** : ♫ Musique · Aa (9 polices) · ⌂ Accueil · ◐ Thèmes (23 ambiances, dont « Papier à musique » et
  « Salle de concert »). Thème et police sont mémorisés et suivis par le lecteur.
- **✦ Mes sites** (dernière entrée du menu) : la galaxie de tous vos sites générés, avec recherche et tri.
- **Ctrl+K** (ou `/`) : recherche instantanée d'une œuvre, d'un compositeur, d'un thème, d'une police, d'un site.

## Modules d'effets actifs (voir `_site/univers.md`)
Galaxie des sites · curseur « note de musique » (ruban de portée, clé de sol au survol, libellés « Lire »,
« Écouter », « Télécharger ») · rideau de scène entre les pages · ambilight · cartes holographiques ·
onde sonore réelle · palette Ctrl+K · carrousel 3D (pages en mise en page « carrousel ») · loupe ·
mode Exposition (▷ Exposition) · révélations au défilement · explosions de notes au clic ·
constellation des compositeurs · carnet d'explorateur (✪ Carnet) · mini-carte · garde-fou de fluidité
(réduit les effets sous 40 images/s). Avec « réduire les animations » (Windows), les effets sont coupés.

## Ressources externes et hors-ligne
Chaque page charge aussi `style.css`, `basedusite.css`, `script.js` et `menu.js` depuis filedn.eu.
Nos fichiers passent après et gardent le dernier mot (couleurs verrouillées, contraste contrôlé). Sans
Internet, le site est identique : le menu distant est remplacé par un menu local qui ne contient que
« ✦ Mes sites ».

**Correction de `menu.js`** : ce script insère son menu *dans* notre barre d'outils. `site.js` le
remet à sa place (réseaux sociaux → menu → barre), supprime les doublons et ajoute « ✦ Mes sites »
en dernier, au chargement puis 800 ms après. Les boutons utilisent la délégation d'événements pour
survivre à la réécriture de la barre.

## Régénérer
```
python _site\generer.py
```
Requis : Python 3.12, Pillow, PyMuPDF, mido, numpy, ffmpeg/ffprobe dans le PATH, Chrome (capture de
l'aperçu). Les rendus déjà faits et les durées (cache `durees.json`) sont réutilisés. Le générateur
affiche les pages produites, les modules activés et le tableau de contraste des 23 thèmes, écrit
`site.json` + `apercu.jpg` puis relance `actualiser_sites.py`.

Tests : `node _site\tests\banc.mjs tout` puis `python _site\tests\verifier_liens.py`.

## Registre des sites
Le menu « ✦ Mes sites » lit `_Bibliotheque_Sites\sites.js` (dans le dossier de travail local, hors de ce dépôt).
Pour le reconstruire après avoir ajouté, déplacé ou supprimé un site :
```
python "<dossier de travail>\_Bibliotheque_Sites\actualiser_sites.py"
```
