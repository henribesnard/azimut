# Azimut — Spécification fonctionnelle et technique du backend

> **Démocratiquement vôtre.**
> Document de référence pour passer de la maquette (données *mock*) à une plateforme réelle : collecte des données, traitement éditorial, et calcul dynamique de **tous** les éléments affichés dans l'application.

*Statut : spécification v1 (MVP national Assemblée + Sénat). Les paramètres numériques (seuils, pondérations) sont des valeurs de départ à calibrer.*

---

## 1. Objectif et périmètre

La maquette affiche aujourd'hui des éléments calculés à la main : profil de valeurs sur 6 axes, taux d'accord avec chaque groupe, écart vote par vote, indices de loyauté et de participation, fil hebdo personnalisé. Ce document définit **d'où viennent réellement ces chiffres** et **comment ils se recalculent en continu**.

Le périmètre couvre :

1. La **collecte** des données publiques (Assemblée nationale, Sénat, référentiel des élus et des circonscriptions ; local en phase ultérieure).
2. Le **traitement** : normalisation, enrichissement éditorial (reformulation, arguments, thèmes), validation.
3. Le **calcul dynamique** de toutes les métriques de l'app, avec leurs formules.
4. La **répartition client / serveur** des calculs, dictée par le RGPD (les opinions politiques sont des données sensibles, art. 9).
5. L'**API**, l'**orchestration** des traitements, la **sécurité** et la **traçabilité méthodologique**.

Hors périmètre de ce document : l'UI mobile (couverte par la maquette), le marketing, le modèle économique.

---

## 2. Principes directeurs

| Principe | Conséquence d'architecture |
|---|---|
| **Confidentialité dès la conception** | Les données sensibles (réponses d'onboarding, positions de vote de l'utilisateur, profil de valeurs) **ne quittent pas l'appareil** par défaut. Les scores personnels sont calculés **côté client**. |
| **Séparation référentiel public / données personnelles** | Le serveur ne sert que des données **publiques** (votes, positions des élus, agrégats par groupe). Il ne stocke aucune opinion utilisateur en clair. |
| **Source unique de vérité, traçable** | Chaque donnée affichée remonte à une source open data identifiée (URL + empreinte), et chaque reformulation éditoriale est versionnée et signée. |
| **Calcul reproductible** | Toute métrique se recalcule à l'identique à partir des données brutes + d'une version de méthodologie figée. Aucune valeur « magique ». |
| **Neutralité auditable** | Les critères de sélection des votes mis en avant sont algorithmiques, documentés et publiés (page Méthodologie). |
| **Dégradation honnête** | Quand une donnée n'existe pas (vote à main levée, local non couvert), l'API renvoie un statut explicite plutôt qu'une approximation silencieuse. |

---

## 3. Architecture générale

Quatre plans logiques, du plus brut au plus proche de l'utilisateur.

```
┌────────────────────────────────────────────────────────────────────┐
│ 1. COLLECTE (workers planifiés)                                      │
│    Connecteurs AN · Sénat · Référentiel élus · (Local: scraping PDF) │
│        ↓ dépôt brut horodaté + empreinte (data lake / object store)  │
├────────────────────────────────────────────────────────────────────┤
│ 2. TRAITEMENT                                                        │
│    Normalisation/ETL → base relationnelle (référentiel + scrutins)   │
│    Enrichissement éditorial (reformulation, arguments, thèmes)       │
│    avec assistance IA + validation humaine (workflow de publication) │
├────────────────────────────────────────────────────────────────────┤
│ 3. CALCUL & AGRÉGATION (serveur)                                     │
│    Agrégats PUBLICS précalculés : positions de groupe par scrutin,   │
│    cohésion, participation, loyauté, score de saillance, fil hebdo.  │
├────────────────────────────────────────────────────────────────────┤
│ 4. API (REST/GraphQL)                                                │
│    Sert le référentiel + les agrégats publics au client.             │
│    Le client calcule en local : profil de valeurs, taux d'accord,    │
│    écart, alignement dans le temps.                                   │
└────────────────────────────────────────────────────────────────────┘
```

Pile recommandée (indicative) : ingestion en workers planifiés (cron/queue), stockage brut en object store, base **PostgreSQL** (relationnel + JSONB + extension géographique pour les contours de circonscriptions), API applicative, cache de lecture (CDN/edge) pour les ressources publiques immuables.

