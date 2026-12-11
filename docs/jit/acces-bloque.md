# Jit inaccessible — constat et solution retenue

Rédigé le 5 novembre 2026, mis à jour le 6 novembre puis le
**11 décembre 2026** (nouvelle mesure, section 1.1).

> **Statut de P4 : réalisée par substitution validée par le professeur le
> 6 novembre 2026.** Le professeur a accepté la reproduction open source du
> plan Jit comme substitut à Jit. La validation a été communiquée par le
> responsable de l’audit ; sa trace écrite est à joindre au dossier.

**Jit n’a jamais été connecté** dans cet audit : la
[procédure de connexion](procedure-connexion-fork.md) n’a pas pu être
exécutée. Les contrôles de son plan « Minimal Viable Security » ont été
**reproduits avec les outils open source qu’il orchestrait**
([comparaison](comparaison-trivy-plan-jit.md)). Ce n’est **pas** Jit : la
substitution validée porte sur les contrôles, pas sur les fonctions propres
à la plateforme (section 3).

## 1. Constat technique

### DNS

| Date (UTC) | Résolveur | Nom | Réponse |
|---|---|---|---|
| 2026-11-04 | DNS du réseau local (`10.19.66.106`) | `docs.jit.io` | `Non-existent domain` (NXDOMAIN) |
| 2026-11-05 17:08 | DNS du réseau local | `jit.io` | résolu |
| 2026-11-05 17:08 | DNS du réseau local | `www.jit.io`, `docs.jit.io`, `platform.jit.io` | NXDOMAIN |
| 2026-11-05 | Cloudflare `1.1.1.1` (DNS sur HTTPS) | `www.jit.io`, `docs.jit.io` | `Status: 3` (NXDOMAIN); autorité `pdns1.registrar-servers.com`, SOA `hostmaster.registrar-servers.com`, série `1789881361` |

Le résolveur public de Cloudflare donne la même réponse que le résolveur
local : **ce n’est pas un filtrage du réseau du poste**, contrairement à
l’hypothèse faite le 4 novembre. Les sous-domaines n’existent plus dans la
zone `jit.io`, désormais servie par les serveurs DNS par défaut du registrar
(`registrar-servers.com`), ce qui correspond habituellement à un domaine
dont l’hébergement DNS n’est plus configuré. Cette dernière interprétation
n’est pas vérifiée auprès de Jit.

### HTTP

Le 5 novembre 2026 : `curl` vers `https://www.jit.io`, `https://docs.jit.io`
et `https://platform.jit.io` échoue avec le code 6 (« Could not resolve
host »), sans aucune réponse HTTP.

### 1.1 Nouvelle mesure du 11 décembre 2026

Mesure refaite 36 jours après la précédente, avec un script versionné pour
qu'elle soit reproductible :
[`scripts/check-jit.ps1`](../../scripts/check-jit.ps1). Il relève, pour
chaque hôte, la résolution DNS puis la réponse HTTP, et contre-vérifie le
DNS auprès d'un résolveur public. Preuve brute :
[`reports/jit-disponibilite/jit-disponibilite-20261211-025410Z.json`](../../reports/jit-disponibilite/jit-disponibilite-20261211-025410Z.json).

Environnement : Windows 10.0.22621, PowerShell 5.1, résolveur local
`10.192.91.110`. Horodatage : `2026-12-11T02:54:10Z`.

| Hôte | DNS local | DNS Cloudflare `1.1.1.1` | HTTP |
|---|---|---|---|
| `jit.io` | **résolu** : `75.2.70.75`, `99.83.190.102`, `2c0f:fa18:0:10::4b02:464b`, `2c0f:fa18:0:10::6353:be66` | **résolu** : `75.2.70.75`, `99.83.190.102` | **échec TLS** : « Impossible de créer un canal sécurisé SSL/TLS » |
| `www.jit.io` | NXDOMAIN | NXDOMAIN | non tenté |
| `platform.jit.io` | NXDOMAIN | NXDOMAIN | non tenté |
| `docs.jit.io` | NXDOMAIN | NXDOMAIN | non tenté |

**Aucun des quatre hôtes ne répond en HTTP.** Le script se termine avec le
code de retour 1.

Deux points nouveaux par rapport au 5 novembre :

1. **`jit.io` résout mais refuse la connexion TLS.** Le nom porte des
   adresses IPv4 et IPv6 (`75.2.70.75` et `99.83.190.102` appartiennent à des
   plages AWS Global Accelerator), la connexion TCP s'établit, mais la
   poignée de main TLS échoue par une alerte fatale du serveur
   (`SEC_E_ILLEGAL_MESSAGE` sous Windows, code 35 avec `curl`). C'est un état
   **distinct** d'un nom qui n'existe pas : il y a bien quelque chose à
   l'écoute, qui n'achève pas la négociation TLS.
