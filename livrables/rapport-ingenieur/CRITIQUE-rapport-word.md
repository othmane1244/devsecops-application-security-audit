# Critique du rapport Word (`livrables/rapport/Rapport_Audit_JuiceShop.pdf`)

Relecture critique de la version de 28 pages, faite avant d'écrire la
version LaTeX de ce dossier. Les défauts sont classés du plus grave au moins
grave. La dernière colonne indique ce que la version LaTeX fait à la place.

## 1. Erreurs et incohérences de fond

| # | Défaut | Où | Correction dans la version LaTeX |
|---|---|---|---|
| 1 | **L'entonnoir « 98 → 84 → 3 » est trompeur.** La figure laisse croire que les 3 constats sont un sous-ensemble des 84 avis. Or F-002 vient du scan de *secrets* et F-003 de la lecture du code de `jsonwebtoken`. Le texte le corrige après coup, mais la figure, elle, reste fausse. | § 3.2, figure D05 | Figure redessinée (98 → 87 → 84 → 3), suivie d'une section qui explique l'origine de chaque constat. |
| 2 | **Priorité de F-003 incohérente avec le dépôt.** La fiche `docs/findings/F-003` dit « Priorité proposée : P2 », le rapport dit criticité « Élevée », ce qui donne P1 selon sa propre règle. | Annexe A, fiche F-003 | Criticité « Élevée » conservée et justifiée ; le niveau de preuve plus faible de F-003 est dit explicitement (chapitre 6). **La fiche du dépôt reste à aligner.** |
| 3 | **La fiche F-002 du dépôt contredit le rapport.** Elle dit « aucune requête ni jeton forgé n'a été envoyé », alors que le contre-audit a bien envoyé un jeton RS256 forgé (HTTP 200). La fiche date d'avant le contre-audit et n'a pas été mise à jour. | `docs/findings/F-002` | Le rapport LaTeX s'appuie sur le contre-audit. **La fiche du dépôt reste à corriger.** |
| 4 | **Plan d'actions trop long et en partie hors sujet.** A3 (désigner un responsable), A4 (joindre un courriel), A5 (signer une charte) sont des tâches internes à l'équipe, pas des recommandations d'audit adressées à l'audité. | § 4.4 | Plan réduit à 6 actions qui portent sur l'application et la CI. |
| 5 | **Formulation trompeuse sur l'ancienneté des documents.** La note de cadrage et la lettre de mission ont été reconstituées le 11 décembre, mais le calendrier les place sans le dire comme une étape de la mission. | § 2.1, § 2.2 | Le sujet est présenté comme tenant lieu de lettre de mission, sans prétendre à un document d'époque. |
| 6 | **Numérotation des actions différente du dépôt.** A1/A2 n'ont pas le même sens dans le rapport Word et dans `docs/audit/plan-actions.md`. | § 4.4 | Le rapport LaTeX a son propre plan, cohérent en interne ; le dépôt reste à aligner si on veut un seul plan. |

## 2. Défauts de genre : un rapport d'étudiant déguisé en rapport de cabinet

| # | Défaut | Correction dans la version LaTeX |
|---|---|---|
| 7 | « Synthèse pour la direction » et « Actions attendues de la direction » adressées à une direction qui n'existe pas. Pour un jury, cela sonne faux. | Remplacé par un **Résumé** et un **Abstract** avec mots-clés, comme dans un rapport d'ingénieur. |
| 8 | Tableaux de signatures vides et case « ☐ Accepter » : formulaire de cabinet, inhabituel dans un rapport de projet. | Supprimés ; la question de l'acceptation du risque est traitée dans le texte (chapitre 5). |
| 9 | Pas de remerciements, de résumé, de liste des figures ni de liste des tableaux, pourtant attendus dans un rapport ENSA. | Ajoutés. |
| 10 | Pas de bibliographie : les sources sont une liste de puces en fin d'annexe, sans renvoi dans le texte. | Bibliographie biblatex de 20 références, citées dans le texte (`\cite`). |
| 11 | Pas de planning ni d'organisation du binôme, alors que le dépôt est individuel et que le jury voudra savoir comment vous avez travaillé. | Diagramme de Gantt aux dates réelles de l'historique git ; section sur le travail en binôme (branches, PR). |
| 12 | Ton de consultant : titres-slogans, beaucoup de gras, encadrés « alerte » répétés. | Texte rédigé à la première personne du pluriel (« nous »), gras rare, encadrés limités à trois. |

## 3. Défauts de forme

| # | Défaut | Correction dans la version LaTeX |
|---|---|---|
| 13 | Les figures sont des captures recadrées des diapositives : typographie de diapo, texte trop petit, résolution limitée, style différent du reste. | Toutes les figures sont dessinées en TikZ / pgfplots, vectorielles, dans la même police que le texte. |
| 14 | Aucun extrait de code réel : on parle de `lib/insecurity.ts` sans le montrer. | Listings du code vulnérable, du code corrigé, du script d'attaque et du workflow CI (clé privée masquée). |
| 15 | La partie théorique n'explique pas *pourquoi* HS256 + clé publique fonctionne, ni comment se calcule un score CVSS. | Explication de la confusion d'algorithme et formules CVSS 3.1. |
| 16 | Redites : les trois constats sont présentés quatre fois (synthèse, § 3.3, § 4.1, annexe A). | Une présentation dans le chapitre 4, un registre en annexe. |
| 17 | La table des matières dépend d'une mise à jour manuelle dans Word (`exporter_pdf.ps1`). | Table des matières, listes et renvois générés par LaTeX. |
| 18 | Longues URL et empreintes en police à chasse fixe qui débordent ou se coupent mal dans les tableaux. | Empreintes abrégées dans le rapport, complètes dans le README. |

## 4. Ce que le rapport Word faisait bien (repris tel quel)

- La séparation détecter / prouver / corriger / décider.
- La comparaison avant / après à base Trivy identique.
- La démonstration réelle du blocage (HTTP 405), expliquée.
- La distinction cible pédagogique / production pour l'acceptation du risque.
- Les réserves sur ISO 27001 (sources secondaires) et la nature des rattachements ASVS.
- Les limites déclarées : audit interne, Jit substitué, CI contournable par le propriétaire.
