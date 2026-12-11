# Synthèse pour la direction

Une page, sans jargon technique. Le détail est dans la
[décision de livraison](../decision-livraison.md).

## Contexte et périmètre

Nous avons audité **OWASP Juice Shop**, une boutique en ligne de
démonstration, avant une éventuelle mise en service. L’audit porte sur
l’application et ses composants : les bibliothèques qu’elle utilise, son
code, sa configuration et sa chaîne de livraison. Il ne porte ni sur
l’organisation, ni sur l’infrastructure d’hébergement.

## Ce que nous avons trouvé

- **Environ 100 alertes** sur des composants vulnérables. Après vérification
  une à une, la plupart ne sont pas exploitables dans cette application.
- **Trois failles graves sur la connexion des utilisateurs**, démontrées :
  n’importe qui pouvait se faire passer pour n’importe quel client, y compris
  un administrateur. **Elles sont corrigées**, et la correction est vérifiée.
- **Des failles volontaires** : Juice Shop est conçue pour servir de terrain
  d’entraînement. Elle contient des failles qu’on ne peut pas supprimer sans
  changer d’application, par exemple la possibilité de lire toute la base de
  clients sans compte.

## Notre appréciation

| Usage envisagé | Décision |
|---|---|
| Mise en service réelle (Internet, vrais clients) | **Refusée.** Les données des clients seraient exposées, en contradiction avec la loi 09-08 sur les données personnelles. |
| Terrain d’entraînement isolé, sans données réelles | **Acceptée sous conditions** : exécution isolée, revue des exceptions avant le 31 décembre 2026. |

## Ce qui protège désormais l’application

Chaque modification du code est contrôlée automatiquement. Si elle
réintroduit une faille connue, elle est **refusée**. Nous l’avons vérifié en
conditions réelles.

## Prochaines étapes

Le [plan d’actions](plan-actions.md) liste dix actions, avec responsable et
échéance. Les deux plus urgentes demandent moins d’une heure chacune : une
mise à jour de composant et la revue des exceptions, avant le
31 décembre 2026.

## Gouvernance, conformité, audit

Le projet suit le cycle d’amélioration continue **PDCA** :

| Étape | Dans ce projet |
|---|---|
| **Plan** (cadrer) | Critères de décision fixés avant les scans ; [note de cadrage](note-de-cadrage.md) |
| **Do** (mettre en œuvre) | Corrections dans le fork, contrôle automatique dans la chaîne de livraison |
| **Check** (auditer) | Scans, contre-audit, démonstration du blocage |
| **Act** (améliorer) | [Plan d’actions](plan-actions.md), revue des exceptions, audit de suivi |

> Gouverner pour orienter, se conformer pour respecter, auditer pour
> démontrer et améliorer.
