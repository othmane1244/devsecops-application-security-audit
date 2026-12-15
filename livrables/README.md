# Livrables de soutenance

Ce dossier regroupe ce qui est remis au jury. Le dossier d'audit complet
(analyses, preuves, scripts) reste dans [`docs/`](../docs/),
[`reports/`](../reports/) et [`scripts/`](../scripts/).

| Livrable | Emplacement | Format |
|---|---|---|
| **Archive à déposer sur Classroom** | [`livrable-final/LIVRABLE-FINAL-Audit-JuiceShop.zip`](livrable-final/LIVRABLE-FINAL-Audit-JuiceShop.zip) | ZIP, 4 Mo : rapport, codes et scripts, vidéo |
| Rapport de projet | [`rapport-ingenieur/main.pdf`](rapport-ingenieur/main.pdf) | PDF, 42 pages, source LaTeX [`main.tex`](rapport-ingenieur/main.tex) |
| Vidéo de démonstration | [`video/demonstration-audit-juice-shop.mp4`](video/demonstration-audit-juice-shop.mp4) | MP4, 3 min 50, sans audio, sous-titres incrustés et [`.srt`](video/demonstration-audit-juice-shop.srt) |
| Présentation de soutenance | [`presentation/AuditTrivyJit.html`](presentation/AuditTrivyJit.html) | HTML autonome, s'ouvre dans un navigateur |
| Script oral (10 minutes) | [`presentation/SCRIPT-ORAL-10min.md`](presentation/SCRIPT-ORAL-10min.md) | texte à dire, diapo par diapo, et questions probables |
| Codes sources et scripts | [`scripts/`](../scripts/) et le fork [`juice-shop`](https://github.com/othmane1244/juice-shop/tree/audit/corrections) | dépôt git |

## Rapport (`rapport-ingenieur/`)

Rapport de projet au format ENSA : page de garde, chapitre théorique,
méthode, réalisation, conformité et décision, limites, bibliographie citée
dans le texte, annexes (registre des vulnérabilités, preuves, reproduction).

Compilation (MiKTeX ou TeX Live, avec `biber`) :

```powershell
cd livrables\rapport-ingenieur
latexmk -pdf main.tex
```

## Vidéo (`video/`)

Démonstration réelle : les deux versions de Juice Shop sont lancées en local,
puis on montre le scan Trivy avant / après, l'attaque `alg: none` (HTTP 200
puis 401), le contre-audit (4/9 puis 9/9), le blocage de la fusion en CI
(HTTP 405) et le plan Jit reproduit.

## Présentation (`presentation/`)

Présentation animée avec Manim Slides. Le fichier
[`AuditTrivyJit.html`](presentation/AuditTrivyJit.html) contient toutes les
vidéos : il suffit de l'ouvrir. Touches : **F** plein écran, **→** avancer,
**S** notes d'orateur. Le rendu, la palette et les commandes sont décrits dans
[`presentation/LISEZMOI.md`](presentation/LISEZMOI.md).
