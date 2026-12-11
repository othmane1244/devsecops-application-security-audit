# Matrice de conformité et gouvernance

Ce document relie chaque constat et chaque risque résiduel de l'audit aux
référentiels du module : **CWE**, **OWASP Top 10 2021**, **OWASP ASVS 4.0.3**,
**ISO/IEC 27001:2022 Annexe A** et **NIST SSDF SP 800-218**. Il ajoute une
section « gouvernance du processus » qui relie chaque élément du projet à une
fonction de contrôle.

Le cadre réglementaire marocain (loi 05-20, décret 2-21-406, DNSSI 2023,
loi 09-08) est traité à part dans le
[cadre réglementaire](cadre-reglementaire.md).

## Comment lire ce document, et ce qu'il ne prétend pas

**Un rattachement n'est pas une preuve.** Ce document range des constats dans
des référentiels ; il ne démontre rien. Les preuves sont dans les fiches
d'analyse et les rapports, cités en dernière colonne.

**Les identifiants ont été vérifiés un par un** dans les sources officielles,
à la date du 11 décembre 2026. Trois réserves sont à connaître :

1. **ASVS ne couvre pas tout littéralement.** Deux rattachements attendus
   n'existent pas sous la forme supposée, et sont signalés comme tels en
   section 4 plutôt que forcés : aucune exigence ASVS 4.0.3 ne nomme
   d'algorithme de signature, et aucune n'interdit explicitement une clé
   « codée en dur ».
2. **Le texte d'ISO/IEC 27001:2022 est payant.** Les intitulés de contrôles
   cités proviennent de sources secondaires concordantes, **pas du standard
   acheté**. Ils servent de repère ; une citation formelle exigerait le texte
   officiel.
3. **L'OWASP Top 10 2021 n'est plus la dernière édition.** Une édition **2025**
   existe et renumérote les catégories. Le sujet demandant 2021, c'est 2021 qui
   est utilisé partout ici, de façon explicite. Voir la section 7.

## Sources vérifiées

