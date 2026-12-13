# Présentation de soutenance — Audit Trivy / Jit

Présentation animée avec **Manim Slides** : 15 diapos pour **12 minutes**, fond
clair projetable en salle éclairée, **trois couleurs** seulement (voir Palette).

## ⚠️ Ne pas supprimer `fonts/`

Le dossier `fonts/` contient les trois polices (licence OFL) et le fichier
`OFL.txt`. Elles sont **embarquées volontairement**.

Si une police manque, **Manim la remplace en silence** par une police de
secours **qui perd les accents français** : le code source dit « réel »,
l'image affiche « reel ». Aucune erreur, aucun avertissement. Le défaut
n'apparaît qu'à l'image projetée, devant le jury.

`theme.py` vérifie leur présence au chargement et **refuse de démarrer** si
l'une d'elles manque, plutôt que de produire une présentation défectueuse.

Vérification manuelle :

```bash
python -c "import manimpango; print([f for f in manimpango.list_fonts() if 'Archivo' in f or 'Space Mono' in f])"
# attendu : ['Archivo', 'Archivo Narrow', 'Space Mono']
```

### Installer les polices : indispensable pour un rendu raisonnable

**Sous Windows, une police chargée par `manimpango.register_font()` force
fontconfig à relire son cache à chaque rendu de texte.** Mesuré sur cette
machine : **≈ 8 s par objet `Text`**, contre **≈ 0,07 s** pour une police
installée dans le système. Pour 19 diapos, cela fait la différence entre
**plus d'une heure** et quelques minutes.

`theme.py` gère les deux cas : il n'appelle `register_font()` que si la police
**manque** au système. Mais pour un rendu rapide, installer les polices :

```powershell
# Installation pour l'utilisateur courant (pas de droits administrateur)
$dest = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
New-Item -ItemType Directory -Path $dest -Force | Out-Null
$reg = 'HKCU:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts'
Get-ChildItem 'fonts\*.ttf' | ForEach-Object {
  $t = Join-Path $dest $_.Name
  Copy-Item $_.FullName $t -Force
  Set-ItemProperty -Path $reg -Name ($_.BaseName + ' (TrueType)') -Value $t
}
```

Sous Linux : copier les `.ttf` dans `~/.local/share/fonts/` puis `fc-cache -f`.

**Garder `fonts/` quand même** : c'est ce qui rend le projet portable, et le
repli par `register_font()` fonctionne sur une machine où rien n'est installé.

## Versions

Développé et vérifié avec :

```
manim 0.19.0   ·   manim-slides 5.7.0   ·   Python 3.13   ·   ffmpeg 8.1.1
```

Le prompt de référence cite manim 0.22.1 / manim-slides 5.7.1. Le rendu a été
fait avec les versions ci-dessus, qui fonctionnent ensemble. **Avant de
changer de version, refaire un rendu complet et revérifier les images** : une
montée de version peut déplacer les mises en page.

## Rendu

Toujours **nommer explicitement les classes** : `manim render fichier.py` sans
noms rend **zéro diapo**, sans erreur apparente.

```bash
cd presentation

python -m manim render -qm partie1.py D01_Garde D02_Sommaire D03_Problematique D04_CibleMethode D05_Triage D06_Constats

python -m manim render -qm partie2.py D07_Preuve D08_AvantApres D09_CI D10_Jit

python -m manim render -qm partie3.py D11_Conformite D12_Gouvernance D13_Decision D14_Limites D15_Cloture
```

`-qm` = 720p30. Pour la projection finale, `-qh` donne du 1080p60 (plus long).

## Présenter

```bash
python -m manim_slides present D01_Garde D02_Sommaire D03_Problematique D04_CibleMethode D05_Triage D06_Constats \
    D07_Preuve D08_AvantApres D09_CI D10_Jit \
    D11_Conformite D12_Gouvernance D13_Decision D14_Limites D15_Cloture
```

Navigation : **→** ou **espace** pour avancer, **←** pour reculer, **q** pour
quitter.

## Export HTML autonome

```bash
python -m manim_slides convert --one-file --offline \
    D01_Garde D02_Sommaire D03_Problematique D04_CibleMethode D05_Triage D06_Constats \
    D07_Preuve D08_AvantApres D09_CI D10_Jit \
    D11_Conformite D12_Gouvernance D13_Decision D14_Limites D15_Cloture \
    AuditTrivyJit.html
```

**`--one-file --offline` sont indispensables.** Sans elles, l'export dépend
d'un CDN et d'un `index.js` jamais généré : page blanche le jour de la
soutenance.

Vérifier l'autonomie du fichier :

```bash
grep -o 'data:video/mp4' AuditTrivyJit.html | wc -l   # doit valoir 34, pas 15
grep -cE 'src="https?://' AuditTrivyJit.html    # doit valoir 0
```

