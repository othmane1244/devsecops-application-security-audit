# Livrables de soutenance

Ce dossier regroupe ce qui est remis au jury. Le dossier d'audit complet
(analyses, preuves, scripts) reste dans [`docs/`](../docs/),
[`reports/`](../reports/) et [`scripts/`](../scripts/).

| Livrable | Emplacement | Format |
|---|---|---|
| Rapport de projet (modèle ENSA) | [`rapport/Rapport_Audit_JuiceShop.pdf`](rapport/Rapport_Audit_JuiceShop.pdf) | PDF, 28 pages, et [Word](rapport/Rapport_Audit_JuiceShop.docx) modifiable |
| **Rapport d'ingénieur (LaTeX, version recommandée)** | [`rapport-ingenieur/main.pdf`](rapport-ingenieur/main.pdf) | PDF, 42 pages, source [`main.tex`](rapport-ingenieur/main.tex) |
| Rapport final (version LaTeX) | [`rapport-latex/main.pdf`](rapport-latex/main.pdf) | PDF, source [`main.tex`](rapport-latex/main.tex) |
| **Archive à déposer sur Classroom** | [`livrable-final/LIVRABLE-FINAL-Audit-JuiceShop.zip`](livrable-final/LIVRABLE-FINAL-Audit-JuiceShop.zip) | ZIP, 4 Mo : rapport, codes et scripts, vidéo de démonstration |
| Présentation de soutenance | [`presentation/AuditTrivyJit.html`](presentation/AuditTrivyJit.html) | HTML autonome, s'ouvre dans un navigateur |
| Codes sources et scripts | [`scripts/`](../scripts/) et le fork [`juice-shop`](https://github.com/othmane1244/juice-shop/tree/audit/corrections) | dépôt git |
| Vidéo de démonstration | à déposer sur Classroom | MP4 |

## Rapport (`rapport/`)

Le rapport Word suit le modèle de rapport de TP de l'ENSA Béni Mellal
([`modele-ensa.docx`](rapport/modele-ensa.docx)). Il couvre la partie
théorique (chapitre 1) et la partie pratique (chapitres 2 à 5).

Pour le régénérer (Python 3 avec `python-docx`, Microsoft Word pour le PDF) :

```powershell
cd livrables\rapport
python figures_depuis_diapos.py   # recadre les figures depuis les diapos rendues
python generer_rapport.py         # produit Rapport_Audit_JuiceShop.docx
powershell -ExecutionPolicy Bypass -File exporter_pdf.ps1   # table des matières + PDF
```

`figures_depuis_diapos.py` lit les images de contrôle de
`presentation/_verif/` (non versionnées) ; les figures déjà recadrées sont
dans `rapport/figures/`, donc cette étape est facultative.

## Rapport d'ingénieur (`rapport-ingenieur/`)

Réécriture du rapport Word au format d'un rapport de projet d'élèves
ingénieurs : listes des figures et des
tableaux, chapitre théorique, Gantt, bibliographie citée dans le texte,
figures TikZ et extraits de code réels. Les défauts du rapport Word qui ont
motivé cette version sont listés dans
[`CRITIQUE-rapport-word.md`](rapport-ingenieur/CRITIQUE-rapport-word.md).

Compilation (MiKTeX ou TeX Live, avec `biber`) :

```powershell
cd livrables\rapport-ingenieur
latexmk -pdf main.tex
```

## Présentation (`presentation/`)

Présentation animée avec Manim Slides. Le fichier
[`AuditTrivyJit.html`](presentation/AuditTrivyJit.html) contient toutes les
vidéos : il suffit de l'ouvrir. Le rendu, la palette et les commandes sont
décrits dans [`presentation/LISEZMOI.md`](presentation/LISEZMOI.md).
