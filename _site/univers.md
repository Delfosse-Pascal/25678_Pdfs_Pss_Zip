# Fiche d'univers — « Salle de concert & gravure de partitions »

Contenu : 436 œuvres classiques (bibliothèque Mutopia : PDF A4/Letter, PostScript, sources LilyPond,
MIDI, archives ZIP) + 9 morceaux MP3. Profil dominant : **documents (partitions)** avec une forte
composante **musique**.

## Ambiance
Solennel · raffiné · vivant (une salle de concert à l'heure du lever de rideau).

## Couleurs (5 teintes nommées)
| Nom | Valeur | Usage |
|---|---|---|
| Papier à musique | `#f6efe0` | fond clair, fond des vignettes de partition |
| Encre de gravure | `#1f1813` | texte, centre du curseur |
| Velours bordeaux | `#7a1430` | accent principal (clair), rideau de scène |
| Or de loge | `#c9a23a` | dorures, curseur, explosions, accent (sombre : `#e6c062`) |
| Bleu de salle | `#1d2340` | fonds sombres décoratifs, dos des cartes |

## Motifs (inline, jamais d'image externe)
- **Portée** : 5 lignes fines (SVG inline / `repeating-linear-gradient`) — en-tête, fonds de cases.
- **Clé de sol** : tracé SVG inline (cartes sans visuel, curseur au survol).
- **Notes** ♪ ♫ ♩ ♬ (glyphes) : explosions, traînée du curseur.
- **Barres de mesure** : cadre-viseur du curseur sur les images.

## Textures
- Grain de papier : `feTurbulence` (SVG inline en data-URI dans le CSS), très discret.
- Velours : `repeating-linear-gradient` en plis verticaux + ombrage, frange dorée.
- Rouleau de pianola : vignettes générées depuis les MIDI (notes en rectangles sur papier crème).

## Composition
En-tête en fronton (titre serif doré/bordeaux, portée animée dessous, 2 halos), cartes = feuillets de
partition posés de biais, accueil = « Les compositeurs » en constellation (astres = compositeurs,
taille ∝ nombre d'œuvres) puis grille de cases, puis « Copeaux de pellicule ».

## Typographie des titres
Georgia (constante), petites capitales pour les sous-titres de section.

## Signature animée
- **Rideau** : rideau de scène en velours bordeaux à deux pans qui se ferment depuis les côtés
  (350 ms), frange dorée ; il se rouvre à l'arrivée sur la page suivante.
- **Explosions au clic** : 8 à 14 notes de musique (♪ ♫ ♩ ♬) or et encre qui jaillissent en gerbe,
  tournent et retombent.
- **Trait d'en-tête** : une portée de 5 lignes qu'une note dorée parcourt en boucle.

## Curseur (unique — voir `curseurs.json`)
- **Forme** : tête de note (ellipse inclinée −20°, 24 × 17 px) au contour or, avec sa hampe, qui
  vibre légèrement (vibrato) ; s'incline selon la vitesse.
- **Centre** : point d'encre 4 px `#1f1813` cerclé d'un liseré crème `#fff7e6` (lisible sur tout fond).
- **Traînée** : ruban de **portée à 5 lignes** qui suit le tracé de la souris et s'efface, d'où
  s'échappent de temps en temps des notes ♪ qui montent en ondulant.
- **Survol** : liens/boutons → la note devient **clé de sol** dorée + libellé contextuel
  (« Ouvrir », « Écouter », « Voir », « Lire », « Télécharger ») ; images → **viseur à barres de mesure**
  ; champs de saisie → caret d'encre clignotant.
- **Clic** : accord — 3 ondes concentriques or + gerbe de notes (module 12).