**Pourquoi 34 et non 15.** Manim Slides embarque une vidéo **par segment
d'animation**, pas par diapositive : une diapo qui contient deux `self.pause()`
produit trois segments. Le total attendu est donc la somme des segments, pas le
nombre de diapos. Pour le recalculer sans le deviner :

```bash
python -c "import json,glob;print(sum(len(json.load(open(f,encoding='utf8'))['slides']) for f in glob.glob('slides/D*.json')))"
```

Mesure du 13 décembre 2026 : **34 segments pour 15 diapositives**, et **0**
référence réseau. Noter aussi que l'export utilise `data-background-video` et
non des balises `<video>` : chercher `<video` renvoie `0`, ce qui est normal et
n'indique pas un export cassé.

Puis **le tester réseau coupé** : couper le Wi-Fi, ouvrir le fichier, parcourir
toutes les sections, vérifier qu'aucune requête n'échoue.

Dans l'export HTML, la touche **S** affiche les notes d'orateur.

## Vérification des images — la règle la plus importante

**Après chaque rendu, extraire une image et la REGARDER.**

```bash
f=media/videos/partie1/720p30/D05_ScanInitial.mp4
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
ffmpeg -y -ss $(python -c "print(float('$dur')-0.05)") -i "$f" -frames:v 1 verif.png
```

Capturer **près de la fin** de la vidéo : au milieu, on photographie une
animation inachevée et on croit à tort qu'un élément manque.

Relire le `.py` ne détecte **jamais** :

- les accents perdus par substitution de police ;
- les chevauchements (une note sur le pied de page, une liste sous le titre) ;
- un texte qui sort du cadre à droite.

Ces défauts ont été rencontrés pendant la construction de cette présentation.
Aucun n'était visible dans le code.

### Extraire les 15 images d'un coup

```bash
mkdir -p _verif
for f in $(find media/videos -name "D*.mp4" | grep -v partial | sort); do
  ffmpeg -loglevel error -sseof -0.12 -i "$f" -frames:v 1 -update 1 -y "_verif/$(basename "$f" .mp4).png"
done
```

`-sseof -0.12` prend l'image 0,12 s avant la fin : c'est l'état final de la
diapo, pas un fondu en cours.

### Refonte du 13 décembre 2026

15 diapos pour 12 minutes, trois couleurs, peu de texte à l'écran : le
discours est dans les notes d'orateur (touche **S**). Les 15 images finales
ont été regardées une par une ; défauts trouvés et corrigés :

| Diapo | Défaut | Correction |
|---|---|---|
| Toutes | `tenir_dans_cadre()` **agrandissait** un texte court collé à la marge (il testait la position, pas la largeur) | Ne fait plus que réduire un objet trop large |
| 03 | Les cartes chevauchaient le cadre de la question | Mise en colonnes, espacements recalculés |
| 05 | Légendes CRITICAL et HIGH superposées (segment trop étroit) | Légende sur une ligne au-dessus de la barre |
| 07 | « HTTP 200 » sortait du cadre à droite | Cibles décalées vers la gauche |
| 08 | « 124 » touchait le séparateur de colonnes | Barres raccourcies |
| 11 | L'identifiant DNSSI débordait sur sa description | Descriptions retirées, identifiants seuls |

Le pied de page affichait encore « AMAN », reste de la maquette d'origine :
remplacé par la partie et le numéro de page.

### Contrôle effectué le 11 décembre 2026 (version à 19 diapos)

Les 19 images ont été regardées une par une. Accents intacts partout. Trois
défauts trouvés et corrigés, aucun détectable à la lecture du code :

| Diapo | Défaut | Correction |
|---|---|---|
| D04 | La ligne de source touchait les deux marges | `tenir_dans_cadre(src, limite=5.9)` |
| D07 | Les trois cartes empilées, de largeurs différentes, décrochaient à gauche | `egaliser_largeur()` + `aligned_edge=LEFT` |
| D08 | La ligne de preuve débordait du cadre | `tenir_dans_cadre(src, limite=5.9)` |

Également corrigé : D16 affichait « Dans 20 jours » en dur. Le délai est
maintenant calculé au rendu à partir du 31 décembre 2026, sinon la diapo
devient fausse le jour de la soutenance.

## Minutage

Cible : **12 minutes** de présentation, soit ≈ 48 s par diapo.