2. **La zone DNS n'a pas bougé.** L'enregistrement SOA renvoyé par Cloudflare
   pour les sous-domaines inexistants porte le numéro de série
   `1789881361`, **identique à celui relevé le 5 novembre**, avec la même
   autorité `pdns1.registrar-servers.com`. En 36 jours, la zone `jit.io`
   n'a donc reçu aucune modification.

Le résolveur public donne le même résultat que le résolveur local : le
constat **ne vient pas du réseau du poste**. Les sous-domaines restent
absents de la zone.

**Conséquence pour l'audit : inchangée.** Jit demeure inutilisable, la
substitution open source reste la seule voie, et aucun résultat de ce
dossier ne doit être présenté comme un résultat Jit. Comme le 5 novembre,
la cause (arrêt du service, migration vers Torq, configuration DNS
abandonnée) **n'est pas établie** : ces mesures constatent un état, elles ne
l'expliquent pas.

### Service de supervision tiers

- Selon le responsable de l’audit, `jit.io` est en panne **pour tous les
  utilisateurs depuis plus d’une semaine** d’après isitdownrightnow.
- Page relue le 5 novembre 2026
  ([isitdownrightnow.com/jit.io.html](https://www.isitdownrightnow.com/jit.io.html)) :
  « jit.io is down for us too ».
- La durée exacte de la panne n’est pas lisible dans le texte extrait de la
  page; elle repose sur l’observation du responsable.

## 2. Contexte : rachat par Torq

- Le **19 mai 2026**, Torq (plateforme d’automatisation de SOC) a annoncé le
  rachat de Jit, pour un montant non communiqué.
- Selon la presse, l’objectif est d’intégrer à la plateforme SOC de Torq le
  « graphe de contexte » IA de Jit. Ce n’est pas l’offre de sécurité
  applicative destinée aux développeurs.
- Les articles consultés ne disent pas ce que devient le produit AppSec
  autonome; l’un indique une intégration des capacités de Jit à Torq
  « dans les prochains mois ».
- **Aucune source consultée n’annonce l’arrêt du service.** Le lien entre
  le rachat et l’indisponibilité est une hypothèse.

Sources :

- [Annonce Torq — « Torq Acquires Jit… »](https://torq.io/news/torq-acquires-jit/).
  L’adresse indiquée au départ, `torq.io/blog/torq-acquires-jit`, n’a pas été
  retrouvée; l’annonce officielle trouvée est publiée dans la rubrique
  *news*.
- [SiliconANGLE, 19 mai 2026 — « Torq acquires AI security startup Jit… »](https://siliconangle.com/2026/05/19/torq-acquires-ai-security-startup-jit-add-context-graphs-soc-platform/).
- [Business Wire, communiqué du 19 mai 2026](https://www.businesswire.com/news/home/20260519044833/en/Torq-Acquires-Jit-to-Unleash-the-First-Enterprise-AI-SOC-Context-Graphand-Rewrite-the-Future-of-SecOps).
- [SC Media — « Torq acquires Jit.io… »](https://www.scworld.com/brief/torq-acquires-jit-io-to-enhance-ai-driven-security-operations).

Ces pages ont été consultées par un moteur de recherche le 5 novembre 2026;
leur contenu n’a pas été archivé.

## 3. Conséquences pour l’audit

| Élément prévu | Situation |
|---|---|
| Connexion de l’app GitHub Jit au fork | Impossible. Rien n’a été installé, aucune permission accordée, aucune donnée transmise à Jit. |
| Plan « Minimal Viable Security » | **Reproduit**, substitution validée par le professeur le 6 novembre 2026, par le workflow `.github/workflows/plan-jit-oss.yml` du fork, avec les outils que Jit documentait pour ce plan : Semgrep (SAST), OSV-Scanner (SCA), Gitleaks (secrets), KICS (IaC), Trivy (Dockerfile). |
| Fonctions propres à Jit | **Non reproduites** : backlog centralisé, déduplication et priorisation des constats entre outils, contexte d’exécution (« context graph »), PR de remédiation, contrôles de posture GitHub. |
| Export CSV du backlog | Remplacé par les SARIF (onglet Security du fork) et les JSON en artefacts, copiés dans `reports/plan-jit-oss/`. |

Les règles et versions exactes que Jit aurait appliquées ne sont pas
connues : la reproduction utilise les jeux de règles demandés
(`p/javascript`, `p/typescript`, `p/owasp-top-ten` pour Semgrep) et les
réglages par défaut des autres outils. Ses résultats ne doivent pas être
présentés comme des résultats Jit.