| Référentiel | Version | Source consultée |
|---|---|---|
| CWE | 4.x | [cwe.mitre.org](https://cwe.mitre.org/) |
| OWASP Top 10 | **2021** | [owasp.org/Top10/2021/](https://owasp.org/Top10/2021/) |
| OWASP ASVS | 4.0.3 | [dépôt OWASP, tag `v4.0.3`](https://github.com/OWASP/ASVS/tree/v4.0.3/4.0/en) |
| ISO/IEC 27001 | 2022, Annexe A | Intitulés issus de sources secondaires concordantes (texte officiel payant) |
| NIST SSDF | SP 800-218 v1.1 | [csrc.nist.gov](https://csrc.nist.gov/pubs/sp/800/218/final), tâches extraites du tableau officiel `.xlsx` |

---

## 1. Les trois constats démontrés

### F-001 — Confusion d'algorithmes JWT

[Fiche F-001](findings/F-001-jwt-algorithm-confusion.md)

| Référentiel | Rattachement |
|---|---|
| **CWE** | **CWE-347** — Improper Verification of Cryptographic Signature |
| **OWASP 2021** | **A02:2021 — Cryptographic Failures** ; secondairement **A07:2021 — Identification and Authentication Failures** |
| **ASVS 4.0.3** | **V3.5.3** (L2, L3) — « Verify that stateless session tokens use digital signatures, encryption, and other countermeasures to protect against tampering, enveloping, replay, null cipher, and key substitution attacks. » La mention *null cipher* couvre précisément `alg: none`. |
| **ISO 27001:2022** | **A.8.28** Secure coding ; **A.8.26** Application security requirements |
| **NIST SSDF** | **PW.5.1** — « Follow all secure coding practices that are appropriate to the development languages and environment… » ; **RV.1.2** — « Review, analyze, and/or test the software's code to identify or confirm the presence of previously undetected vulnerabilities. » |
| **Preuve** | Jeton forgé accepté (HTTP 200) avant correction, refusé (401) après : [`reports/contre-audit/jwt-fonctionnel-origine.json`](../reports/contre-audit/jwt-fonctionnel-origine.json), [`-corrige.json`](../reports/contre-audit/jwt-fonctionnel-corrige.json) |

### F-002 — Clé privée de signature JWT codée en dur

[Fiche F-002](findings/F-002-cle-privee-jwt-codee-en-dur.md)

| Référentiel | Rattachement |
|---|---|
| **CWE** | **CWE-321** — Use of Hard-coded Cryptographic Key ; apparenté **CWE-798** — Use of Hard-coded Credentials |
| **OWASP 2021** | **A02:2021 — Cryptographic Failures** |
| **ASVS 4.0.3** | **V6.4.1** (L2, L3, CWE-798) — « Verify that a secrets management solution such as a key vault is used to securely create, store, control access to and destroy secrets. » **V6.4.2** (L2, L3, CWE-320) — « Verify that key material is not exposed to the application but instead uses an isolated security module like a vault for cryptographic operations. » |
| **ISO 27001:2022** | **A.8.24** Use of cryptography ; **A.8.28** Secure coding |
| **NIST SSDF** | **PW.5.1** (codage sécurisé) ; **PS.1.1** — « Store all forms of code […] based on the principle of least privilege so that only authorized personnel, tools, services, etc. [have access]. » |
| **Preuve** | Jeton forgé avec l'ancienne clé : 401 après correction. Clé absente des scans Semgrep, Gitleaks et Trivy de la version corrigée : [comparaison § 3](jit/comparaison-trivy-plan-jit.md) |

> **Réserve de rattachement.** Aucune exigence ASVS 4.0.3 ne dit littéralement
> qu'une clé ne doit pas être « codée en dur ». V6.4.1 et V6.4.2 sont les plus
> proches : elles imposent un coffre de secrets et l'isolement du matériel de
> clé. Le rattachement est donc **par conséquence**, pas littéral.

### F-003 — Jetons émis sans expiration

[Fiche F-003](findings/F-003-jetons-sans-expiration.md)

| Référentiel | Rattachement |
|---|---|
| **CWE** | **CWE-613** — Insufficient Session Expiration |
| **OWASP 2021** | **A07:2021 — Identification and Authentication Failures** |
| **ASVS 4.0.3** | **V3.3.1** (L1, L2, L3, CWE-613) — « Verify that logout and expiration invalidate the session token, such that the back button or a downstream relying party does not resume an authenticated session, including across relying parties. » **V3.3.2** — ré-authentification périodique (L2 : 12 heures, ou 30 minutes d'inactivité). |
| **ISO 27001:2022** | **A.8.5** Secure authentication ; **A.8.28** Secure coding |
| **NIST SSDF** | **PW.5.1** ; **PW.1.3** — « build in support for using standardized security features and services… » |
| **Preuve** | `exp − iat = 6 h` après correction, jeton expiré refusé (401) : [contre-audit § 2](contre-audit.md#2-corrections-vérifiées) |

> **Limite résiduelle assumée.** Une expiration de 6 h n'est pas une
> révocation : un jeton volé reste utilisable jusqu'à son expiration. L'exigence
> ASVS V3.3.2 (30 minutes d'inactivité en L2) **n'est pas satisfaite**. C'est
> une amélioration de la situation, pas une conformité atteinte.

---

## 2. Les risques résiduels majeurs

Ces risques sont **documentés et acceptés** pour une cible d'entraînement, et
**bloquants** en exposition réelle ([décision § 4](decision-livraison.md#4-risques-résiduels)).

| Risque | CWE | OWASP 2021 | ASVS 4.0.3 | ISO 27001:2022 | NIST SSDF | Fiche |
|---|---|---|---|---|---|---|
| **MarsDB 0.6.11** — sélecteurs `$where` passés au constructeur `Function`, sans correctif possible (dépôt archivé) | CWE-94 Improper Control of Generation of Code ; CWE-1395 Dependency on Vulnerable Third-Party Component | A03 Injection ; A06 Vulnerable and Outdated Components | V5.2.4 (eval), V14.2.1 (composants à jour) | A.8.8 Management of technical vulnerabilities | RV.1.1, PW.4.4 | [07](analysis/07-marsdb.md) |
| **`decompress` 4.2.1** — 2 CRITICAL sans correctif | CWE-1395 | A06 | V14.2.1 | A.8.8 | RV.1.1, PW.4.1 | [05](analysis/05-archives.md) |
| **`hbs` 4.3.1** — champ `layout` contrôlé dans `POST /dataerasure` | CWE-1395 ; CWE-73 External Control of File Name or Path | A06 ; A03 | V5.1.5, V14.2.1 | A.8.8, A.8.28 | PW.5.1, RV.1.1 | [06](analysis/06-handlebars.md) |
| **Injections SQL** — connexion et recherche, non authentifiées | CWE-89 Improper Neutralization of Special Elements used in an SQL Command | A03 Injection | **V5.3.4** — requêtes paramétrées ; **V5.3.5** — encodage contextuel à défaut | A.8.28 Secure coding | PW.5.1, PW.7.2 | [21](analysis/21-synthese-des-risques.md) |
| **`eval` sur le profil utilisateur** | CWE-95 Improper Neutralization of Directives in Dynamically Evaluated Code | A03 Injection | **V5.2.4** — « Verify that the application avoids the use of eval() or other dynamic code execution features. » | A.8.28 | PW.5.1 | [21](analysis/21-synthese-des-risques.md) |
| **Redirection ouverte** | CWE-601 URL Redirection to Untrusted Site | A01 Broken Access Control | **V5.1.5** — destinations sur liste d'autorisation | A.8.28 | PW.5.1 | [21](analysis/21-synthese-des-risques.md) |
| **Listages de répertoires** — `/ftp`, `/encryptionkeys`, `/support/logs` | CWE-548 Exposure of Information Through Directory Listing | A01 Broken Access Control ; A05 Security Misconfiguration | V14.3.x (configuration) | A.8.9 Configuration management | PW.9.1, PW.9.2 | [21](analysis/21-synthese-des-risques.md) |
| **`body-parser` 1.20.8** — CVE-2026-111181, **correctif disponible** (1.20.9) | CWE-1395 | A06 | V14.2.1 | A.8.8 | RV.2.2 — « Plan and implement risk responses for vulnerabilities. » | [22](analysis/22-nouvelles-detections.md) |

**Note sur les défis volontaires.** Injections SQL, `eval`, redirection ouverte
et listages sont **la raison d'être** de Juice Shop. Les rattacher à un
référentiel ne signifie pas qu'il s'agit de défauts à corriger : cela mesure
l'écart entre cette application et ce qu'exigerait un logiciel livrable. C'est
précisément ce qui fonde le verdict « non livrable en exposition réelle ».

---

## 3. Gouvernance du processus

Les sections précédentes rattachent des **constats**. Celle-ci rattache le
**processus d'audit lui-même** : c'est ce qui distingue un audit gouverné d'une
simple exécution d'outils.

| Élément du projet | Fonction de gouvernance | ISO 27001:2022 | NIST SSDF | Preuve |
|---|---|---|---|---|
| **Critères de livraison fixés avant les scans** | Définition des critères de décision, antérieure aux résultats : ils n'ont pas pu être ajustés après coup | A.5.1 Policies for information security | **PO.4.1** — « Define criteria for software security checks and track throughout the SDLC. » | [annexe](annexe-criteres-livraison.md) |
| **CI Trivy bloquante** | **Contrôle préventif** : empêche l'introduction d'une régression, au lieu de la constater | A.8.8, A.8.29 Security testing in development and acceptance | **PW.7.2**, **PW.8.2**, **PO.4.2** | [`audit-trivy.yml`](https://github.com/othmane1244/juice-shop/blob/audit/corrections/.github/workflows/audit-trivy.yml) |
| **Fusion réellement refusée (T06, HTTP 405)** | **Vérification du contrôle** : un contrôle non éprouvé n'est pas un contrôle | A.8.29, A.8.31 Separation of environments | **PO.4.2** — « Implement processes, mechanisms, etc. to gather and safeguard the necessary information in support of the criteria. » | [démonstration](demonstration-blocage.md) |
| **28 exceptions justifiées et datées** | **Gestion du risque accepté** : motif, périmètre, responsable, échéance au 31/12/2026 | A.5.23 Information security for use of cloud services ; A.8.8 | **RV.2.1** — « Analyze each vulnerability to gather sufficient information about risk to plan its remediation or other risk response. » | [`.trivyignore.yaml`](https://github.com/othmane1244/juice-shop/blob/audit/corrections/.trivyignore.yaml), [contre-audit § 6–7](contre-audit.md) |
| **SBOM CycloneDX** | **Transparence de la chaîne d'approvisionnement** | A.5.21 Managing information security in the ICT supply chain | **PS.3.2** — « Collect, safeguard, maintain, and share provenance data for all components of each software release (e.g., in a software bill of materials [SBOM]). » | [`reports/sbom/`](../reports/sbom/) |
| **Décision de livraison argumentée** | **Go / no-go** : verdict explicite, distinct par contexte d'usage | A.5.1 ; A.8.25 Secure development life cycle | **PO.4.1**, **RV.2.2** | [décision](decision-livraison.md) |
| **Images et outils figés par digest** | **Reproductibilité** : un tiers peut rejouer l'audit | A.8.32 Change management | **PO.3.2** — « Follow recommended security practices to deploy, operate, and maintain tools and toolchains. » ; **PS.3.1** | [identité de l'image](identite-image.md) |
| **Triage manuel des 98 détections** | **Analyse du risque** : séparer le détecté de l'exploitable | A.8.8 | **RV.1.1**, **RV.2.1** | [bilan](analysis/20-bilan-scan-initial.md), [synthèse](analysis/21-synthese-des-risques.md) |
| **Contre-audit à périmètre constant** | **Vérification de l'efficacité** des corrections | A.8.29 | **RV.1.2**, **PW.8.2** | [contre-audit](contre-audit.md) |
| **Rapports expurgés, exports bruts ignorés** | **Protection des données d'audit** | A.5.12 Classification of information ; A.8.12 Data leakage prevention | **PS.1.1** | [secrets](secrets/rapport-partageable.md) |
| **Substitution de Jit soumise à validation** | **Traçabilité des écarts** au plan : l'écart est déclaré, pas dissimulé | A.5.1 | **PO.1.1** — « Identify and document all security requirements […] and maintain the requirements over time. » | [accès bloqué](jit/acces-bloque.md), [demande écrite](jit/demande-validation-ecrite.md) |
| **Limites déclarées** (« mécanisme non confirmé ») | **Honnêteté méthodologique** : une limite énoncée vaut mieux qu'une conclusion fabriquée | A.5.1 | **RV.1.2** | [fiche 01](analysis/01-authentification.md), [bilan § limites](analysis/20-bilan-scan-initial.md) |

### Ce que la gouvernance du projet ne couvre pas

Pour rester exact, trois pratiques SSDF du cycle complet **ne sont pas**
couvertes par cet audit :

- **PO.2.x** (rôles et formation) : hors périmètre d'un projet d'étude.
- **RV.1.3** (politique de divulgation de vulnérabilités) : un `SECURITY.md`
  existe dans le dépôt d'audit, mais aucun processus de divulgation n'est
  réellement opéré.
- **PW.1.1** (modélisation des menaces) : aucune modélisation formelle des
  menaces n'a été conduite ; le triage part des détections, pas d'un modèle.

---

## 4. Rattachements volontairement absents

Signaler ce qui **ne correspond pas** fait partie de la rigueur demandée.

| Attendu | Constat | Décision |
|---|---|---|
| Une exigence ASVS imposant un algorithme de signature fort | **Inexistante** en 4.0.3 : aucune exigence ne nomme d'algorithme | V3.5.3 cité à la place, qui couvre le *null cipher* |
| Une exigence ASVS interdisant une clé « codée en dur » | **Inexistante** sous cette formulation | V6.4.1 et V6.4.2 cités, rattachement par conséquence |
| Une exigence ASVS « composants sans vulnérabilité connue » | **Inexistante** sous cette formulation | V14.2.1 (« composants à jour, vérificateur de dépendances ») cité ; V14.2.5 pour le SBOM |
| Un contrôle ISO propre au conteneur | Aucun contrôle de l'Annexe A ne vise spécifiquement les images de conteneurs | A.8.8, A.8.9 et A.8.31 utilisés, qui s'appliquent par nature |

---

## 5. Couverture par référentiel

| Référentiel | Couverture dans cet audit |
|---|---|
| **CWE** | 11 faiblesses distinctes rattachées |
| **OWASP Top 10 2021** | A01, A02, A03, A05, A06, A07 — soit 6 catégories sur 10 |
| **ASVS 4.0.3** | V3 (session), V5 (validation), V6 (cryptographie), V14 (configuration) |
| **ISO 27001:2022** | A.5.1, A.5.12, A.5.21, A.5.23, A.8.5, A.8.8, A.8.9, A.8.12, A.8.24, A.8.25, A.8.26, A.8.28, A.8.29, A.8.31, A.8.32 |
| **NIST SSDF** | PO.1.1, PO.3.2, PO.4.1, PO.4.2, PS.1.1, PS.3.1, PS.3.2, PW.1.3, PW.4.1, PW.4.4, PW.5.1, PW.7.2, PW.8.2, PW.9.1, PW.9.2, RV.1.1, RV.1.2, RV.2.1, RV.2.2 |

**Les 4 catégories OWASP 2021 non couvertes** : A04 Insecure Design, A08
Software and Data Integrity Failures, A09 Security Logging and Monitoring
Failures, A10 Server-Side Request Forgery. Leur absence est un **fait sur le
périmètre de l'audit**, pas un satisfecit : A09 en particulier n'a pas été
examiné, et A08 ne le serait qu'avec la signature d'image proposée en
améliorations.

---

## 6. Sources

- CWE : <https://cwe.mitre.org/>
- OWASP Top 10 2021 : <https://owasp.org/Top10/2021/>
- OWASP ASVS 4.0.3 : <https://github.com/OWASP/ASVS/tree/v4.0.3/4.0/en>
  — chapitres [V3](https://github.com/OWASP/ASVS/blob/v4.0.3/4.0/en/0x12-V3-Session-management.md),
  [V5](https://github.com/OWASP/ASVS/blob/v4.0.3/4.0/en/0x13-V5-Validation-Sanitization-Encoding.md),
  [V6](https://github.com/OWASP/ASVS/blob/v4.0.3/4.0/en/0x14-V6-Cryptography.md),
  [V14](https://github.com/OWASP/ASVS/blob/v4.0.3/4.0/en/0x22-V14-Config.md)
- NIST SP 800-218 (SSDF v1.1) : <https://csrc.nist.gov/pubs/sp/800/218/final>
- ISO/IEC 27001:2022 : <https://www.iso.org/standard/27001> (texte payant,
  non consulté ; intitulés issus de sources secondaires concordantes)

---

## 7. Note sur l'édition de l'OWASP Top 10

Le sujet du projet demande l'**OWASP Top 10 2021**, utilisé partout dans ce
document. Une édition **2025** existe désormais
([top10.owasp.org/2025/](https://top10.owasp.org/2025/)) et **renumérote les
catégories**. À titre indicatif, pour les constats de cet audit :

| Constat | OWASP 2021 (employé ici) | OWASP 2025 (indicatif) |
|---|---|---|
| F-001, F-002 | A02 Cryptographic Failures | A04 Cryptographic Failures |
| F-003 | A07 Identification and Authentication Failures | A07 Authentication Failures |
| Injections SQL, `eval` | A03 Injection | A05 Injection |
| Composants vulnérables | A06 Vulnerable and Outdated Components | A03 Software Supply Chain Failures |
| Listages, redirection | A01 Broken Access Control | A01 Broken Access Control |

La colonne 2025 est donnée **pour information** et n'est pas utilisée dans
l'audit. Ne pas mélanger les deux numérotations : `A03` ne désigne pas la même
chose dans les deux éditions.