---

## 4. Modèle de données

### 4.1 Référentiel (public, évolution lente)

- **legislature** : `id`, `numero`, `date_debut`, `date_fin`.
- **groupe_politique** : `id`, `code` (UP, RD, AÉ, DS, GU, MS…), `libelle`, `couleur_hex`, `chambre`, `legislature_id`. *Couleurs neutres, non mappées sur de vrais partis.*
- **circonscription** : `id`, `type` (`legislative` | `senatoriale` | `communale`), `libelle`, `departement`, `contour` (géométrie), `code_insee`. *Permet le rattachement d'une adresse.*
- **elu** : `id`, `type` (`depute` | `senateur` | `maire` | `conseiller`), `nom`, `prenom`, `photo_url`, `actif`.
- **mandat** : `id`, `elu_id`, `circonscription_id`, `groupe_id`, `date_debut`, `date_fin`. *Historise les changements de groupe : un taux de loyauté ou de participation se calcule toujours par rapport au groupe **à la date du scrutin**.*

### 4.2 Législatif (public, factuel)

- **scrutin** : `id`, `chambre`, `numero`, `date`, `objet_brut`, `type_scrutin` (`public` | `autre`), `nominatif` (booléen), `resultat` (`adopte` | `rejete`), `n_pour`, `n_contre`, `n_abstention`, `n_non_votant`, `source_url`, `source_hash`, `dossier_url`.
- **vote_nominatif** : `scrutin_id`, `elu_id`, `position` (`pour` | `contre` | `abstention` | `non_votant`), `par_delegation` (booléen). *Présent uniquement pour les scrutins `nominatif = true`.*

> ⚠️ **Réserve de faisabilité.** Seuls les **scrutins publics** sont nominatifs. Les votes à main levée n'ont pas de `vote_nominatif`. Le modèle l'assume : tout calcul individuel d'élu ne porte que sur les scrutins nominatifs, et l'API l'indique.

### 4.3 Couche éditoriale (enrichissement, versionnée)

