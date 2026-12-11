# Note de cadrage de l’audit (ISO 19011)

> **Document reconstitué a posteriori**, le 11 décembre 2026, à partir du plan
> de réalisation du 18 octobre 2026 ([annexe](../annexe-criteres-livraison.md))
> et des dates du dépôt. Il donne à l’audit la forme attendue par ISO 19011 et
> le décret 2-21-406 (art. 29). Il n’ajoute **aucun fait nouveau** : chaque
> ligne renvoie à une preuve existante.

## 1. Rôles (terminologie ISO 19011)

| Rôle | Dans ce projet |
|---|---|
| Commanditaire | Le professeur du module *Compliance et Gouvernance*, qui a fixé le sujet « Audit des applications modernes à l’aide de Trivy et Jit » |
| Prestataire d’audit | Le binôme : Othmane Aliouali, Youssef Ait Karroum |
| Responsable de mission | **À FOURNIR PAR L’ÉQUIPE** (le « responsable de l’audit » cité au [contre-audit](../contre-audit.md)) |
| Audité | OWASP Juice Shop `v20.3.0` (image `bkimminich/juice-shop`, figée par digest) et le fork [`othmane1244/juice-shop`](https://github.com/othmane1244/juice-shop) |
| Expert | Aucun |

## 2. Type et mode d’audit

- **Type** : audit **interne (1re partie)**. L’équipe audite un fork qu’elle
  contrôle, puis le corrige. Cela limite l’indépendance (voir § 5).
- **Mode** : **boîte blanche**. Les auditeurs ont accès au code source, à
  l’image, au lockfile, aux workflows et aux droits d’administration du fork.
- **Domaines de l’annexe 2 du décret** : configuration (3), code source (4),
  test d’intrusion limité aux attaques JWT (5). Voir le
  [cadre réglementaire § 2](../cadre-reglementaire.md#2-décret-2-21-406).

## 3. Objectifs

1. Vérifier les résultats de Trivy et des contrôles du plan Jit sur une
   application moderne conteneurisée.
2. Séparer les détections des défauts réellement atteignables.
3. Corriger les défauts retenus et vérifier les corrections par un
   contre-audit.
4. Rendre une **décision de livraison** argumentée (loi 05-20, art. 4 :
   audit avant mise en exploitation).

## 4. Périmètre

| Inclus | Exclu |
|---|---|
| Image `v20.3.0` linux/amd64 : paquets npm et Debian, secrets, configurations | Infrastructure d’hébergement réelle, réseau, poste de travail |
| Dépôt du fork : sources, lockfile, Dockerfile, IaC, workflows GitHub | Tests d’intrusion complets (OWASP WSTG) |
| Authentification JWT (constats F-001 à F-003) | Organisation, sécurité physique, continuité, journalisation |
| CI Trivy et protection de branche | Plateforme Jit elle-même, inaccessible ([constat](../jit/acces-bloque.md)) |

Environnement : instances **locales** (`127.0.0.1`), données fictives. Aucun
système tiers n’a été testé (loi 07-03).

## 5. Critères, preuves, constats, conclusions

Enchaînement ISO 19011 : **critères → preuves → constats → conclusions**.

| Étape | Où la trouver |
|---|---|
| **Critères d’audit** | Les quatre critères de livraison fixés **avant** les scans ([annexe](../annexe-criteres-livraison.md)) ; les référentiels de la [matrice de conformité](../conformite.md) et du [cadre réglementaire](../cadre-reglementaire.md) |
| **Preuves d’audit** | Rapports Trivy, SBOM, SARIF, résultats des attaques JWT, runs CI : [index des preuves](../../README.md#index-des-preuves) |
| **Constats d’audit** | [F-001](../findings/F-001-jwt-algorithm-confusion.md), [F-002](../findings/F-002-cle-privee-jwt-codee-en-dur.md), [F-003](../findings/F-003-jetons-sans-expiration.md) ; risques résiduels de la [synthèse](../analysis/21-synthese-des-risques.md) |
| **Conclusions d’audit** | [Décision de livraison](../decision-livraison.md) : non livrable en exposition réelle ; acceptable comme cible d’entraînement isolée |

### Les 7 principes de l’audit

| Principe | Application | Limite |
|---|---|---|
| Déontologie (intégrité) | Charte du § 8 | Charte rédigée a posteriori |
| Restitution impartiale | Limites déclarées partout : « une détection ne prouve pas l’exploitabilité », « ce ne sont pas des résultats Jit » | — |
| Conscience professionnelle | Triage manuel des 98 détections, vérification de l’usage réel du code | — |
| Confidentialité | Secrets expurgés dans les rapports versionnés, sorties brutes hors dépôt | — |
| Indépendance | Faible : l’équipe audite et corrige son propre fork | Pour un audit réel, la vérification des corrections devrait être faite par une autre équipe |
| Approche fondée sur la preuve | Images et outils figés par digest, scripts rejouables, avant/après à périmètre constant | — |
| Approche par les risques | Priorité selon l’atteignabilité, pas selon la seule sévérité Trivy ([synthèse](../analysis/21-synthese-des-risques.md)) | — |

## 6. Déroulement selon les six phases

| Phase | Ce qui a été fait | Date | Preuve |
|---|---|---|---|
| 1. Contrat d’audit | Sujet fixé par le commanditaire ; cette note en tient lieu | — | Ce document |
| 2. Préparation | Plan de réalisation, critères de livraison, périmètre | 18 octobre 2026 | [annexe](../annexe-criteres-livraison.md) |
| 3. Exécution | Scan initial, triage, constats, corrections, contre-audit, plan Jit reproduit, démonstration du blocage | 20 octobre – 6 novembre 2026 | [bilan](../analysis/20-bilan-scan-initial.md), [contre-audit](../contre-audit.md), [démonstration](../demonstration-blocage.md) |
| 4. Restitution | Présentation orale des constats et des vulnérabilités critiques au commanditaire | Soutenance | [synthèse pour la direction](synthese-direction.md) |
| 5. Rapport | Le dépôt, lu dans l’ordre du README | 6 novembre 2026, complété le 11 décembre 2026 | [README](../../README.md) |
| 6. Clôture | Plan d’actions, procès-verbal de clôture, audit de suivi | Après la soutenance | [plan d’actions](plan-actions.md) |

Article 31 du décret (information immédiate d’une faille présentant un risque
imminent) : sans objet ici, car les failles de Juice Shop sont publiques. Dans
un audit réel, F-002 aurait été signalée au commanditaire dès sa découverte.

## 7. Confidentialité et conservation

- **Secret professionnel et confidentialité du rapport** (loi 05-20,
  art. 21-22) : les valeurs de secrets et de clés ne sont jamais versionnées.
  Juice Shop étant public, les constats eux-mêmes peuvent être publiés.
- **Conservation** (décret, art. 33) : le dépôt git, avec son historique,
  conserve le rapport et ses annexes. Il doit rester accessible **au moins
  3 ans**, soit jusqu’au **6 novembre 2029** au minimum.
- **Destruction des traces** (décret, art. 32) : les clés de test générées
  pendant le contre-audit ont été supprimées après usage
  ([contre-audit § 2](../contre-audit.md#2-corrections-vérifiées)).

## 8. Charte d’éthique des auditeurs

Les auditeurs s’engagent à :

1. **Loyauté et impartialité** : rendre compte des constats tels qu’ils sont,
   y compris ceux qui ne vont pas dans le sens du verdict attendu.
2. **Discrétion** : ne divulguer aucune clé ni aucun secret découvert.
3. **Périmètre** : ne tester que les instances locales et le fork de
   l’équipe ; aucun système tiers.
4. **Outils validés** : n’utiliser que des outils identifiés, figés par
   version ou digest, et cités dans le rapport.
5. **Preuve** : n’affirmer aucun constat sans preuve vérifiable ; signaler
   toute limite.
6. **Non-dégradation** : rendre l’environnement dans un état non dégradé
   (conteneurs de test supprimés, clés détruites).

| Auditeur | Date | Signature |
|---|---|---|
| Othmane Aliouali | | **À SIGNER** |
| Youssef Ait Karroum | | **À SIGNER** |
