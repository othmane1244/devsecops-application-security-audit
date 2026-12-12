# Plan d’actions et clôture de l’audit

Ce document répond à l’**article 24 de la loi 05-20** (l’audité met en place
un plan d’actions pour appliquer les recommandations) et au modèle de rapport
du cours : vulnérabilités classées par **impact** et **difficulté
d’exploitation**, mesures classées par **criticité** et **complexité**. Il ne
crée aucun constat nouveau : chaque ligne reprend la
[décision de livraison](../decision-livraison.md#4-risques-résiduels), la
[synthèse des risques](../analysis/21-synthese-des-risques.md) ou le
[contre-audit](../contre-audit.md).

## 1. Matrice impact × difficulté d’exploitation

État après corrections, sur l’image `juice-shop-corrige:audit-lock`. Échelle
de cotation : [rapport d’audit § 4.3](../rapport-audit.md#43-échelle-de-cotation).

| Vulnérabilité | Impact | Difficulté d’exploitation | Criticité retenue |
|---|---|---|---|
| Injections SQL à la connexion et à la recherche | Élevé : lecture de la base, contournement de l’authentification | **Faible** : sans authentification | **Critique** |
| `eval` sur le profil utilisateur | Élevé : exécution de code côté serveur | Faible | **Critique** |
| Listage de `/encryptionkeys`, `/ftp`, `/support/logs` | Moyen à élevé : fuite de clés et de journaux | **Très faible** : simple requête GET | **Critique** |
| MarsDB 0.6.11, `$where` passé à `Function`, sans correctif | Élevé : injection de requête | Moyenne : dépend de l’état des défis | **Élevée** |
| `hbs` 4.3.1, champ `layout` de `POST /dataerasure` | Élevé si le modèle est contrôlé | Moyenne : authentifié, prérequis non démontrés | **Élevée** |
| `body-parser` 1.20.8, CVE-2026-111181 | Moyen : déni de service | Moyenne : sans authentification, plantage non reproduit | **Moyenne** (correctif disponible : à traiter en premier) |
| `decompress` 4.2.1, 2 CRITICAL sans correctif | Élevé selon l’avis | **Élevée** : aucune extraction observée | Moyenne |
| Jetons valables 6 h, sans révocation | Moyen : un jeton volé reste utilisable | Élevée : il faut d’abord voler le jeton | Faible |
| ~~F-001, F-002, F-003 (JWT)~~ | ~~Élevé : usurpation de tout compte~~ | ~~Faible~~ | **Corrigés et vérifiés** (HTTP 200 → 401) |

Les quatre premières lignes sont des **défis volontaires** de Juice Shop :
elles fondent le verdict « non livrable en exposition réelle » et ne sont pas
corrigées, puisque l’application doit rester une cible d’entraînement.

## 2. Mesures déjà réalisées

| Mesure | Constat | Vérification |
|---|---|---|
| `express-jwt` 8.5.1, `jsonwebtoken` 9.0.3, `jws` 4.0.1, RS256 seul | F-001 | Jetons forgés : 200 → 401 |
| Clé de signature fournie à l’exécution ou éphémère | F-002 | Jeton forgé avec l’ancienne clé : 401 |
| Expiration `exp − iat = 6 h` | F-003 | Jeton expiré : 401 |
| `file-type` 21.3.4 | CVE-2026-31808 | Absente du scan, envoi d’image inchangé |
| `HEALTHCHECK`, image de base épinglée par digest | DS-0026, DS-0001 | Conteneur `healthy` |
| CI Trivy bloquante et protection de branche | Régressions | Fusion refusée (T06, HTTP 405) |

Preuves : [contre-audit § 2](../contre-audit.md#2-corrections-vérifiées),
[démonstration du blocage](../demonstration-blocage.md).

## 3. Actions à mener

Complexité : **faible** = moins d’une heure, sans risque de régression ;
**moyenne** = modification de code avec tests ; **élevée** = remplacement
d’un composant ou changement d’architecture.

| # | Action | Criticité | Complexité | Responsable | Échéance | Statut |
|---|---|---|---|---|---|---|
| A1 | Mettre à jour `body-parser` vers 1.20.9, puis rejouer Trivy et les tests | Moyenne | Faible | Équipe | 31 décembre 2026 | À faire |
| A2 | Revoir les 28 exceptions de `.trivyignore.yaml` (motif, responsable, échéance) | Élevée | Faible | Responsable de l’audit | 31 décembre 2026 | À faire |
| A3 | Nommer le responsable de l’audit dans le dépôt | Moyenne | Faible | Équipe | Avant la soutenance | À faire |
| A4 | Joindre la trace écrite de la validation de la substitution de Jit | Moyenne | Faible | Équipe | Avant la soutenance | Courriel préparé ([brouillon](../jit/demande-validation-ecrite.md)) |
| A5 | Signer la charte d’éthique | Faible | Faible | Chaque auditeur | Avant la soutenance | À faire ([charte](note-de-cadrage.md#8-charte-déthique-des-auditeurs)) |
| A6 | Fournir `JWT_PRIVATE_KEY_FILE` dans tout déploiement à plusieurs instances | Moyenne | Faible | Exploitant | Au déploiement | Documenté |
| A7 | Ajouter une expiration sur inactivité et une révocation des jetons (ASVS V3.3.2) | Moyenne | Moyenne | Équipe | Si exposition réelle | Non planifié |
| A8 | Auditer la journalisation (OWASP A09, loi 05-20 art. 26) | Moyenne | Moyenne | Équipe | Audit de suivi | Hors périmètre actuel |
| A9 | Requêtes paramétrées, suppression d’`eval`, validation de `res.sendFile` et de la redirection, suppression des listages | Critique | Moyenne | — | Si exposition réelle | **Sans objet** pour une cible d’entraînement |
| A10 | Remplacer MarsDB | Élevée | Élevée | — | Si exposition réelle | **Sans objet** pour une cible d’entraînement |

A9 et A10 reviennent à cesser d’être Juice Shop : c’est pourquoi le verdict
« non livrable en exposition réelle » est structurel
([décision § 6](../decision-livraison.md#6-conditions)).

## 4. Audit de suivi

Le décret 2-21-406 (art. 28) impose un audit d’un même domaine au moins tous
les 3 ans. Pour ce projet, un audit de suivi est recommandé **après A1 et
A2**. Il comprendrait :

1. Un rescan Trivy de l’image corrigée avec une base à jour, comparé à
   [`trivy-image-corrige.json`](../../reports/trivy-image-corrige.json).
2. La vérification de A1, A2 et A6.
3. L’examen de la journalisation (A8).
4. Le rejeu de `scripts/contre-audit-jwt.mjs` pour s’assurer que F-001 à
   F-003 ne sont pas revenus.

## 5. Clôture

### Procès-verbal de clôture (à remplir après la soutenance)

| Élément | Valeur |
|---|---|
| Date de la réunion de clôture | |
| Participants | Commanditaire ; OTHMANE ALIOUALI ; AIT KARROUM YOUSSEF |
| Rapport remis | Dépôt `othmane1244/devsecops-application-security-audit`, commit : |
| Constats présentés | F-001, F-002, F-003 ; risques résiduels de la matrice § 1 |
| Réserves | Substitution de Jit (fonctions propres à la plateforme non reproduites) ; tests d’intrusion limités au JWT ; journalisation non examinée |
| Conformité du rapport attestée par le commanditaire | Oui / Non |
| Traces détruites | Clés de test du contre-audit (supprimées après usage) ; conteneurs de test |
| Date de l’audit de suivi | |

### Conservation

Le rapport et ses annexes sont conservés dans ce dépôt git au moins
**3 ans** (décret, art. 33). Les sorties brutes des contrôles de secrets ne
sont pas versionnées et ne doivent pas être conservées hors de ce cadre.
