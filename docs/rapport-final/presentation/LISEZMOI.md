# Présentation de soutenance — Audit Trivy / Jit

Présentation animée avec **Manim Slides**, 19 diapos, fond clair projetable en
salle éclairée.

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

python -m manim render -qm partie1.py D01_Garde D02_Sommaire D03_Sujet \
    D04_Methode D05_ScanInitial D06_Triage D07_Constats

python -m manim render -qm partie2.py D08_Preuve D09_Corrections \
    D10_NonRegression D11_CIBloquante D12_JitImprevu D13_Substitution

python -m manim render -qm partie3.py D14_Conformite D15_Gouvernance \
    D16_Exceptions D17_Decision D18_Limites D19_Cloture
```

`-qm` = 720p30. Pour la projection finale, `-qh` donne du 1080p60 (plus long).

## Présenter

```bash
python -m manim_slides present D01_Garde D02_Sommaire D03_Sujet D04_Methode \
    D05_ScanInitial D06_Triage D07_Constats D08_Preuve D09_Corrections \
    D10_NonRegression D11_CIBloquante D12_JitImprevu D13_Substitution \
    D14_Conformite D15_Gouvernance D16_Exceptions D17_Decision D18_Limites \
    D19_Cloture
```

Navigation : **→** ou **espace** pour avancer, **←** pour reculer, **q** pour
quitter.

## Export HTML autonome

```bash
python -m manim_slides convert --one-file --offline \
    D01_Garde D02_Sommaire D03_Sujet D04_Methode D05_ScanInitial D06_Triage \
    D07_Constats D08_Preuve D09_Corrections D10_NonRegression D11_CIBloquante \
    D12_JitImprevu D13_Substitution D14_Conformite D15_Gouvernance \
    D16_Exceptions D17_Decision D18_Limites D19_Cloture \
    AuditTrivyJit.html
```

**`--one-file --offline` sont indispensables.** Sans elles, l'export dépend
d'un CDN et d'un `index.js` jamais généré : page blanche le jour de la
soutenance.

Vérifier l'autonomie du fichier :

```bash
grep -c 'data:video/mp4' AuditTrivyJit.html     # doit valoir 42, pas 19
grep -cE 'src="https?://' AuditTrivyJit.html    # doit valoir 0
```

**Pourquoi 42 et non 19.** Manim Slides embarque une vidéo **par segment
d'animation**, pas par diapositive : une diapo qui contient deux `self.pause()`
produit trois segments. Le total attendu est donc la somme des segments, pas le
nombre de diapos. Pour le recalculer sans le deviner :

```bash
python -c "import json,glob;print(sum(len(json.load(open(f,encoding='utf8'))['slides']) for f in glob.glob('slides/D*.json')))"
```

Mesure du 11 décembre 2026 : **42 segments pour 19 diapositives**, et **0**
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

### Extraire les 19 images d'un coup

```bash
mkdir -p _verif
for f in $(find media/videos -name "D*.mp4" | grep -v partial | sort); do
  ffmpeg -loglevel error -sseof -0.12 -i "$f" -frames:v 1 -update 1 -y "_verif/$(basename "$f" .mp4).png"
done
```

`-sseof -0.12` prend l'image 0,12 s avant la fin : c'est l'état final de la
diapo, pas un fondu en cours.

### Contrôle effectué le 11 décembre 2026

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

Cible : **15 minutes** de présentation. À ajuster si la durée imposée diffère.

| № | Titre | Durée | Message à faire passer | Orateur |
|--:|---|--:|---|---|
| 01 | Page de garde | 0:30 | Le fil conducteur : une décision vérifiable | Youssef |
| 02 | Sommaire | 0:30 | Trois moments clés : triage, CI, conformité | Youssef |
| 03 | La cible auditée | 0:50 | Version figée, jamais exposée | Youssef |
| 04 | Méthode | 0:50 | Prouver est l'étape que l'outil ne fait pas | Youssef |
| 05 | Scan initial | 0:50 | 98 détections, toutes triées à la main | Youssef |
| 06 | Détecté ≠ exploitable | 1:10 | Le cœur du travail : trois questions par détection | Youssef |
| 07 | Trois constats | 0:50 | F-001, F-002, F-003 sur la chaîne JWT | Youssef |
| 08 | Prouver F-001 | 1:10 | 200 avant, 401 après : la preuve rejouable | Othmane |
| 09 | Avant / après | 1:00 | 124 → 105, et pourquoi pas 98 | Othmane |
| 10 | Non-régression | 0:50 | 417/417 et 545/545, 7 tests inversés assumés | Othmane |
| 11 | CI bloquante | 1:10 | HTTP 405 : le contrôle tient vraiment | Othmane |
| 12 | Jit a disparu | 1:00 | Mesuré, daté, jamais présenté comme du Jit | Othmane |
| 13 | Substitution | 0:50 | Ce qui est couvert, ce qui ne l'est pas | Othmane |
| 14 | Conformité | 1:00 | Un constat rattaché à cinq référentiels | Youssef |
| 15 | Gouvernance | 0:50 | Chaque contrôle technique sert une fonction | Youssef |
| 16 | Exceptions | 0:50 | 28 exceptions datées, échéance au 31/12 | Youssef |
| 17 | Décision | 1:00 | Verdict structurel, pas provisoire | Othmane |
| 18 | Limites | 0:50 | Une limite déclarée vaut mieux qu'une conclusion fabriquée | Othmane |
| 19 | Clôture | 0:30 | Quatre idées à retenir | Les deux |

**Total : ≈ 15 min.** Temps de parole équilibré : 9 diapos pour Youssef,
9 pour Othmane, la dernière à deux.

## À compléter avant la soutenance

| Élément | Où | État |
|---|---|---|
| Nom de l'encadrant | `partie1.py`, classe `D01_Garde` | `[À REMPLACER]` |
| Logos des établissements | `assets/` | **Fournis** — ENSA et USMS, en-tête image |
| Trace écrite de la validation | diapo 13 | `[À JOINDRE PAR L'ÉQUIPE]` |
| Durée imposée | ce tableau | À confirmer |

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
├── theme.py      ← palette, polices, briques réutilisables
├── base.py       ← classe de base : fond, trame, pied, pauses
├── partie1.py    ← diapos 01 à 07
├── partie2.py    ← diapos 08 à 13
├── partie3.py    ← diapos 14 à 19
└── LISEZMOI.md
```

## Palette

Chaque couleur a un sens fixé une fois pour toutes, **jamais décoratif**. Les
ratios sont calculés sur fond blanc ; si une couleur change, vérifier son
contraste (minimum 4,5:1) plutôt que de le deviner.

| Rôle | Code | Usage |
|---|---|---|
| `PRIM` | `#0015A8` | Le projet, ce qui est démontré |
| `SEC` | `#00765C` | Succès, validation |
| `ERR` | `#B8180A` | Erreur, danger, blocage |
| `WARN` | `#8A4A00` | Avertissement, réserve |

Taille de texte minimale imposée par le code : **22 px** (`MIN_TEXT` dans
`theme.py`). Un texte à 15 px est illisible au fond d'une salle.
