# Demande de confirmation écrite — substitution de Jit

> **Ce document est un brouillon.** Il n'a pas été envoyé. Il est rédigé pour
> être relu, corrigé puis envoyé **par l'équipe elle-même**. Aucun élément de
> ce dossier ne doit présenter cette demande comme une réponse obtenue.

## Pourquoi cette demande

La validation de la substitution de Jit par la reproduction open source de
son plan a été **communiquée oralement** le 6 novembre 2026. Elle est citée
à trois endroits du dossier :

| Document | Mention |
|---|---|
| [`acces-bloque.md`](acces-bloque.md) | « substitution validée par le professeur le 6 novembre 2026 […] sa trace écrite est à joindre au dossier » |
| [`../decision-livraison.md`](../decision-livraison.md) § 1 | Critère « Validité de l'audit » : P4 « réalisé par substitution validée » |
| [`../decision-livraison.md`](../decision-livraison.md) § 6 | « Pour lever la réserve de validité » : point 1 marqué fait |

Cette validation porte le critère de **validité de l'audit** : sans elle, la
tâche P4 (« Intégrer Jit ») retombe au statut **bloqué**, et le plan d'action
interne prévoit alors l'issue « audit incomplet ». Une trace écrite est donc
nécessaire pour que le critère soit **vérifiable par un tiers**, et pas
seulement affirmé par l'équipe.

C'est aussi ce que demande la gouvernance appliquée au reste du dossier :
chaque décision y porte un motif, un responsable et une date. La validation
du 6 novembre est aujourd'hui la seule qui n'ait pas de preuve consultable.

## Brouillon de courriel

> **À** : *(adresse du professeur — À FOURNIR PAR L'ÉQUIPE)*
> **Copie** : Othmane Aliouali, Youssef Ait Karroum
> **Objet** : Confirmation écrite — substitution de Jit par une reproduction open source (projet d'audit Trivy / Jit)

Bonjour Monsieur *(nom — À FOURNIR PAR L'ÉQUIPE)*,

Dans le cadre du projet « Audit des applications modernes à l'aide de Trivy
et Jit » du module Compliance et Gouvernance, nous vous avions signalé que la
plateforme Jit était inaccessible et vous avions demandé un ajustement.

Lors de notre échange du **6 novembre 2026**, vous avez accepté que les
contrôles du plan « Minimal Viable Security » de Jit soient **reproduits avec
les outils open source que Jit orchestrait** (Semgrep, OSV-Scanner, Gitleaks,
KICS et Trivy), en remplacement de l'utilisation de la plateforme elle-même.

Cet échange ayant eu lieu à l'oral, nous souhaitons en conserver une trace
écrite dans le dossier d'audit, car cette validation conditionne notre
critère de validité de l'audit. **Pourriez-vous confirmer par retour de
courriel** que vous validez bien cette substitution ?

Pour mémoire, voici ce que la substitution couvre et ne couvre pas :

- **Couvert** : les cinq contrôles du plan (analyse statique, analyse des
  dépendances, recherche de secrets, analyse de l'infrastructure as code,
  analyse du Dockerfile), exécutés en intégration continue sur notre fork.
- **Non couvert** : les fonctions propres à la plateforme Jit (backlog
  centralisé, déduplication et priorisation des constats entre outils,
  graphe de contexte, pull requests de remédiation, contrôles de posture
  GitHub).

Nous présentons systématiquement ces résultats comme ceux des outils open
source, **jamais comme des résultats Jit**.

Nous restons à votre disposition pour toute précision, et vous remercions par
avance.

Cordialement,

Youssef Ait Karroum et Othmane Aliouali
*(cycle ingénieur IA & Cybersécurité — ENSA Béni Mellal)*

---

## Pièces à joindre au courriel

| Pièce | Rôle |
|---|---|
| [`acces-bloque.md`](acces-bloque.md) | Constat d'indisponibilité, mesures datées des 4–5 novembre et du 11 décembre 2026 |
| [`reports/jit-disponibilite/`](../../reports/jit-disponibilite/) | Mesures brutes horodatées, produites par [`scripts/check-jit.ps1`](../../scripts/check-jit.ps1) |
| [`comparaison-trivy-plan-jit.md`](comparaison-trivy-plan-jit.md) | Ce que la reproduction a effectivement mesuré, et ses limites |

## Après réception de la réponse

1. Enregistrer la réponse dans `docs/jit/` (export PDF ou texte du courriel,
   en retirant toute information personnelle non nécessaire).
2. Remplacer, dans [`acces-bloque.md`](acces-bloque.md) et
   [`../decision-livraison.md`](../decision-livraison.md), la mention
   « trace écrite à joindre » par le lien vers cette pièce.
3. Si la réponse **ne confirme pas** la substitution : repasser P4 au statut
   **bloqué** dans la décision de livraison, et appliquer l'issue « audit
   incomplet » prévue par le plan, au lieu de maintenir le verdict actuel.

Le point 3 est à traiter sérieusement : le dossier doit rester exact même si
la réponse est défavorable.
