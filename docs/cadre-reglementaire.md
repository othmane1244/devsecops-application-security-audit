# Cadre réglementaire marocain et référentiels d’audit

Ce document situe l’audit dans le cadre étudié au module *Compliance et
Gouvernance* : **loi 05-20**, **décret 2-21-406**, **DNSSI 2023**,
**loi 09-08** et **ISO 19011**. Il complète la
[matrice de conformité](conformite.md), qui rattache les constats aux
référentiels techniques (CWE, OWASP, ASVS, ISO 27001, NIST SSDF).

## Ce que ce document ne prétend pas

- **Juice Shop n’est pas un SI sensible d’une IIV**, et l’équipe n’est pas un
  prestataire d’audit qualifié (PASSI) par la DGSSI. Cet audit n’est donc pas
  un audit réglementaire au sens de l’article 20 de la loi 05-20.
- Le cadre ci-dessous est utilisé **comme référentiel de bonnes pratiques
  d’auditeur** : il indique ce qu’un audit réel de la même application
  devrait respecter, et montre ce que le projet couvre déjà.
- Les articles cités le sont d’après le support de cours ; ils ne remplacent
  pas le texte publié au Bulletin officiel.

## 1. Loi 05-20 relative à la cybersécurité

| Article | Exigence | Application dans ce projet |
|---|---|---|
| **4** | Auditer tout SI offrant des services numériques **avant sa mise en exploitation** ; audits réguliers | C’est l’objet même de la [décision de livraison](decision-livraison.md) : un audit avant mise en service, avec un verdict « livraison bloquée » pour l’exposition réelle. La CI Trivy bloquante rend l’audit **régulier** à chaque modification. |
| **5** | Classification des actifs et des SI (confidentialité, intégrité, disponibilité) | Classification proposée en section 2 ci-dessous. |
| **21** | Secret professionnel des auditeurs, pendant et après la mission | Les secrets découverts sont expurgés dans les rapports versionnés ; les sorties brutes restent hors du dépôt ([secrets](secrets/rapport-partageable.md)). |
| **22** | Confidentialité du rapport | Voir la [note de cadrage § 7](audit/note-de-cadrage.md#7-confidentialité-et-conservation). Juice Shop étant public, la confidentialité porte ici sur les secrets et les clés, pas sur les constats. |
| **24** | L’audité met en place un **plan d’actions** pour appliquer les recommandations | [Plan d’actions](audit/plan-actions.md) : action, responsable, échéance, criticité, complexité. |
| **26** | Conservation des journaux et données de connexion **1 an** (opérateurs) | **Non couvert** : la journalisation de Juice Shop n’a pas été examinée (OWASP A09 hors périmètre, voir [conformité § 5](conformite.md#5-couverture-par-référentiel)). |

## 2. Décret 2-21-406

| Article | Exigence | Application dans ce projet |
|---|---|---|
| **10-12** | Classification des SI selon l’impact (très grave, grave, modéré, limité) : classes A à D ; A et B sont des SI sensibles | **Hypothèse de classification.** En laboratoire isolé, sans données réelles : impact **limité**, **classe D**. Exposé avec de vraies données clients (comptes, adresses, cartes de paiement) : une fuite aurait un impact au moins **grave**, ce qui ferait de l’application un SI sensible (**classe B**), soumis à homologation avant exploitation (art. 19 de la loi). |
| **13** | Classification des données | Données de Juice Shop : comptes et adresses des utilisateurs, cartes de paiement, clés de signature. En production, les clés relèveraient au minimum de « Confidentiel ». |
| **28** | Audit d’un même domaine au moins **tous les 3 ans** | Audit de suivi proposé au [plan d’actions § 4](audit/plan-actions.md#4-audit-de-suivi). |
| **29** | Audit fondé sur un contrat, démarrage après une réunion | Remplacé, dans un cadre pédagogique, par la [note de cadrage](audit/note-de-cadrage.md). |
| **31** | Information **immédiate** de toute faille présentant un risque imminent | Sans objet en laboratoire : la faille la plus grave, la clé privée JWT codée en dur (F-002), est déjà publique dans le projet amont. Dans un audit réel, elle relèverait de cet article et serait signalée au commanditaire **sans attendre le rapport**. Voir la [note de cadrage § 6](audit/note-de-cadrage.md#6-déroulement-selon-les-six-phases). |
| **32** | Rapport final avec tous les supports ; réunion de clôture ; le prestataire ne garde aucune copie | [Plan d’actions § 5](audit/plan-actions.md#5-clôture). |
| **33** | L’entité conserve le rapport **au moins 3 ans** | Le dépôt git versionné sert d’archive ; voir la [note de cadrage § 7](audit/note-de-cadrage.md#7-confidentialité-et-conservation). |
| **Annexe 2** | Six domaines d’audit | Couverts : **3. Configuration** (Dockerfile, IaC, mauvaises configurations), **4. Code source** (Semgrep, fiches 01 à 22, F-001 à F-003). Couvert en partie : **5. Tests d’intrusion**, limité aux attaques JWT du contre-audit. Non couverts : **1. Organisationnel et physique**, **2. Architecture**, **6. Systèmes industriels** (sans objet). |

## 3. DNSSI 2023

Correspondance entre les règles de la DNSSI (codes `DOMAINE-SOUS-THEME-REGLE`)
et le travail réalisé.

| Domaine DNSSI | Règles concernées | Couverture dans ce projet |
|---|---|---|
| **5. Contrôle d’accès** | ACC-SYS/APP (accès aux applications) | F-001 (jetons forgés acceptés) et F-003 (jetons sans expiration) sont des défauts de contrôle d’accès applicatif, corrigés et vérifiés. |
| **6. Cryptographie** | CRYPTO-MES-GESTCLE (génération, stockage, renouvellement, révocation des clés) | F-002 : la clé privée était codée en dur dans le code public. Elle est désormais fournie à l’exécution. La **révocation** n’est pas traitée (jetons valables 6 h). |
| **8. Sécurité liée à l’exploitation** | EXP-VULN (vulnérabilités et correctifs), EXP-SYS (durcissement) | Scans Trivy, triage des 98 détections, correctifs appliqués, exceptions datées. Durcissement de l’image : `HEALTHCHECK`, image de base épinglée par digest. |
| **8.** (suite) | SURV (journalisation) | **Non couvert.** |
| **10. Acquisition, développement et maintenance** | DEV-EXIG (sécurité dans les projets), DEV-PROC (tests de sécurité, contrôle des changements) | L’exemple de la DNSSI, « analyse SAST et test d’intrusion avant toute mise en production », décrit ce projet : Semgrep, attaques JWT, CI bloquante, protection de branche démontrée (T06). |
| **11. Relations avec les fournisseurs** | FOURNIS-REL-RISQ (risques fournisseurs), FOURNIS-GEST-SURVEIL (surveillance) | Les dépendances npm et Debian sont des composants fournis par des tiers. Le SBOM CycloneDX les inventorie ; MarsDB, dont le dépôt est archivé et qui n’a aucun correctif, est un **risque fournisseur** typique. |
| **12. Gestion des incidents** | INCID-GEST-* | **Non couvert.** |
| **14. Conformité** | CONF-REVU-SSI (vérification de la conformité par audit), CONF-OBLIG-PERSO (loi 09-08) | Cet audit est une application de CONF-REVU-SSI. Pour la loi 09-08, voir la section 4. |

Domaines non abordés, car hors du périmètre d’un audit applicatif : 1 à 4, 7,
9 et 13.

## 4. Loi 09-08 (données personnelles)

Juice Shop traite des données personnelles : adresses e-mail, adresses
postales, cartes de paiement. En exposition réelle, les constats de l’audit
auraient des conséquences au titre de la loi 09-08, contrôlée par la
**CNDP** :

- les injections SQL non authentifiées permettent d’extraire la table des
  utilisateurs ;
- F-001 et F-002 permettaient de se faire passer pour n’importe quel
  utilisateur.

C’est un argument supplémentaire pour le verdict **non livrable en
exposition réelle**. En laboratoire, toutes les données sont fictives.

## 5. Loi 07-03 (atteintes aux systèmes de traitement automatisé des données)

Toutes les attaques (jetons forgés, scans) ont été menées **sur des instances
locales de l’équipe** (`127.0.0.1`) et sur le fork de l’équipe. Aucun système
tiers n’a été testé. C’est la condition qui distingue un test autorisé d’un
accès frauduleux au sens de la loi 07-03.

## 6. Référentiel de vérification de la DGSSI

Le référentiel de vérification de la sécurité des applications recommandé par
la DGSSI repose sur **OWASP ASVS 5.0.0**. La [matrice de conformité](conformite.md)
utilise **ASVS 4.0.3** et l’**OWASP Top 10 2021**, choix expliqué dans sa
section 7. Pour un audit réglementaire au Maroc, il faudrait refaire ce
rattachement avec ASVS 5.0.0, au **niveau 2**, celui des applications qui
traitent des données sensibles.
