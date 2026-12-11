# Rapport d’audit de sécurité applicative — OWASP Juice Shop v20.3.0

| | |
|---|---|
| **Référence** | RAP-AUDIT-JS-2026-01 |
| **Version** | 1.0 — 11 décembre 2026 |
| **Classification** | Diffusion restreinte (décret 2-21-406, art. 13). L’application auditée est publique ; la restriction porte sur le dossier d’audit. Aucune valeur de secret ni de clé n’y figure. |
| **Commanditaire** | Professeur du module *Compliance et Gouvernance*, S5 IACS, ENSA Béni Mellal |
| **Prestataire** | Binôme d’audit : OTHMANE ALIOUALI & AIT KARROUM YOUSSEF |
| **Audité** | OWASP Juice Shop `v20.3.0`, image `bkimminich/juice-shop@sha256:cea5a4af…bf27`, et le fork [`othmane1244/juice-shop`](https://github.com/othmane1244/juice-shop) |
| **Période d’audit** | 18 octobre – 6 novembre 2026 ; compléments documentaires jusqu’au 11 décembre 2026 |
| **Type et mode** | Audit interne (1re partie), boîte blanche |
| **Domaines (décret 2-21-406, annexe 2)** | 3. Configuration ; 4. Code source ; 5. Tests d’intrusion (limités à l’authentification JWT) |

### Historique des versions

| Version | Date | Objet |
|---|---|---|
| 1.0 | 11 décembre 2026 | Rapport consolidé à partir du dossier d’audit |

### Comment lire ce rapport selon votre profil

| Profil | Sections | Temps |
|---|---|---|
| Direction, commanditaire non technique | 1 (synthèse), 9 (conclusion) | 5 min |
| RSSI, responsable conformité | 1, 2, 3, 8, 9, 10 | 20 min |
| Auditeur, évaluateur technique | Tout le rapport, puis les preuves de l’annexe A | 1 h |
| Développeur chargé des corrections | 2, 5, 6, 10 | 30 min |

---

## 1. Synthèse pour les non-experts

**Contexte.** OWASP Juice Shop est une boutique en ligne de démonstration,
conçue volontairement vulnérable pour l’entraînement. L’audit vérifie si elle
pourrait être mise en service, conformément à l’article 4 de la loi 05-20
(audit avant mise en exploitation).

**Périmètre.** L’application et ses composants : bibliothèques, code,
configuration, image Docker et chaîne de livraison. L’organisation,
l’infrastructure d’hébergement et la journalisation ne sont pas couvertes.

**Vulnérabilités critiques.**

- **Trois failles de l’authentification**, démontrées : n’importe qui pouvait
  fabriquer un jeton de connexion valide et se faire passer pour n’importe
  quel utilisateur. **Elles sont corrigées et la correction est vérifiée.**
- **Des failles volontaires et non corrigeables** : lecture de la base de
  données sans compte (injections SQL), exécution de code, accès à des
  répertoires de clés et de journaux. Elles sont la raison d’être de
  l’application.

**Mesures.** Les dépendances d’authentification ont été remplacées, la clé de
signature retirée du code et une expiration imposée aux jetons. Toute
modification qui réintroduirait une faille connue est désormais **refusée
automatiquement** ; ce blocage a été démontré en conditions réelles.

**Appréciation du niveau de sécurité.**

| Usage | Niveau de sécurité | Décision |
|---|---|---|
| Mise en service réelle (Internet, vrais clients) | **Insuffisant** | **Livraison refusée.** Les données personnelles seraient exposées (loi 09-08). Ce refus est structurel : corriger ces failles reviendrait à changer d’application. |
| Terrain d’entraînement isolé, données fictives | Adapté à l’usage | **Acceptée sous conditions** (section 9) |

---

## 2. Tableau synthétique

### 2.1 Vulnérabilités, classées par criticité

Échelle de cotation : section 4.3. État après corrections.

| ID | Vulnérabilité | Impact | Difficulté d’exploitation | Criticité | Statut |
|---|---|---|---|---|---|
| F-002 | Clé privée de signature JWT codée en dur | Critique | Très faible | **Critique** | **Corrigée, vérifiée** |
| F-001 | Confusion d’algorithme JWT (`alg: none`, HS256) | Critique | Très faible | **Critique** | **Corrigée, vérifiée** |
| F-003 | Jetons JWT sans expiration | Élevé | Faible | **Élevée** | **Corrigée, vérifiée** |
| R-01 | Injections SQL à la connexion et à la recherche | Critique | Très faible | **Critique** | Acceptée (défi volontaire) |
| R-02 | `eval` sur le profil utilisateur | Critique | Faible | **Critique** | Acceptée (défi volontaire) |
| R-03 | Listage de `/encryptionkeys`, `/ftp`, `/support/logs` | Élevé | Très faible | **Critique** | Acceptée (défi volontaire) |
| R-04 | MarsDB 0.6.11 : `$where` passé à `Function`, aucun correctif | Critique | Moyenne | **Élevée** | Acceptée, sans correctif possible |
| R-05 | `hbs` 4.3.1 : champ `layout` contrôlé (`POST /dataerasure`) | Élevé | Moyenne | **Élevée** | Acceptée (même chemin qu’un défi) |
| R-06 | `body-parser` 1.20.8, CVE-2026-111181 | Moyen | Moyenne | **Moyenne** | **À corriger** (1.20.9 disponible) |
| R-07 | `decompress` 4.2.1, deux CRITICAL sans correctif | Élevé | Élevée | **Moyenne** | Suivi manuel |
| R-08 | Jetons valables 6 h, sans révocation ni expiration sur inactivité | Moyen | Élevée | **Faible** | Résiduel |
| R-09 | `file-type` 16.5.4, CVE-2026-31808 (déni de service) | Moyen | Moyenne | **Moyenne** | **Corrigée, vérifiée** |

### 2.2 Mesures, classées par criticité puis par complexité

| Mesure | Criticité | Complexité / coût | Statut |
|---|---|---|---|
| Mettre à jour `express-jwt`, `jsonwebtoken`, `jws` ; n’accepter que RS256 (F-001, F-003) | Critique | Moyenne | Fait |
| Fournir la clé de signature à l’exécution (F-002) | Critique | Moyenne | Fait |
| CI Trivy bloquante et protection de branche | Élevée | Moyenne | Fait, démontré |
| Mettre à jour `body-parser` vers 1.20.9 (R-06) | Moyenne | **Faible** (< 1 h) | À faire avant le 31/12/2026 |
| Revoir les 28 exceptions de la CI | Élevée | **Faible** | À faire avant le 31/12/2026 |
| Fournir `JWT_PRIVATE_KEY_FILE` en déploiement multi-instances | Moyenne | Faible | Documenté |
| Expiration sur inactivité et révocation des jetons (R-08) | Faible | Moyenne | Si exposition réelle |
| Requêtes paramétrées, suppression d’`eval` et des listages (R-01 à R-03) | Critique | Moyenne | Sans objet pour une cible d’entraînement |
| Remplacer MarsDB (R-04) | Élevée | **Élevée** | Sans objet pour une cible d’entraînement |

Plan d’actions complet, avec responsables et échéances :
[plan d’actions](audit/plan-actions.md).

---

## 3. Cadre de la mission

### 3.1 Objectifs

1. Vérifier les résultats de Trivy et des contrôles du plan Jit sur une
   application conteneurisée.
2. Distinguer les détections des défauts réellement atteignables.
3. Corriger les défauts retenus et vérifier les corrections par un
   contre-audit.
4. Rendre une décision de livraison argumentée.

### 3.2 Périmètre

| Inclus | Exclu |
|---|---|
| Image `v20.3.0` linux/amd64 (24 couches) : paquets npm et Debian, secrets, configurations | Infrastructure réelle, réseau, postes de travail |
| Dépôt du fork : sources, lockfile, Dockerfile, IaC, workflows | Tests d’intrusion complets (OWASP WSTG) |
| Authentification JWT, CI et protection de branche | Organisation, sécurité physique, continuité, journalisation |

Environnement : Windows, Docker Desktop, WSL 2 ; instances **locales**
(`127.0.0.1`), données fictives. Aucun système tiers n’a été testé (loi
07-03).

### 3.3 Critères d’audit

Quatre critères de livraison, fixés **avant les scans** dans le plan du
18 octobre 2026 ([annexe](annexe-criteres-livraison.md)) :

| Critère | Condition |
|---|---|
| Validité de l’audit | Tous les contrôles obligatoires terminés et rattachés à la bonne version |
| Défauts bloquants | Aucun défaut confirmé bloquant sans traitement autorisé |
| Fonctionnement | Le parcours vérifié fonctionne après modification |
| Exceptions | Motif, responsable, périmètre et échéance pour chacune |

Référentiels : loi 05-20, décret 2-21-406, DNSSI 2023
([cadre réglementaire](cadre-reglementaire.md)) ; CWE, OWASP Top 10 2021,
ASVS 4.0.3, ISO/IEC 27001:2022, NIST SSDF ([matrice de conformité](conformite.md)) ;
ISO 19011 pour la démarche ([note de cadrage](audit/note-de-cadrage.md)) ;
NIST SP 800-115 pour l’examen technique.

---

## 4. Méthodologie

### 4.1 Outils

Tous les outils sont figés par version ou par digest d’image.

| Contrôle | Outil | Version |
|---|---|---|
| Vulnérabilités, SBOM, secrets, configurations (image) | Trivy | 0.76.0 (`aquasec/trivy@sha256:2416d1f7…d222`) |
| SAST | Semgrep (`p/javascript`, `p/typescript`, `p/owasp-top-ten`) | 1.183.0 |
| SCA (lockfiles) | OSV-Scanner | v2.7.0 |
| Secrets (dépôt) | Gitleaks | v8.30.1 |
| IaC | KICS | v2.2.0 |
| Tests JWT et parcours fonctionnel | `scripts/contre-audit-jwt.mjs` (équipe) | — |

Les quatre derniers outils reproduisent le plan « Minimal Viable Security »
de Jit, la plateforme Jit étant inaccessible (réserve n° 1, section 8).

### 4.2 Démarche

1. **Scan** de l’image figée par digest (20 octobre 2026), SBOM, secrets et
   configurations (29 octobre).
2. **Triage manuel** de chaque détection : vérification de l’usage réel du
   composant dans le code avant toute conclusion (fiches 01 à 22).
3. **Constats** : seuls les défauts confirmés par le code et l’image
   deviennent des constats (F-001 à F-003).
4. **Corrections** dans le fork, branche `audit/corrections`.
5. **Contre-audit** à périmètre constant : même base Trivy, attaques JWT
   rejouées, tests de non-régression.
6. **Contrôle préventif** : CI Trivy bloquante, protection de branche,
   démonstration d’un refus de fusion.
7. **Décision de livraison** confrontée aux critères fixés au départ.

Principe d’interprétation : *une détection ne prouve pas l’exploitabilité ;
l’absence d’alerte ne prouve pas la sécurité ; une exclusion n’est pas une
correction*.

### 4.3 Échelle de cotation

**Impact** : Critique (compromission de tous les comptes ou de la base,
exécution de code) ; Élevé (compromission partielle, fuite de secrets) ;
Moyen (déni de service, fuite limitée) ; Faible.

**Difficulté d’exploitation** : Très faible (une requête, sans compte) ;
Faible (compte standard ou outil public) ; Moyenne (prérequis de
configuration ou d’état) ; Élevée (prérequis non observés).

**Criticité** = croisement des deux :

| Impact \ Difficulté | Très faible | Faible | Moyenne | Élevée |
|---|---|---|---|---|
| **Critique** | Critique | Critique | Élevée | Moyenne |
| **Élevé** | Critique | Élevée | Élevée | Moyenne |
| **Moyen** | Élevée | Moyenne | Moyenne | Faible |
| **Faible** | Moyenne | Faible | Faible | Faible |

La sévérité Trivy (CVSS de l’avis) est conservée dans les rapports mais ne
fixe pas seule la criticité : elle ignore si le code vulnérable est atteint.

### 4.4 Déroulement des tests d’intrusion

Tests limités à l’authentification, en boîte blanche, sur instance locale,
avant et après correction, sur la route protégée `/rest/basket/1` :

| Test | Avant | Après |
|---|---|---|
| Jeton `alg: none` | Accepté (HTTP 200) | Refusé (401) |
| Jeton HS256 signé avec la clé publique | Accepté (200) | Refusé (401) |
| Jeton RS256 forgé avec l’ancienne clé codée en dur | Accepté (200) | Refusé (401) |
| Jeton expiré | Pas d’expiration émise | Refusé (401) |
| Parcours fonctionnel (connexion, `whoami`, panier, envoi d’image) | — | Identique |
| Bilan du script | 4/9 contrôles réussis | **9/9** |

---

## 5. Analyse détaillée des constats

### F-002 — Clé privée de signature JWT codée en dur

| | |
|---|---|
| **Criticité** | **Critique** (impact critique, difficulté très faible) |
| **Référentiels** | CWE-321, CWE-798 ; OWASP A02:2021 ; ASVS V6.4.1, V6.4.2 ; DNSSI CRYPTO-MES-GESTCLE |
| **Description** | Une clé privée RSA 1024 bits est écrite dans `lib/insecurity.ts:21` (et sa copie compilée `build/lib/insecurity.js:55`). Elle forme une paire avec `encryptionkeys/jwt.pub`, vérification cryptographique du 4 novembre 2026 (`scripts/keycheck.py`). Toutes les signatures de jetons utilisent cette clé. |
| **Preuves** | Trivy secrets S-01/S-02 ; Gitleaks et Semgrep (`hardcoded-jwt-secret`) sur la même ligne ; jeton forgé accepté avant correction |
| **Impact** | Quiconque lit le code public peut signer un jeton pour n’importe quel utilisateur ou rôle. |
| **Recommandation appliquée** | Clé lue depuis `JWT_PRIVATE_KEY` / `JWT_PRIVATE_KEY_FILE`, sinon paire RSA-2048 éphémère ; secret `deluxeToken` séparé |
| **Vérification** | Jeton forgé avec l’ancienne clé : **401** ; clé absente des scans Trivy, Gitleaks et Semgrep de la version corrigée |
| **Fiche** | [F-002](findings/F-002-cle-privee-jwt-codee-en-dur.md) |

### F-001 — Confusion d’algorithme JWT

| | |
|---|---|
| **Criticité** | **Critique** |
| **Référentiels** | CVE-2015-9235 ; CWE-347 ; OWASP A02:2021, A07:2021 ; ASVS V3.5.3 ; DNSSI ACC-SYS/APP |
| **Description** | `express-jwt` 0.1.3 embarque `jsonwebtoken` 0.1.0 (et la racine utilise 0.4.0). Le vérificateur ne fixe aucune liste d’algorithmes : un jeton peut annoncer `alg: none` ou HS256 avec la clé publique comme secret HMAC. |
| **Preuves** | Trivy CRITICAL sur les deux copies ; lecture du code des vérificateurs ; jetons forgés **acceptés (200)** dans l’image d’origine |
| **Impact** | Contournement complet de l’authentification sur les routes protégées. |
| **Recommandation appliquée** | `express-jwt` 8.5.1, `jsonwebtoken` 9.0.3, `jws` 4.0.1 ; `algorithms: ['RS256']` dans chaque vérificateur |
| **Vérification** | Jetons forgés : **401** ; CVE absente du scan de l’image corrigée |
| **Fiche** | [F-001](findings/F-001-jwt-algorithm-confusion.md) |

### F-003 — Jetons sans expiration

| | |
|---|---|
| **Criticité** | **Élevée** (impact élevé, difficulté faible : il suffit d’avoir obtenu un jeton) |
| **Référentiels** | CWE-613 ; OWASP A07:2021 ; ASVS V3.3.1 |
| **Description** | `authorize()` passe `expiresIn: '6h'`, mais `jsonwebtoken` 0.4.0 ignore cette option : aucun champ `exp` n’est émis. |
| **Impact** | Un jeton volé reste valable indéfiniment. |
| **Recommandation appliquée** | `jsonwebtoken` 9, qui applique `expiresIn` |
| **Vérification** | `exp − iat = 6 h` ; jeton expiré refusé (401), jeton valide accepté (200) |
| **Limite** | ASVS V3.3.2 (30 min d’inactivité au niveau 2) n’est pas satisfaite ; pas de révocation (R-08) |
| **Fiche** | [F-003](findings/F-003-jetons-sans-expiration.md) |

### Risques résiduels R-01 à R-09

Les justifications détaillées (chemin d’accès, prérequis, niveau de
confiance) figurent dans la [synthèse des risques](analysis/21-synthese-des-risques.md),
la [décision de livraison § 4](decision-livraison.md#4-risques-résiduels) et
les fiches [05](analysis/05-archives.md), [06](analysis/06-handlebars.md),
[07](analysis/07-marsdb.md), [13](analysis/13-file-type.md) et
[22](analysis/22-nouvelles-detections.md). Leurs rattachements aux
référentiels sont dans la [matrice de conformité § 2](conformite.md#2-les-risques-résiduels-majeurs).

---

## 6. Résultats par contrôle

### 6.1 Vulnérabilités de l’image (Trivy)

| Scan | Détections | CRITICAL | HIGH | MEDIUM | LOW | Autre |
|---|---:|---:|---:|---:|---:|---:|
| Initial, 20 octobre 2026 | 98 | 11 | 27 | 49 | 11 | — |
| Même image, base du 4 novembre | 124 | 11 | 32 | 69 | 11 | 1 UNKNOWN |
| Image corrigée, même base | **105** | 9 | 22 | 62 | 11 | 1 UNKNOWN |

Les 98 détections portent sur 29 installations (6 paquets Debian, 23
installations Node.js) et 84 identifiants canoniques une fois les alias
rapprochés. Elles ont **toutes** été triées à la main
([bilan](analysis/20-bilan-scan-initial.md)). L’écart 98 → 124 vient de la
seule mise à jour de la base Trivy ; entre 124 et 105, les 19 détections
supprimées le sont **toutes par les corrections**, aucune n’est ajoutée
([contre-audit § 4-5](contre-audit.md#4-trivy-avant--après)).

### 6.2 SBOM

CycloneDX 1.7, 733 composants, validé contre le schéma officiel (0 erreur)
([SBOM](sbom/README.md)).

### 6.3 Secrets

Image : 5 détections (3 `private-key`, dont 2 pour la même clé F-002 ;
2 jetons dans des tests). Dépôt d’audit : 0. Valeurs jamais publiées
([secrets](secrets/rapport-partageable.md)).

### 6.4 Mauvaises configurations

66 constats Trivy (16 CRITICAL, 16 HIGH, 4 MEDIUM, 30 LOW), dont **48 dans
des exemples Terraform pédagogiques** et 18 dans `infrastructure/`. Ils ne
prouvent aucun déploiement ([configurations](misconfigurations/rapport-partageable.md)).

### 6.5 Plan Jit reproduit

| Contrôle | Référence | Corrigé | Apport |
|---|---:|---:|---|
| SAST Semgrep | 43 | 46 | Injections SQL, `eval`, lectures de fichiers : invisibles pour Trivy |
| SCA OSV-Scanner | 0 (aucun lockfile) | 67 | 59 avis communs avec Trivy |
| Secrets Gitleaks | 69 | 66 | Clé F-002 disparue |
| IaC KICS | 219 | 219 | Docker Compose et OpenAPI, hors du périmètre Trivy |
| Dockerfile Trivy | 7 | 5 | `HEALTHCHECK` et tag figé corrigés |

Détail : [comparaison Trivy / plan Jit reproduit](jit/comparaison-trivy-plan-jit.md).

---

## 7. Contre-audit et contrôle préventif

- **Non-régression** : `tsc` et ESLint sans erreur ; tests serveur
  **417/417**, tests d’intégration **545/545**. Les 7 tests qui attendaient
  le succès des attaques JWT ont été inversés.
- **CI** : le workflow « Audit Trivy » bloque toute nouvelle vulnérabilité
  CRITICAL/HIGH corrigeable. Ligne de base : 28 exceptions, chacune avec
  motif, périmètre et échéance au 31 décembre 2026.
- **Démonstration (cas T06, 6 novembre 2026)** : une PR réintroduisant
  `jsonwebtoken` 0.4.0 fait échouer les deux contrôles obligatoires ; sa
  fusion est **refusée à un administrateur (HTTP 405)**
  ([démonstration](demonstration-blocage.md)).

---

## 8. Réserves

1. **Jit non utilisé.** La plateforme est inaccessible : sous-domaines
   inexistants depuis novembre 2026 ; au 11 décembre 2026, `jit.io` résout
   mais refuse la connexion TLS. Son plan a été reproduit avec les outils
   qu’elle orchestrait, substitution validée oralement par le commanditaire
   le 6 novembre 2026 ; **la trace écrite reste à joindre**. Les fonctions
   propres à Jit (déduplication, priorisation, backlog) ne sont pas
   reproduites ([constat](jit/acces-bloque.md)).
2. **Tests d’intrusion partiels**, limités à l’authentification JWT. Les
   autres vulnérabilités applicatives sont connues par analyse statique et
   par la documentation des défis, pas par exploitation.
3. **Domaines non couverts** : organisationnel et physique, architecture,
   journalisation (OWASP A09, loi 05-20 art. 26), gestion des incidents.
4. **Indépendance limitée** : l’équipe audite et corrige son propre fork.
5. **Dépendance à la base de vulnérabilités** : les décomptes Trivy évoluent
   avec la base ; seules les comparaisons à base constante sont probantes.
6. **Qualification des auditeurs** inférieure aux exigences de la DGSSI
   (section 11).
7. **Note de cadrage et charte reconstituées a posteriori**
   ([note de cadrage](audit/note-de-cadrage.md)).

---

## 9. Conclusion

| Critère | Résultat |
|---|---|
| Validité de l’audit | **Satisfait** : contrôles terminés et rattachés aux bonnes images ; Jit par substitution validée (réserve 1) |
| Défauts bloquants | **Satisfait** pour une cible d’entraînement ; **non satisfait** pour une exposition réelle |
| Fonctionnement | **Satisfait** : parcours identique, 417/417 et 545/545 |
| Exceptions | **Satisfait** : 28 exceptions motivées et datées |

**Verdict.**

- **Exposition réelle : livraison bloquée.** Des défauts critiques,
  atteignables sans authentification, n’ont pas de traitement autorisé
  (R-01 à R-04). Ils font partie du fonctionnement de Juice Shop : le
  verdict est structurel.
- **Cible d’entraînement isolée : acceptée sous conditions** — exécution
  isolée (`127.0.0.1` ou réseau de laboratoire, sans données réelles), clé
  fournie par `JWT_PRIVATE_KEY_FILE` si plusieurs instances, revue des
  exceptions et mise à jour de `body-parser` avant le 31 décembre 2026.

Détail : [décision de livraison](decision-livraison.md).

---

## 10. Plan d’actions et suivi

Conformément à l’article 24 de la loi 05-20, l’audité met en œuvre le
[plan d’actions](audit/plan-actions.md) : dix actions avec criticité,
complexité, responsable et échéance. Un **audit de suivi** est recommandé
après la mise à jour de `body-parser` et la revue des exceptions
(décret 2-21-406, art. 28 : au plus tard 3 ans).

Le rapport et ses annexes sont conservés au moins **3 ans** (art. 33), soit
jusqu’au 6 novembre 2029 au minimum.

---

## 11. Équipe d’audit et niveau d’expertise

| Auditeur | Rôle | Profil |
|---|---|---|
| OTHMANE ALIOUALI | Auditeur | Étudiant, S5 IACS, ENSA Béni Mellal |
| AIT KARROUM YOUSSEF | Auditeur ; auteur du plan de réalisation | Étudiant, S5 IACS, ENSA Béni Mellal |
| *À désigner* | Responsable de mission | — |

### Compétences mobilisées

- Analyse de vulnérabilités de composants (CVE, GHSA, avis Debian) et
  vérification de leur atteignabilité dans le code TypeScript et JavaScript.
- Cryptographie appliquée aux jetons JWT : algorithmes RS256 et HS256,
  vérification de paires de clés, forge de jetons.
- Conteneurs : identité d’image OCI, digests, SBOM.
- DevSecOps : GitHub Actions, protection de branche, outils SAST, SCA,
  détection de secrets et IaC.
- Cadre réglementaire et normatif : loi 05-20, DNSSI, ISO 19011, OWASP.

### Écart avec les exigences de la DGSSI

| Exigence DGSSI | Auditeur | Responsable de mission | Équipe |
|---|---|---|---|
| Expérience en sécurité des SI | 3 ans | 4 ans | Formation en cours |
| Expérience en SI | 4 ans | 5 ans | Formation en cours |
| Missions réalisées | 6 | 10 | 1 (cette mission) |
| Certifications (CISA, CISM, ISO 27001…) | Recommandées | Recommandées | Aucune |
| Charte d’éthique signée | Obligatoire | Obligatoire | Rédigée, **à signer** ([charte](audit/note-de-cadrage.md#8-charte-déthique-des-auditeurs)) |

L’équipe **ne remplit pas** les conditions de qualification d’un auditeur
PASSI. Ce rapport est un travail pédagogique : il ne peut pas servir d’audit
réglementaire au sens de l’article 20 de la loi 05-20. La compensation
retenue est la **reproductibilité** : chaque constat s’appuie sur une preuve
publiée et rejouable, qu’un auditeur qualifié peut vérifier sans faire
confiance à l’équipe.

---

## Annexe A — Index des preuves

| Preuve | Emplacement |
|---|---|
| Scan Trivy initial (98) et filtre CRITICAL/HIGH (38) | [`reports/trivy-image-initial.json`](../reports/trivy-image-initial.json), [`reports/trivy-image-high-critical.json`](../reports/trivy-image-high-critical.json) |
| Rescan (124) et image corrigée (105) | [`reports/trivy-image-v20.3.0-rescan.json`](../reports/trivy-image-v20.3.0-rescan.json), [`reports/trivy-image-corrige.json`](../reports/trivy-image-corrige.json) |
| Comparaisons avant/après | [`reports/contre-audit/`](../reports/contre-audit/) |
| Tests JWT (4/9 → 9/9) | [`jwt-fonctionnel-origine.json`](../reports/contre-audit/jwt-fonctionnel-origine.json), [`jwt-fonctionnel-corrige.json`](../reports/contre-audit/jwt-fonctionnel-corrige.json) |
| SBOM | [`reports/sbom/juice-shop-initial.cdx.json`](../reports/sbom/juice-shop-initial.cdx.json) |
| Plan Jit reproduit | [`reports/plan-jit-oss/`](../reports/plan-jit-oss/) |
| Démonstration du blocage | [`reports/demonstration-blocage/`](../reports/demonstration-blocage/) |
| Corrections | Fork, branche [`audit/corrections`](https://github.com/othmane1244/juice-shop/tree/audit/corrections) |
| Scripts rejouables | [`scripts/`](../scripts/) |

## Annexe B — Documents du dossier

[Décision de livraison](decision-livraison.md) ·
[Contre-audit](contre-audit.md) ·
[Matrice de conformité](conformite.md) ·
[Cadre réglementaire](cadre-reglementaire.md) ·
[Note de cadrage](audit/note-de-cadrage.md) ·
[Plan d’actions](audit/plan-actions.md) ·
[Synthèse pour la direction](audit/synthese-direction.md) ·
[Fiches d’analyse 00 à 22](analysis/) ·
[Identité de l’image](identite-image.md)

## Annexe C — Glossaire

| Terme | Sens |
|---|---|
| CVE / GHSA | Identifiant public d’une vulnérabilité (MITRE / GitHub) |
| CWE | Catégorie de faiblesse logicielle |
| JWT | Jeton signé qui porte l’identité d’un utilisateur |
| SAST | Analyse statique du code source |
| SCA | Analyse des composants tiers et de leurs vulnérabilités |
| SBOM | Inventaire des composants d’un logiciel |
| IaC | Infrastructure décrite par du code (Terraform, Compose) |
| PASSI | Prestataire d’audit de la sécurité des SI qualifié par la DGSSI |
| Boîte blanche | Audit avec accès au code, à l’architecture et aux identifiants |