- **vote_card** : `id`, `scrutin_id`, `titre_reformule`, `resume_clair`, `ce_que_ca_change`, `statut` (`brouillon` | `en_revue` | `publie` | `corrige`), `version`, `auteur_id`, `relecteur_id`, `date_publication`, `methodo_version`.
- **argument** : `id`, `vote_card_id`, `sens` (`pour` | `contre`), `texte`, `source_url`, `ordre`. *2–3 par sens, sourcés, neutres.*
- **theme** : `id`, `libelle` (Logement, Climat, Santé, Justice, Pouvoir d'achat, Europe…), `icone`.
- **vote_theme** : `vote_card_id`, `theme_id`, `poids` (0–1).
- **axe** : `id`, `libelle` (Économie, Social, Écologie, Sécurité, Europe, Société).

### 4.4 Onboarding (public, versionné)

- **enjeu** : `id`, `position_texte` (« Plafonner les loyers dans les zones tendues »), `ordre`, `set_version`.
- **enjeu_axe** : `enjeu_id`, `axe_id`, `coefficient` ∈ [−1, 1]. *Charge de l'enjeu sur l'axe : voir §7.1. Le jeu d'enjeux et ses coefficients sont publiés dans la page Méthodologie.*

### 4.5 Agrégats publics précalculés (serveur)

- **groupe_position_scrutin** : `scrutin_id`, `groupe_id`, `n_pour`, `n_contre`, `n_abstention`, `n_present`, `position_signee` (∈ [−1, 1]), `cohesion`. *Recalculé après chaque ingestion.*
- **elu_stats** : `elu_id`, `legislature_id`, `n_scrutins_eligibles`, `participation`, `loyaute`, `date_calcul`.
- **scrutin_saillance** : `scrutin_id`, `score`, `composantes` (JSONB : serré, médiatique, structurant…), `methodo_version`.

### 4.6 Données utilisateur (minimisées côté serveur)

Stockées en clair sur le serveur **uniquement** ce qui est strictement nécessaire :

- **compte** : `id` (pseudonyme), `date_creation`, `circonscription_id` (rattachement, pas l'adresse précise), `consentements` (JSONB horodaté).
- **suivi** : `compte_id`, `elu_id`, `date`. *Pour pousser les notifications.*
- **action** : `compte_id`, `type` (`interpellation` | `petition` | `consultation`), `elu_id?`, `theme_id?`, `date`. *Journalisé a minima ; le contenu du message n'est pas conservé.*

### 4.7 Données sensibles (locales / chiffrées, jamais en clair côté serveur)

Sur l'appareil (et, en option, sauvegardées chiffrées de bout en bout) :

- `reponse_enjeu` : `enjeu_id` → `reponse` (`pour` | `contre` | `neutre` | `sans_avis`).
- `profil_valeurs` : `axe_id` → score 0–100.
- `position_vote` : `vote_card_id` → `position` (`pour` | `pas_daccord` | `nuance`), `date`.
- `accord_snapshot` : séries temporelles d'alignement par groupe et par élu (pour le graphe « Mon Azimut »).

> L'adresse saisie à la localisation est utilisée **sur l'appareil** pour résoudre la circonscription via l'API de géocodage ; seul l'`id` de circonscription (granularité acceptable) remonte au serveur. L'adresse brute n'est pas conservée.

---

## 5. Stratégie de collecte des données

### 5.1 Sources et cadence

| Source | Format | Contenu exploité | Cadence | Statut MVP |
|---|---|---|---|---|
| **Assemblée nationale — open data** (Licence Ouverte) | XML / JSON | Scrutins publics (résultats + votes nominatifs), dossiers, acteurs, organes (groupes), mandats | Quotidienne (jours de séance) + rattrapage | ✅ |
| **Sénat — open data** | XML / JSON / CSV | Scrutins publics nominatifs (depuis 2006), sénateurs, groupes | Quotidienne | ✅ |
| **Référentiel élus / groupes** | Open data des chambres | Identités, rattachements, changements de groupe | Hebdomadaire + événementiel (remaniement, démission) | ✅ |
| **Découpage des circonscriptions** | Données géographiques publiques | Contours, rattachement adresse → circonscription | Ponctuel (rarement modifié) | ✅ |
| **Collectivités locales** (PV de séance) | **PDF non structuré**, dispersés | Délibérations, votes nominatifs *quand* scrutin public | Manuelle / pilote, ville par ville | 🔜 Phase 3 |

### 5.2 Pipeline d'ingestion (national)

Chaque connecteur suit le même cycle, idempotent et auditable :

1. **Acquisition.** Téléchargement de la ressource source. On enregistre l'URL, la date de récupération et une **empreinte** (`source_hash`) du contenu brut.
2. **Détection de delta.** Si l'empreinte est inchangée, on s'arrête (pas de retraitement). Sinon on dépose le brut horodaté dans l'object store (conservation de l'historique des sources).
3. **Parsing & validation de schéma.** Lecture XML/JSON → objets typés. Toute anomalie de schéma (champ manquant, valeur hors énumération) lève une alerte et **n'écrase pas** les données valides existantes.
4. **Normalisation.** Mappage vers le modèle interne : un scrutin AN et un scrutin Sénat deviennent la même entité `scrutin`, les positions sont normalisées sur l'énumération `pour/contre/abstention/non_votant`.
5. **Réconciliation des identités.** Rattachement des votes nominatifs aux `elu` via les identifiants stables des chambres ; gestion des homonymies et des changements de groupe (on lie au `mandat` actif à la date du scrutin).
6. **Chargement transactionnel.** Écriture en base ; un scrutin n'est visible (`publie`) qu'une fois complet et cohérent (somme des positions = effectif attendu, résultat cohérent).
7. **Déclenchement aval.** Émission d'un événement « nouveau scrutin ingéré » qui réveille le recalcul des agrégats (§6.3) et le pipeline éditorial (§6).

### 5.3 Pipeline local (phase 3, ville par ville)

Chantier de collecte distinct, sans flux centralisé :

1. **Repérage & scraping** des PV publiés (obligation de publication depuis juillet 2022).
2. **OCR / extraction de structure** sur PDF.
3. **Extraction assistée par IA** : repérage des délibérations, du sens du vote, et — *uniquement* quand le PV mentionne un scrutin public nominatif — du vote par élu. Sortie structurée vers le modèle `scrutin` / `vote_nominatif` avec un drapeau `provenance = local_extrait`.
4. **Validation humaine obligatoire** avant publication (fiabilité de l'OCR insuffisante pour publier sans relecture).
5. **Couverture explicite.** Tant qu'une commune n'est pas traitée, l'app affiche « Maire / conseil municipal — bientôt » plutôt qu'un vide ambigu.

---

## 6. Traitement et enrichissement éditorial

Les données brutes ne sont pas affichables telles quelles : `objet_brut` est juridique et illisible. La couche éditoriale produit le contenu lisible de l'app, sous contrôle de neutralité.

### 6.1 Chaîne de production d'une *vote_card*

1. **Pré-rédaction assistée (IA).** À partir de l'`objet_brut`, du dossier législatif et des sources, un modèle propose : un `titre_reformule` neutre, un `resume_clair`, l'encart `ce_que_ca_change`, des `argument` pour/contre **sourcés**, et un pré-étiquetage en `theme` et en `axe`.
2. **Validation humaine.** Un relecteur vérifie l'exactitude, la neutralité du ton, l'équilibre pour/contre, la qualité des sources. Il édite librement. La proposition IA n'est jamais publiée automatiquement.
3. **Publication versionnée.** La carte passe `publie` avec une `version`, un `auteur_id`, un `relecteur_id`, une `methodo_version` et un horodatage. Toute correction crée une nouvelle version (historique conservé).

### 6.2 Étiquetage thématique et axiologique

- `vote_theme` : un vote peut porter plusieurs thèmes avec un poids (un texte « logement + pouvoir d'achat »).
- Le rattachement aux **axes** (Économie, Social…) alimente la personnalisation du fil (§7.6) et, optionnellement, un enrichissement du profil (§7.1, variante).

### 6.3 Recalcul des agrégats publics

À chaque scrutin nominatif ingéré, le serveur (re)calcule et persiste :

- **groupe_position_scrutin** pour chaque groupe (§7.3).
- **elu_stats** (participation, loyauté) pour les élus concernés (§7.4–7.5).
- **scrutin_saillance** (§7.7).

Ces agrégats sont **publics** et **anonymes** : ils ne dépendent d'aucun utilisateur. Ils sont donc fortement mis en cache.

---

## 7. Calcul dynamique de tous les éléments de l'application

C'est le cœur de la spécification. Chaque écran de la maquette est ici relié à une formule reproductible. Sauf mention contraire, les calculs portant sur l'utilisateur s'exécutent **côté client** (§8).

Conventions de notation des positions sur un axe numérique commun **s ∈ [−1, +1]** :

| Position | Valeur `s` |
|---|---|
| Pour / Plutôt pour | +1 |
| Contre / Pas d'accord / Plutôt contre | −1 |
| Nuancé / Neutre / Abstention | 0 |
| Sans avis / Non-votant / Absent | *exclu du calcul* |

### 7.1 Profil de valeurs (radar 6 axes)

**Écran concerné :** « Résultat — profil de valeurs ».

Chaque enjeu *i* de l'onboarding porte, pour chaque axe *j*, un coefficient `a_ij ∈ [−1, 1]` (table `enjeu_axe`). Le signe indique le sens : un coefficient positif signifie que répondre « pour » à cet enjeu pousse l'axe *j* vers le haut.

Soit `r_i ∈ {+1, 0, −1}` la réponse de l'utilisateur (les « sans avis » sont exclus). Pour l'axe *j* :

```
Score brut :        S_j = Σ_i ( a_ij · r_i )            (sur les i répondus)
Normalisation :     N_j = S_j / Σ_i |a_ij|     ∈ [−1, 1]
Score affiché :     V_j = round( 50 + 50 · N_j )  ∈ [0, 100]
```

- **50 = position neutre** ; au-dessus = plus marqué dans le sens de l'axe, en dessous = à l'opposé.
- Si l'utilisateur a trop de « sans avis » sur un axe (couverture insuffisante, ex. `Σ|a_ij| < seuil`), l'axe est affiché en « non déterminé » plutôt qu'avec une valeur trompeuse.

*Exemple cohérent avec la maquette : le profil de Camille (Économie 45, Social 72, Écologie 80, Sécurité 50, Europe 65, Société 70) correspond à un jeu de réponses produisant ces `N_j`.* Le mapping `enjeu_axe` complet est publié dans la page Méthodologie — c'est ce qui rend le profil **explicable** (« pourquoi suis-je à 80 en écologie ? »).

> **Variante d'enrichissement continu (optionnelle).** Le profil peut « vivre » après l'onboarding : chaque fois que l'utilisateur vote dans le fil, sa position alimente les axes du vote (via les coefficients `scrutin → axe`), avec un poids moindre que l'onboarding. À activer seulement si l'on assume que le profil bouge dans le temps.

### 7.2 Taux d'accord avec mon élu·e

**Écrans concernés :** « l'écart », « Fiche élu ».

Pour chaque vote *v* où **l'utilisateur a une position** `s_u(v)` **et l'élu une position exprimée** `s_e(v)` (non-votant exclu), on définit l'accord :

```
a(v) = 1 − | s_u(v) − s_e(v) | / 2        ∈ [0, 1]
```

Ce qui donne, en clair :

| Utilisateur \ Élu | Pour | Contre | Abstention |
|---|---|---|---|
| **Pour** | 1.0 | 0.0 | 0.5 |
| **Pas d'accord** | 0.0 | 1.0 | 0.5 |
| **Nuancé** | 0.5 | 0.5 | 1.0 |

Taux d'accord cumulé sur l'ensemble des votes éligibles *E* :

```
Accord_élu = ( Σ_{v ∈ E} w(v) · a(v) ) / ( Σ_{v ∈ E} w(v) ) × 100
```

`w(v)` est un poids (par défaut 1). On peut le moduler (votes récents, votes sur les thèmes du profil) **si et seulement si** la règle de pondération est documentée publiquement. *Dans la maquette : Camille ↔ Hélène Marchand = 61 %.*

**Mise à jour incrémentale (écran « l'écart »).** À chaque nouveau vote, inutile de tout recalculer : on tient un numérateur et un dénominateur cumulés et on ajoute `w(v)·a(v)` et `w(v)`. L'écran « l'écart » montre alors l'accord du vote courant **et** le taux cumulé rafraîchi.

### 7.3 Taux d'accord avec un groupe

**Écrans concernés :** « l'écart » (jauges), « Mon Azimut », « Comparer les groupes ».

Plutôt que de réduire un groupe à un vote majoritaire binaire, on utilise sa **position signée**, qui tient compte des groupes divisés. Pour un scrutin *v* et un groupe *g* :

```
position_signee(g, v) = ( n_pour − n_contre ) / ( n_pour + n_contre )   ∈ [−1, 1]
cohesion(g, v)        = | position_signee |                              ∈ [0, 1]
```

(`n_pour`, `n_contre` = membres du groupe ayant exprimé un vote ; agrégat `groupe_position_scrutin`, précalculé serveur.)

L'accord utilisateur ↔ groupe sur le vote, puis cumulé :

```
a_g(v)   = 1 − | s_u(v) − position_signee(g, v) | / 2     ∈ [0, 1]
Accord_g = ( Σ_v w(v) · a_g(v) ) / ( Σ_v w(v) ) × 100
```

Un groupe très divisé (position proche de 0) produit naturellement des accords proches de 0,5 : c'est voulu et honnête. *Dans la maquette : AÉ 78 %, GU 71 %, UP 58 %, DS 34 %, RD 41 %, MS 22 %.*

### 7.4 Taux de participation d'un élu

**Écran concerné :** « Fiche élu ». Agrégat **public**, précalculé serveur (`elu_stats`).

```
Participation = ( scrutins où l'élu a exprimé un vote : pour|contre|abstention )
              / ( scrutins publics éligibles pendant son mandat )
              × 100
```

« Éligible » = scrutins publics survenus entre `date_debut` et `date_fin` du mandat. Les `non_votant` ne comptent pas au numérateur. *Maquette : Hélène Marchand 82 %.*

### 7.5 Indice de loyauté au groupe

**Écran concerné :** « Fiche élu ». Agrégat **public** (`elu_stats`).

Sur les scrutins où **l'élu a voté** et où **son groupe a une position majoritaire claire** (`cohesion ≥ τ`, ex. τ = 0,5) :

```
aligné(v) = 1 si sign(s_élu(v)) == sign(position_signee(groupe, v)) sinon 0
Loyauté   = ( Σ_v aligné(v) ) / ( nombre de scrutins éligibles ) × 100
```

On évalue toujours par rapport au groupe **à la date du scrutin** (via `mandat`). *Maquette : Hélène Marchand 91 %.*

### 7.6 L'écart (par vote)

**Écran concerné :** « l'écart » — le cœur émotionnel du produit.

Pour le vote courant, on calcule :

- L'**alignement catégoriel** utilisateur ↔ élu, dérivé de `a(v)` :
  `a(v) = 1` → *aligné* ; `a(v) = 0` → *en désaccord* ; `a(v) = 0.5` → *nuance*.
- Le **rafraîchissement** des taux cumulés (§7.2 et §7.3) après prise en compte de ce vote.

La représentation « ma position vs celle de mon élu » est donc directement la paire `(s_u(v), s_e(v))`, et les jauges affichent les `Accord_g` mis à jour.

### 7.7 Sélection et personnalisation du fil hebdo

**Écran concerné :** « Accueil / fil hebdo ». Calcul en deux temps : un **score de saillance public** (serveur), puis un **score de pertinence personnel** (client).

**(a) Saillance** (`scrutin_saillance`, serveur, public, documentée) — pourquoi un vote « mérite » d'être mis en avant, indépendamment de l'utilisateur :

```
saillance(v) = β1 · serré(v)          // résultat marginal = plus notable
             + β2 · structurant(v)     // importance du texte (PJL majeur…)
             + β3 · couverture(v)      // intensité médiatique objectivée
             + β4 · fraîcheur(v)        // récence
```

Chaque composante est normalisée [0,1] ; les `β` et leur justification sont **publiés** (page Méthodologie). C'est le garde-fou anti-éditorialisation.

**(b) Pertinence personnelle** (client) — combine la saillance et l'adéquation au profil et au territoire :

```
pertinence(u, v) = α1 · saillance(v)
                 + α2 · adéquation_thème(profil_u, thèmes_v)
                 + α3 · pertinence_locale(circo_u, v)
                 − α4 · déjà_vu(u, v)
```

**Sélection finale** : 2–3 votes/semaine, avec **contraintes d'équilibre** appliquées avant l'affichage — pas plus d'un vote par thème dominant, et présence de désaccords argumentés (éviter la bulle). Ces contraintes sont, elles aussi, documentées.

### 7.8 Alignement dans le temps (« Mon Azimut »)

**Écran concerné :** « Mon Azimut » (graphe d'évolution).

À chaque vote ajouté, le client enregistre un point `accord_snapshot` : `(date, groupe → Accord_g, élu → Accord_élu)`. La courbe est donc la série de ces snapshots cumulés. Comme tout est local, l'historique reste sur l'appareil (sauvegarde chiffrée optionnelle).

### 7.9 Synthèse : où vit chaque chiffre

| Élément affiché | Calculé par | Public ? | Source |
|---|---|---|---|
| Profil de valeurs (radar) | Client | Non (sensible) | Réponses d'onboarding + `enjeu_axe` |
| Taux d'accord ↔ élu | Client | Non | Positions locales + `vote_nominatif` |
| Taux d'accord ↔ groupe | Client | Non | Positions locales + `groupe_position_scrutin` |
| Écart par vote | Client | Non | idem |
| Alignement dans le temps | Client | Non | snapshots locaux |
| Participation | Serveur | **Oui** | `vote_nominatif` |
| Loyauté | Serveur | **Oui** | `vote_nominatif` + `groupe_position_scrutin` |
| Position/cohésion de groupe | Serveur | **Oui** | `vote_nominatif` |
| Saillance d'un vote | Serveur | **Oui** | scrutin + signaux objectivés |
| Reformulation, arguments, thèmes | Serveur (éditorial) | **Oui** | `vote_card` |

---

## 8. Répartition client / serveur (modèle de confidentialité)

La ligne de partage découle directement de l'art. 9 du RGPD : **rien de ce qui révèle une opinion politique ne transite ni ne se stocke en clair côté serveur.**

- Le **serveur** est une bibliothèque de faits publics : votes, positions des élus, agrégats par groupe, contenus éditoriaux. Il ignore tout des opinions de l'utilisateur.
- Le **client** télécharge les faits publics pertinents (votes de l'élu suivi, agrégats des groupes) et **calcule localement** profil, taux d'accord, écart et historique.
- **Sauvegarde / multi-appareils (option).** Chiffrement de bout en bout : le serveur ne stocke que du *chiffré* qu'il ne peut pas lire ; la clé reste chez l'utilisateur.
- **Localisation.** L'adresse est géocodée pour résoudre la circonscription ; seul l'`id` de circonscription remonte. L'adresse brute n'est pas conservée.

Avantage produit : la page « Confidentialité & méthodologie » de la maquette devient **vraie** — « votre profil est calculé sur votre téléphone » est une garantie architecturale, pas une promesse.

---

## 9. API (principaux points d'entrée)

API de **lecture publique** majoritaire (fortement cachable), plus quelques écritures minimales pour le compte.

**Référentiel & contenus (public, lecture)**
- `GET /elus/{id}` — fiche : identité, groupe, `participation`, `loyaute`.
- `GET /circonscriptions/resolve?lat&lng` — résout une circonscription (appelé après géocodage local) → renvoie l'`id` et les élus rattachés (`député`, `sénateurs`).
- `GET /votes?theme&since&circo` — liste de `vote_card` publiées, filtrables.
- `GET /votes/{id}` — détail : reformulation, `ce_que_ca_change`, arguments pour/contre sourcés, résultat, **répartition par groupe**, et le vote de l'élu si fourni en paramètre.
- `GET /votes/{id}/nominatif?elu_id` — position d'un élu sur un scrutin (donnée publique).
- `GET /groupes/{id}/positions?since` — agrégats `groupe_position_scrutin` (alimente les taux d'accord côté client).
- `GET /enjeux?set_version` — jeu d'enjeux d'onboarding + coefficients `enjeu_axe`.
- `GET /feed?circo&profil_hash` — *graine* du fil hebdo : renvoie les votes candidats + leur saillance ; le tri personnalisé final se fait côté client (le profil ne quitte pas l'appareil). À défaut, le profil est résumé en signaux non sensibles côté client avant requête.
- `GET /methodologie` — coefficients, seuils, `methodo_version` : tout ce qui rend les calculs auditables.

**Compte (écriture minimale, authentifiée)**
- `POST /compte` — crée un compte pseudonyme ; stocke `circonscription_id` + consentements.
- `POST /suivi` / `DELETE /suivi/{elu_id}` — gérer les élus suivis (pour les notifications).
- `POST /action` — journalise une action (type seulement, pas le contenu du message).
- `POST /sauvegarde` *(option E2EE)* — dépose un blob chiffré opaque.

**Garanties transverses** : versionnement (`methodo_version`, `version` de carte) exposé dans les réponses ; statut explicite quand une donnée n'existe pas (`nominatif_indisponible`, `local_non_couvert`) ; pagination et `ETag`/cache sur tout le public.

---

## 10. Orchestration et jobs planifiés

| Job | Déclenchement | Rôle |
|---|---|---|
| **Ingestion AN / Sénat** | Planifié (jours de séance) + rattrapage nocturne | §5.2 |
| **Recalcul agrégats** | Événementiel (nouveau scrutin) | `groupe_position_scrutin`, `elu_stats`, `scrutin_saillance` |
| **Sync référentiel élus** | Hebdomadaire + événementiel | Changements de groupe, départs, arrivées |
| **Pré-rédaction éditoriale** | Événementiel (nouveau scrutin saillant) | Brouillon IA → file de relecture |
| **Calcul du fil hebdo** | Hebdomadaire | Sélection des candidats + contraintes d'équilibre |
| **Notifications** | Hebdomadaire + événementiel (élu suivi qui vote) | « Votre récap est prêt » |
| **Pipeline local** | Manuel / par lot, par ville | §5.3 |

Tous les jobs sont **idempotents** (rejouables sans effet de bord) et **observables** (journal d'exécution, métriques, alertes).

---

## 11. RGPD, sécurité et neutralité

- **Base légale & consentement.** Le traitement des opinions politiques (art. 9) repose sur le **consentement explicite**, granulaire et révocable, recueilli avant tout calcul de profil.
- **Minimisation.** Côté serveur : pseudonyme, circonscription, consentements, suivis, types d'action. Rien d'autre. Aucune opinion en clair.
- **Calcul local par défaut**, sauvegarde chiffrée de bout en bout en option.
- **Droits.** Export et suppression : le serveur n'ayant pas les données sensibles, l'essentiel de la suppression est local et immédiat ; la suppression côté serveur efface compte, suivis et actions.
- **Hébergement souverain** des données et traitements.
- **Sécurité.** Chiffrement en transit et au repos ; secrets gérés hors code ; accès éditorial tracé (qui a publié/modifié quelle carte) ; séparation des rôles.
- **Neutralité auditable.** Page Méthodologie publique exposant : jeu d'enjeux + coefficients `enjeu_axe`, formules de saillance et leurs `β`, seuils (τ de loyauté…), contraintes d'équilibre du fil, et l'historique versionné des cartes. Tout chiffre de l'app doit pouvoir être justifié à partir de ces éléments.

---

## 12. Qualité, observabilité, tests

- **Cohérence des scrutins.** Contrôle à l'ingestion : somme des positions = effectif attendu ; résultat (`adopté`/`rejeté`) cohérent avec les comptes. Un scrutin incohérent reste `en_revue`, non publié.
- **Reproductibilité.** Tests dédiés rejouant des scrutins de référence et vérifiant que participation, loyauté, positions de groupe retombent sur des valeurs attendues.
- **Tests des formules.** Jeux de cas couvrant toutes les combinaisons utilisateur×élu (table §7.2), les groupes divisés (position proche de 0), les axes « non déterminés », les abstentions et non-votants.
- **Tests de non-régression méthodologique.** Un changement de `methodo_version` doit être explicite et daté ; les anciens calculs restent reproductibles.
- **Observabilité.** Métriques d'ingestion (fraîcheur des données, deltas détectés, erreurs de schéma), de calcul (durées, files de relecture), et d'API (latence, taux de cache).
- **Qualité éditoriale.** Indicateurs d'équilibre (ratio arguments pour/contre, diversité thématique du fil), revue régulière de neutralité.

---

## 13. Phasage technique

Aligné sur la feuille de route produit du concept.

1. **MVP national.** Ingestion AN + Sénat ; référentiel élus/circonscriptions ; couche éditoriale + validation ; agrégats publics (participation, loyauté, positions de groupe, saillance) ; API publique ; calcul client (profil, accords, écart). Couvre tous les écrans de la maquette en données réelles.
2. **Rétention & social léger.** Historique d'alignement (« Mon Azimut »), comparaison de groupes, interpellation, sauvegarde E2EE optionnelle, notifications hebdo.
3. **Local pilote.** Pipeline PDF → votes structurés, ville par ville, avec validation humaine et couverture explicite.
4. **Pédagogie.** Export de jeux de données anonymisés / agrégés pour l'usage scolaire et média.

---

## 14. Récapitulatif : de la maquette au backend

| Élément *mock* de la maquette | Devient, en production |
|---|---|
| Profil de Camille (45/72/80/50/65/70) | `V_j = 50 + 50·N_j` à partir des réponses d'onboarding et de `enjeu_axe` (§7.1) — calcul **local** |
| Accord avec les groupes (AÉ 78 %…) | `Accord_g` à partir des positions locales et de `groupe_position_scrutin` (§7.3) — **local** |
| Accord avec Hélène Marchand (61 %) | `Accord_élu` (§7.2) — **local** |
| Participation 82 %, loyauté 91 % | `elu_stats`, agrégats **publics** précalculés (§7.4–7.5) |
| 6 votes reformulés + résultat + vote de l'élu | `vote_card` + `argument` + `vote_nominatif`, issus de l'open data et de l'éditorialisation (§5–6) |
| Fil hebdo « 3 cartes » | saillance publique × pertinence personnelle, sous contraintes d'équilibre (§7.7) |
| « Données fictives — démo » | Données réelles AN/Sénat, traçables à la source, sous réserve « scrutins publics nominatifs » |

---

*Spécification de référence — paramètres numériques (β, α, τ, seuils de couverture d'axe) à calibrer empiriquement avant lancement. Toute métrique affichée doit rester reproductible à partir des données brutes et de la `methodo_version` en vigueur.*

**Démocratiquement vôtre.**