| № | Titre | Durée | Message à faire passer | Orateur |
|--:|---|--:|---|---|
| 01 | Page de garde | 0:25 | Le fil conducteur : une décision vérifiable | Othmane |
| 02 | Sommaire | 0:20 | Quatre parties, numérotées en bas de chaque diapo | Othmane |
| 03 | Problématique | 0:50 | Comment décider, preuves à l'appui, si on peut livrer ? | Othmane |
| 04 | Cible et méthode | 0:50 | Version figée ; prouver est l'étape que l'outil ne fait pas | Othmane |
| 05 | 98 détections, 3 constats | 1:00 | Deux filtres : les alias, puis trois questions | Othmane |
| 06 | Trois constats | 0:50 | F-001, F-002, F-003 sur la chaîne JWT | Othmane |
| 07 | Prouver F-001 | 1:00 | 200 avant, 401 après : la preuve rejouable | Youssef |
| 08 | Corriger sans casser | 0:55 | 124 → 105 à base constante ; 417/417 et 545/545 | Youssef |
| 09 | CI bloquante | 0:55 | HTTP 405 : le contrôle tient, même pour un administrateur | Youssef |
| 10 | Jit a disparu | 0:55 | Mesuré, daté, reproduit, jamais présenté comme du Jit | Youssef |
| 11 | Conformité | 0:45 | Un constat rattaché à cinq référentiels | Youssef |
| 12 | Gouvernance | 0:45 | Chaque outil sert une fonction ; 28 exceptions datées | Othmane |
| 13 | Décision | 0:55 | Bloquée en exposition réelle, sous conditions en labo | Othmane |
| 14 | Limites | 0:35 | Une limite déclarée vaut mieux qu'une conclusion fabriquée | Youssef |
| 15 | Clôture | 0:30 | Quatre idées à retenir, puis les questions | Les deux |

**Total : 12 min.** La répartition des orateurs est une proposition : à
ajuster entre vous.

## À compléter avant la soutenance

| Élément | Où | État |
|---|---|---|
| Nom de l'encadrant | `partie1.py`, classe `D01_Garde` | **Fait** : Abdelhadi ZINEDDINE |
| Logos des établissements | `assets/` | **Fournis** : ENSA et USMS |
| Trace écrite de la validation Jit | diapo 10, notes d'orateur | Demandée : mettre à jour la diapo à réception |
| Durée imposée | ce tableau | **12 minutes** |

## Page de garde

La diapo `D01_Garde` reprend la maquette du projet AMAN : logos des deux
établissements en en-tête séparés par un filet, surtitre du module, titre sur
deux lignes, phrase soulignée d'un trait bleu, puis les personnes en pastilles
et un pied à filet bleu.

Deux réglages viennent d'une mesure sur l'image, pas d'une estimation :

- les deux logos n'ont pas le même rapport hauteur/largeur. Ils sont mis à des
  hauteurs différentes (0,88 et 1,16) puis `match_y` aligne leurs centres, pour
  que les marges latérales soient égales (mesuré : 41 px à gauche, 38 à droite).
  Sans cela le logo USMS arrivait à 22 px du bord et paraissait rogné ;
- le filet d'en-tête se positionne **sous le plus bas des deux logos**
  (`bas_logos - 0.18`). À hauteur fixe, il traversait le logo ENSA — un défaut
  invisible à la lecture du code, vu seulement à l'image.

Les logos proviennent du projet AMAN (`AICYBER-OPENCTI/docs/demo/slides/assets`).

## Structure

```
presentation/
├── fonts/        ← les .ttf + OFL.txt (NE PAS SUPPRIMER)
├── assets/       ← ensa-logo.png, usms-logo.png (NE PAS SUPPRIMER)
├── theme.py      ← palette, polices, en-tête, pied de page, briques
├── base.py       ← classe de base : fond, trame, pied, pauses
├── partie1.py    ← diapos 01 à 06 (garde → constats)
├── partie2.py    ← diapos 07 à 10 (preuve → Jit)
├── partie3.py    ← diapos 11 à 15 (conformité → clôture)
└── LISEZMOI.md
```

## Palette

**Trois couleurs, pas une de plus.** Chacune a un sens fixé une fois pour
toutes ; aucune n'est décorative.

| Rôle | Code | Usage |
|---|---|---|
| `INK` et ses gris | `#111114`, `#55555E`, `#D4D4DA` | Le texte, la structure, les filets |
| `PRIM`, bleu | `#0015A8` | Le projet : ce qui est démontré, corrigé, validé |
| `ERR`, rouge | `#B8180A` | Le danger : criticité, ce qui est bloqué |

Les anciens noms `SEC` et `WARN` existent encore dans `theme.py` mais pointent
vers le bleu et l'encre : le succès se dit en bleu, une réserve en noir.

Les parties ne sont pas distinguées par la couleur mais par leur **numéro**
(01 à 04), affiché dans le sommaire et dans le pied de chaque diapo.

Taille de texte minimale imposée par le code : **22 px** (`MIN_TEXT` dans
`theme.py`). Un texte à 15 px est illisible au fond d'une salle.
