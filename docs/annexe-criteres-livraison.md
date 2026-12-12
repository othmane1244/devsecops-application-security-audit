# Annexe — critères de livraison définis avant les scans

Cette annexe reproduit les critères de décision et les issues possibles tels
qu'ils figurent dans le **plan d'action interne de l'équipe**, afin que la
[décision de livraison](decision-livraison.md) soit vérifiable sans accès à ce
plan.

## Provenance

| Élément | Valeur |
|---|---|
| Document | « Plan de réalisation du projet — Audit des applications modernes à l'aide de Trivy et Jit » |
| Sous-titre | « AuditTrace \| Laboratoire reproductible et décision fondée sur des preuves » |
| Auteur | AIT KARROUM YOUSSEF |
| Version et date | Version 1.0 — 18 octobre 2026 |
| Sections citées | 04 (étape P0.5 et « Critères de décision à adopter »), 08 (« États à implémenter »), 06 (« Politique simple de priorité »), 10 (« Modèle de décision finale ») |
| Statut dans le dépôt | **Non publié.** Retiré du dépôt par le commit [`4c45651`](https://github.com/othmane1244/devsecops-application-security-audit/commit/4c45651) (« docs: remove the internal action plan (.docx) from the repository ») |

Le plan est un **document de conception**, antérieur à tout scan. Il porte sa
propre réserve : « Les expériences décrites restent à réaliser. Aucun résultat,
score de détection ou verdict favorable n'est présumé. » Les critères
ci-dessous ont donc bien été **fixés avant** de connaître les résultats, ce qui
est l'intérêt même de la démarche : ils n'ont pas pu être ajustés après coup
pour obtenir un verdict favorable.

> **Pourquoi cette annexe existe.** La décision de livraison s'appuyait sur un
> document absent du dépôt. Un lecteur extérieur — le jury — ne pouvait donc
> pas vérifier que les critères invoqués étaient réellement ceux prévus au
> départ. Les reproduire ici rend le raisonnement contrôlable de bout en bout.

## 1. L'étape P0.5 du plan

Texte du plan, section 04 (« P0 Cadrer et vérifier la faisabilité ») :

> **P0.5** Définir les critères de livraison avant les scans. Choisir les
> défauts bloquants et le traitement des exceptions. Documenter la règle de
> décision et son responsable.

## 2. Les quatre critères de décision

Tableau « Critères de décision à adopter », section 04 du plan :

| Critère | Condition attendue |
|---|---|
| **Validité de l'audit** | Tous les contrôles obligatoires sont terminés et rattachés à la bonne version |
| **Défauts bloquants** | Aucun défaut confirmé classé bloquant ne reste sans traitement autorisé |
| **Fonctionnement** | Le parcours de réservation vérifié fonctionne après modification |
| **Exceptions** | Chaque exception possède motif, responsable, périmètre et échéance |

**Une adaptation de périmètre à signaler.** Le critère « Fonctionnement »
mentionne un « parcours de réservation » : le plan prévoyait au départ de créer
une application fictive nommée *EventLab*. L'audit a finalement porté sur
**OWASP Juice Shop v20.3.0**, une application réelle et volontairement
vulnérable. Le critère a donc été appliqué au parcours fonctionnel équivalent
de Juice Shop (connexion, `whoami`, panier, envoi d'image) et à ses suites de
tests. Ce changement de cible est un écart assumé par rapport au plan, pas une
réinterprétation du critère : l'exigence « le parcours vérifié fonctionne après
modification » est inchangée.

## 3. Les quatre issues possibles

Section 08 du plan, « États à implémenter » :

| Issue | Définition exacte du plan |
|---|---|
| **Audit incomplet** | « preuve obligatoire absente ou contrôle invalide » |
| **Livraison bloquée** | « audit valide, mais critère bloquant insatisfait » |
| **Sous conditions** | « exigences ou exceptions autorisées à suivre » |
| **Critères satisfaits sur le périmètre** | « tous les critères obligatoires sont remplis » |

Le plan ajoute une obligation de transparence : « **Afficher la règle et les
raisons de chaque verdict.** »

Ces quatre issues sont **exclusives et ordonnées** : l'invalidité de l'audit
prime sur tout le reste, puisqu'un audit incomplet ne permet pas de conclure.
C'est la raison pour laquelle la validité est examinée en premier dans la
décision de livraison.

## 4. La règle de priorité des constats

Section 06 du plan, « Politique simple de priorité » :

> **P1** : action avant livraison pour un constat confirmé satisfaisant les
> critères bloquants.
> **P2** : correction planifiée et suivie pour un risque non bloquant.
> **Investigation** : informations insuffisantes, décision à suspendre si le
> critère concerné est obligatoire.
> Une sévérité élevée seule ne suffit pas à prouver l'exposition locale.

Cette dernière phrase est la règle qui justifie tout le travail de triage
manuel des 98 détections : le dossier distingue systématiquement **détecté** et
**exploitable**, et ne traite pas une gravité `CRITICAL` annoncée par Trivy
comme une preuve d'exposition. Les niveaux P1, P2 et P3 employés dans les
fiches [20](analysis/20-bilan-scan-initial.md) et
[21](analysis/21-synthese-des-risques.md) viennent de cette politique.

## 5. La règle sur les filtres

Le plan interdit explicitement un usage trompeur du filtrage :

> ne pas « utiliser un filtre supprimant les vulnérabilités sans correctif pour
> améliorer artificiellement le bilan »

Le traitement de cette règle, et la façon dont `--ignore-unfixed` est cantonné
à la politique de blocage de la CI sans jamais toucher les bilans, sont
expliqués dans la
[décision de livraison § 4](decision-livraison.md#le-filtre--sans-correctif--respecte-t-il-le-plan-).

## 6. Le point de passage G0 et le cas de Jit

Section 04 du plan :

> **Point de passage G0** — Passer à la réalisation lorsque la fiche de
> cadrage, les critères et la liste des fonctions Jit utilisables sont
> documentés. Si Jit est inaccessible, poursuivre le laboratoire local, mais
> noter P4 comme bloqué et demander une solution d'accès ou un ajustement au
> professeur. **Une imitation de Jit ne remplace pas le travail demandé.**

Cette clause est la raison pour laquelle la substitution de Jit a dû être
soumise au professeur plutôt que décidée par l'équipe, et pourquoi sa trace
écrite est demandée
([demande-validation-ecrite.md](jit/demande-validation-ecrite.md)) : sans
validation, P4 reste **bloqué** et l'issue applicable devient « audit
incomplet ».

## 7. Le modèle de décision finale

Section 10 du plan :

> Version examinée : ___ ; date : ___ ; validité de l'audit : ___ ; critères
> satisfaits : ___ ; critères insatisfaits : ___ ; constats bloquants ouverts :
> ___ ; exceptions et échéances : ___ ; limites : ___ ; recommandation : ___ ;
> références des preuves : ___ ; auteur et relecteur : ___.

Les champs « auteur et relecteur » sont les seuls du modèle qui ne sont pas
renseignés dans la décision de livraison actuelle.
**À FOURNIR PAR L'ÉQUIPE** : nommer l'auteur et le relecteur de la décision.

## 8. Correspondance avec la décision rendue

| Critère du plan | Issue retenue | Où c'est justifié |
|---|---|---|
| Validité de l'audit | Satisfait | [§ 1](decision-livraison.md#1-critères-définis-au-départ) — Trivy complet, P4 par substitution validée, protection de branche démontrée (T06) |
| Défauts bloquants | **Insatisfait** en exposition réelle, satisfait en cible d'entraînement | [§ 4](decision-livraison.md#4-risques-résiduels) |
| Fonctionnement | Satisfait | [contre-audit § 3](contre-audit.md#3-non-régression-fonctionnelle) — 417/417 et 545/545 |
| Exceptions | Satisfait | 28 exceptions datées dans `.trivyignore.yaml`, [contre-audit § 6–7](contre-audit.md#6-contrôle-ci--ne-bloquer-que-les-nouvelles-criticalhigh) |

**Verdict rendu**, selon les issues du plan :

- **Livraison bloquée** pour une exposition réelle ;
- **Sous conditions** pour une cible d'entraînement isolée.

Les deux issues sont employées avec la définition exacte du plan reproduite en
section 3.
