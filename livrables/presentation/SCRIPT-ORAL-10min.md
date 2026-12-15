# Script oral — soutenance en 10 minutes

Présentation : `AuditTrivyJit.html` (15 diapos). **→ / espace** : avancer ·
**←** : reculer · **F** : plein écran · **S** : notes d'orateur.

Durée visée : **9 min 20 s**, ce qui laisse 40 s de marge. Le temps cumulé
est indiqué à droite de chaque titre : si vous êtes en retard, raccourcissez
les diapos 11 et 12.

Répartition : **Othmane** (diapos 1 à 6 et 12-13), **Youssef** (diapos 7 à 11 et 14).
La clôture se fait à deux.

---

## Partie 1 — Démarche (Othmane, ≈ 3 min 25)

### 01 · Page de garde — 0:20 *(cumul 0:20)*
> Bonjour. Nous sommes Othmane Aliouali et Youssef Ait Karroum, et nous
> présentons l'audit de sécurité applicative d'OWASP Juice Shop, réalisé
> dans le module Compliance et Gouvernance, sous l'encadrement du
> professeur Zineddine. Le fil conducteur : arriver à une décision de
> livraison que chacun peut vérifier.

### 02 · Sommaire — 0:15 *(0:35)*
> Le plan suit quatre parties : la démarche, les preuves et corrections,
> l'imprévu que nous avons rencontré avec Jit, puis la conformité et la
> décision.

### 03 · Problématique — 0:40 *(1:15)*
> Quand on scanne une application, l'outil renvoie une longue liste
> d'alertes. Mais une liste n'est pas une décision. Notre question est
> donc : **comment décider, preuves à l'appui, si une application peut être
> livrée ?** Nous l'avons découpée en trois sous-questions : que contient
> l'image ? Qu'est-ce qui est réellement exploitable ? Et faut-il livrer ou
> bloquer ?

### 04 · Cible et méthode — 0:40 *(1:55)*
> Notre cible est OWASP Juice Shop version 20.3.0, une application
> volontairement vulnérable. Nous l'avons figée par son empreinte, pour que
> tout le monde audite exactement la même image, et nous ne l'avons jamais
> exposée hors de notre machine. Le scanner est Trivy 0.76.0.
> La méthode tient en quatre verbes : détecter, prouver, corriger, décider.
> L'étape clé est **prouver** : c'est celle qu'aucun outil ne fait à notre
> place. Une sévérité élevée n'est pas une faille prouvée.

### 05 · 98 détections, 3 constats — 0:50 *(2:45)*
> Le scan initial a donné 98 détections : 11 critiques, 27 élevées.
> Premier filtre : on retire les doublons et on fusionne les identifiants
> qui désignent le même avis. Il reste 84 failles distinctes.
> Deuxième filtre, le plus important : pour chacune, nous avons posé trois
> questions. Le paquet est-il chargé à l'exécution ? La fonction vulnérable
> est-elle appelée ? L'attaquant peut-il l'atteindre ? À la fin, il reste
> **trois constats démontrés**. Les autres ne sont pas écartés : ils restent
> documentés comme risques résiduels.

### 06 · Trois constats prouvés — 0:40 *(3:25)*
> Les trois constats touchent la même chaîne : l'authentification par
> jetons JWT.
> **F-001**, critique : confusion d'algorithme. Le serveur accepte un jeton
> sans signature. C'est la CVE-2015-9235.
> **F-002**, critique : la clé privée qui signe les jetons est écrite en dur
> dans le code source, donc publique.
> **F-003**, élevée : les jetons n'expirent jamais.
> Ensemble, ils permettent de fabriquer un jeton administrateur qui ne
> périme jamais, sans aucun mot de passe.
> *(Passer la parole.)* Youssef va vous montrer les preuves.

---

## Partie 2 — Preuves et corrections (Youssef, ≈ 3 min 05)

### 07 · Prouver F-001 — 0:50 *(4:15)*
> Pour prouver F-001, nous avons écrit un script qui forge un jeton
> administrateur avec l'en-tête `alg: none`, donc sans signature, et
> l'envoie sur une route protégée.
> Sur la version d'origine, avec jsonwebtoken 0.4.0 : **HTTP 200**, le jeton
> est accepté et on lit le panier de l'administrateur.
> Sur notre version corrigée : **HTTP 401**, le jeton est refusé.
> C'est le même jeton, envoyé aux deux versions. Le script et ses
> résultats sont dans le dépôt : n'importe qui peut rejouer la preuve.

### 08 · Corriger sans casser — 0:45 *(5:00)*
> Les corrections ont été faites dans notre fork : algorithme RS256 imposé,
> clé fournie au démarrage au lieu d'être codée en dur, bibliothèques JWT
> mises à jour.
> Pour mesurer l'effet, nous avons scanné les deux images **avec la même
> base de vulnérabilités** : 124 détections avant, 105 après. 19 de moins,
> et aucune nouvelle. Le chiffre est 124 et non 98, parce que la base Trivy
> avait été mise à jour entre-temps.
> Et nous n'avons rien cassé : 417 tests serveur sur 417 et 545 tests d'API
> sur 545 passent.

### 09 · La CI bloque-t-elle vraiment ? — 0:45 *(5:45)*
> Corriger ne suffit pas : il faut empêcher le défaut de revenir. Nous avons
> ajouté un contrôle Trivy bloquant à chaque pull request.
> Mais un contrôle qu'on n'a jamais testé n'est qu'une intention. Le
> 6 novembre, nous avons ouvert une pull request qui réintroduisait la
> bibliothèque vulnérable. Le contrôle a détecté le CRITICAL, et quand nous
> avons tenté de fusionner, même avec le compte administrateur, GitHub a
> répondu **HTTP 405** : « 2 of 2 required status checks are failing ».
> Limite honnête : le propriétaire du dépôt peut retirer la protection.

### 10 · L'imprévu : Jit a disparu — 0:45 *(6:30)*
> Le sujet demandait aussi la plateforme Jit. Jit a été racheté en mai
> 2026. Le 4 novembre, ses domaines ne répondaient plus, et le 11 décembre
> la connexion sécurisée était refusée. Nous avons documenté ces mesures,
> datées et reproductibles.
> Nous avons alors reproduit son plan de sécurité avec les mêmes outils
> libres : Semgrep, OSV-Scanner, Gitleaks et KICS, dans notre CI. Ce que
> Jit ajoutait, comme la déduplication ou la priorisation, n'est pas
> reproduit. Et nous ne présentons **jamais** ces résultats comme des
> résultats Jit.

### 11 · Relier les constats aux référentiels — 0:35 *(7:05)*
> Chaque constat est rattaché aux référentiels. Exemple avec F-002, la clé
> codée en dur : CWE-321, OWASP Top 10 A02, exigence ASVS V6.4.1, mesure
> ISO 27001 A.8.28, et la règle de la DNSSI sur la gestion des clés. Le
> même défaut se lit dans cinq référentiels.
> *(Passer la parole.)*

---

## Partie 3 — Gouvernance et décision (Othmane, ≈ 1 min 20)

### 12 · Du contrôle à la gouvernance — 0:35 *(7:40)*
> Ce qui fait d'un audit un audit gouverné, c'est que chaque élément a une
> fonction : la CI bloquante est un contrôle préventif, le SBOM de 733
> composants assure la transparence de la chaîne, la décision de livraison
> est argumentée.
> Les 28 vulnérabilités déjà présentes sont des exceptions **datées** :
> chacune a un motif et expire le 31 décembre 2026. Après cette date, la CI
> échoue de nouveau et l'exception doit être revue.

### 13 · La décision de livraison — 0:45 *(8:25)*
> Nous appliquons les critères fixés avant le premier scan.
> En exposition réelle : **livraison bloquée**. Il reste des failles
> critiques sans authentification, comme les injections SQL, et une
> bibliothèque sans aucun correctif. Ce sont les défis voulus de Juice
> Shop : ce verdict est structurel, pas provisoire.
> Comme cible d'entraînement isolée : **acceptée sous conditions**.
> Exécution isolée, clé fournie par fichier, revue des exceptions avant le
> 31 décembre.

---

## Clôture (Youssef puis les deux, ≈ 55 s)

### 14 · Ce que nous n'avons pas fait — 0:30 *(8:55)* — Youssef
> Nous n'avons jamais pu connecter Jit. Le test d'intrusion se limite au
> JWT. La journalisation et la réponse aux incidents ne sont pas couvertes.
> Nous avons audité notre propre fork, donc l'audit n'est pas indépendant.
> Une limite déclarée vaut mieux qu'une conclusion fabriquée.

### 15 · Ce que nous retenons — 0:25 *(9:20)* — les deux
> **Othmane :** Quatre idées. Un scanner signale, il ne prouve pas. Un
> contrôle jamais éprouvé n'est pas un contrôle.
> **Youssef :** Une exception sans échéance est un risque oublié. Et la
> décision se juge au contexte, pas au nombre d'alertes.
> **Les deux :** Merci. Nous sommes prêts pour vos questions.

---

## Questions probables (réponses courtes)

| Question | Réponse |
|---|---|
| Pourquoi seulement 3 constats sur 98 ? | Les autres concernent du code non chargé ou non atteignable. Ils ne sont pas écartés : ils sont dans le registre des risques résiduels. |
| Pourquoi 124 et non 98 ? | La base Trivy a changé entre le 20 octobre et le 4 novembre. Pour comparer, nous avons scanné les deux images avec la même base. |
| Pourquoi ne pas corriger les injections SQL ? | Ce sont les défis pédagogiques de Juice Shop ; les corriger détruit l'application. C'est pourquoi la livraison réelle reste bloquée. |
| Votre CI est-elle contournable ? | Oui, par le propriétaire du dépôt. Elle protège d'une erreur, pas d'une volonté ; c'est déclaré dans les limites. |
| L'audit est-il indépendant ? | Non : nous avons audité et corrigé notre propre fork. Nos scripts permettent à un tiers de tout vérifier. |
| Pourquoi CVSS 9,1 et pas 9,8 comme la NVD ? | Nous n'avons observé aucun impact sur la disponibilité (A:N). La NVD note l'avis dans l'absolu. |
