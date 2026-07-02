# Spécification : Résolution Adresse → Circonscription → Élus

## 1. Objectif

Permettre à chaque utilisateur d'Azimut de saisir son adresse postale et d'obtenir automatiquement la liste de ses élus (député + sénateurs) rattachés à sa circonscription. L'adresse reste sur l'appareil de l'utilisateur (RGPD) ; seules les coordonnées GPS sont transmises au backend pour résolution.

---

## 2. État actuel

### Ce qui existe

| Composant | État | Fichier |
|-----------|------|---------|
| Modèle `Circonscription` | OK — champs `type`, `libelle`, `departement`, `code_insee`, `contour` | `models/referentiel.py` |
| Modèle `Mandat` | OK — lie `elu_id` ↔ `circonscription_id` ↔ `groupe_id` | `models/referentiel.py` |
| Endpoint `GET /circonscriptions/resolve` | MVP — prend `lat`/`lng`, retourne `{circonscription, elus[]}` | `api/circonscriptions.py` |
| Service `geo.py` | MVP — appelle `geo.api.gouv.fr/communes` pour obtenir le département, puis cherche la 1ère circonscription du département | `services/geo.py` |
| Ingestion référentiel AN | Partiel — ne charge que `nom`/`prenom` des députés, **pas** les mandats ni les circonscriptions | `ingestion/referentiel.py` |
| Écran `Localisation.jsx` | Statique — adresse "12 rue des Tilleuls" et "2e circ. du Val-Fleuri" hardcodées | `app/src/screens/Localisation.jsx` |
| Seed demo | 1 seule circo fictive "Val-Fleuri" (département "99") | `seed/seed_demo.py` |

### Ce qui manque

1. **Données de circonscriptions réelles** — la base ne contient qu'une circo fictive
2. **Ingestion des mandats** — le connecteur AN ne crée pas de `Mandat` (ni circo, ni groupe)
3. **Résolution géographique précise** — le service `geo.py` ne résout qu'au niveau département (1 seule circo retournée), pas au niveau de la circonscription législative exacte
4. **Données sénatoriales** — aucun connecteur de référentiel pour les sénateurs
5. **Frontend géolocalisé** — pas de saisie d'adresse, pas d'appel à `/circonscriptions/resolve`

---

## 3. Sources de données externes

### 3.1 Référentiel des circonscriptions législatives

**Source** : Assemblée nationale — Open Data
**URL** : `https://data.assemblee-nationale.fr/static/openData/repository/17/amo/tous_acteurs_mandats_organes_xi_legislature/AMO10_deputes_actifs_mandats_actifs_organes_divR.json.zip`
**Format** : JSON (archive ZIP)
**Contenu** : Organes de type `CIRCO` avec code département + numéro de circonscription
**Fréquence de mise à jour** : À chaque remaniement ou élection partielle
**Licence** : Licence Ouverte / Open Licence v2.0

**Alternative pour les contours géographiques** :
**URL** : `https://www.data.gouv.fr/fr/datasets/contours-des-circonscriptions-legislatives/`
**Format** : GeoJSON
**Contenu** : Polygones des 577 circonscriptions législatives avec code département + numéro

### 3.2 Référentiel des circonscriptions sénatoriales

Les sénateurs sont élus au niveau départemental (pas de subdivision infra-départementale).
**Règle** : 1 département = 1 circonscription sénatoriale. Tous les sénateurs d'un département sont rattachés à la même circonscription.

**Source** : Sénat — Open Data
**URL** : `https://data.senat.fr/data/senateurs/ODSEN_GENERAL.json`
**Format** : JSON
**Contenu** : Liste des sénateurs avec département d'élection

### 3.3 Géocodage d'adresses

**Source** : Base Adresse Nationale (BAN) — API Adresse
**URL** : `https://api-adresse.data.gouv.fr/search/?q={adresse}&limit=1`
**Format** : GeoJSON (FeatureCollection)
**Contenu** : Coordonnées GPS, code commune (INSEE), code département
**Limite** : 50 req/s/IP (pas de clé API nécessaire)
**Licence** : Licence Ouverte v2.0

### 3.4 Résolution coordonnées → commune

**Source** : API Géo (déjà configurée dans `config.py`)
**URL** : `https://geo.api.gouv.fr/communes?lat={lat}&lon={lng}&fields=code,codeDepartement&limit=1`
**Usage actuel** : `services/geo.py` l'appelle déjà
**Limite** : Pas de limite documentée

### 3.5 Résolution commune → circonscription législative

**Source** : API Géo — Découpage administratif
**URL** : `https://geo.api.gouv.fr/communes/{code_insee}?fields=codeCirconscriptionLegislative`
**Format** : JSON — retourne `codeDepartement` + `codeCirconscriptionLegislative` (ex: `"01"` → 1ère circo)
**Point clé** : C'est cette API qui fournit le chaînon manquant entre une adresse et la circonscription législative exacte.

---

## 4. Modèle de données — Modifications

### 4.1 Table `circonscription` — Aucune modification de schéma

Le schéma actuel suffit. Champs utilisés :

| Champ | Usage |
|-------|-------|
| `id` (UUID) | Clé primaire |
| `type` | `LEGISLATIVE` ou `SENATORIALE` |
| `libelle` | Ex: "1ère circ. du Ain" |
| `departement` | Code département (ex: "01", "2A", "75") |
| `code_insee` | Numéro de la circo dans le département (ex: "01" pour 1ère). Pour les sénat. : `NULL` |
| `contour` | GeoJSON du polygone (optionnel, pour affichage carte) |

### 4.2 Volumétrie cible

| Type | Nombre | Commentaire |
|------|--------|-------------|
| Circonscriptions législatives | 577 | Métropole + Outre-mer + Français de l'étranger |
| Circonscriptions sénatoriales | ~100 | 1 par département (≈ même que les départements) |
| Députés | 577 | 1 par circo législative |
| Sénateurs | 348 | Répartis par département |
| Mandats | ~925 | 577 + 348 |

---

## 5. Pipeline d'ingestion

### 5.1 Nouveau connecteur : `CirconscriptionsConnector`

**Fichier** : `backend/app/ingestion/circonscriptions.py`

Responsabilité : Créer les 577 + ~100 circonscriptions en base.

#### Source pour les circos législatives

Récupérer les organes de type `CIRCO` depuis l'open data AN, ou plus simplement générer les 577 circos à partir de la table officielle de répartition par département :

```
Ain (01) : 5 circos → "1ère circ. du Ain", ..., "5e circ. du Ain"
Aisne (02) : 5 circos
...
Paris (75) : 18 circos
...
```

**Alternative pragmatique** : Utiliser l'endpoint `https://geo.api.gouv.fr/departements?fields=code,nom` pour lister les départements, puis le décret de répartition des sièges pour connaître le nombre de circos par département.

#### Étapes du pipeline

1. **Acquire** : Télécharger la liste des départements + la table de répartition des sièges
2. **Parse** : Extraire `(departement, numero_circo)` pour chaque circo législative
3. **Normalize** : Générer le libellé ("Nème circ. du {Département}")
4. **Load** : Upsert dans `circonscription` (clé : `type` + `departement` + `code_insee`)

#### Circos sénatoriales

Créer 1 circo sénatoriale par département :
- `type = SENATORIALE`
- `libelle = "Sénat — {Nom département}"`
- `departement = code`
- `code_insee = NULL`

### 5.2 Extension du connecteur : `ReferentielANConnector`

**Fichier** : `backend/app/ingestion/referentiel.py`

Modifications requises :

1. **Parser les mandats** dans `parse_an_acteur` :
   - Extraire `mandats.mandat[]` du JSON AN
   - Pour chaque mandat actif : `organeRef` (groupe), `election.lieu.numCirco`, `election.lieu.departement`
   - Stocker dans un nouveau `ParsedMandatAN` (le dataclass existe déjà dans `parsers/an_acteur.py`)

2. **Charger les mandats** dans `load()` :
   - Pour chaque acteur, après avoir créé/trouvé l'`Elu` :
   - Trouver la `Circonscription` par `(departement, code_insee=numCirco, type=LEGISLATIVE)`
   - Trouver le `GroupePolitique` par `source_uid` correspondant à l'`organeRef`
   - Créer le `Mandat` avec les bonnes FK

3. **Charger les groupes** : Le connecteur AN fournit aussi les organes de type `GP` (groupes politiques). Les parser et les insérer dans `groupe_politique` avec `source_uid = "an:{uid}"`.

### 5.3 Nouveau connecteur : `ReferentielSenatConnector`

**Fichier** : `backend/app/ingestion/referentiel_senat.py`

#### Source

`https://data.senat.fr/data/senateurs/ODSEN_GENERAL.json`

#### Données à extraire par sénateur

- `MatriculeSenateur` → `source_uid = "senat:{matricule}"`
- `NomUsuelSenateur` → `nom`
- `PrenomUsuelSenateur` → `prenom`
- `CircElSenateur` → département d'élection → FK vers circo sénatoriale
- `GrpPolSenateur` → code groupe → FK vers `groupe_politique`

#### Groupes politiques sénatoriaux

Créer les groupes du Sénat (`chambre = SENAT`) à partir des groupes distincts trouvés dans les données.

Le code couleur peut être :
- Extrait d'un mapping statique (les groupes sénatoriaux changent peu)
- Ou fixé par défaut puis ajusté manuellement

### 5.4 Ordre d'exécution du pipeline

```
1. CirconscriptionsConnector     → 577 + ~100 circos
2. ReferentielANConnector        → ~577 députés + mandats + groupes AN
3. ReferentielSenatConnector     → ~348 sénateurs + mandats + groupes Sénat
4. ScrutinANConnector            → scrutins AN (existant)
5. ScrutinSenatConnector         → scrutins Sénat (existant)
```

Les connecteurs 2 et 3 dépendent du 1 (FK vers `circonscription`).

---

## 6. Service de résolution géographique

### 6.1 Flux de résolution complet

```
Adresse utilisateur
       │
       ▼
 ┌─────────────────────────┐
 │ API BAN (géocodage)     │  api-adresse.data.gouv.fr/search
 │ "12 rue ..." → lat/lng  │  + code_insee commune
 └──────────┬──────────────┘
            │
            ▼
 ┌─────────────────────────┐
 │ API Géo (commune→circo) │  geo.api.gouv.fr/communes/{code}
 │ code_insee → dept +     │  ?fields=codeCirconscriptionLegislative
 │ n° circo législative    │
 └──────────┬──────────────┘
            │
            ▼
 ┌─────────────────────────┐
 │ BDD Azimut              │
 │ (dept, n°circo) → circo │  SELECT FROM circonscription
 │ circo → mandats → élus  │  JOIN mandat JOIN elu
 └──────────┬──────────────┘
            │
            ▼
 ┌─────────────────────────┐
 │ Résultat                │
 │ • 1 député (législative) │
 │ • N sénateurs (sénat.)  │
 └─────────────────────────┘
```

### 6.2 Refactoring de `services/geo.py`

Le service actuel ne résout qu'au département. Le refactoring ajoute la résolution au niveau de la circo législative :

```python
async def resolve_from_address(address: str, db: Session) -> ResolveResult | None:
    """Résout une adresse postale en circonscription + élus.

    1. Géocode l'adresse via BAN → coordonnées + code_insee
    2. Appelle API Géo pour obtenir le n° de circo législative
    3. Cherche la circo en base
    4. Retourne la circo + les élus rattachés (député + sénateurs)
    """

async def resolve_from_coordinates(lat: float, lng: float, db: Session) -> ResolveResult | None:
    """Résout des coordonnées en circonscription + élus.

    1. Appelle API Géo → code_insee commune + département
    2. Appelle API Géo → n° circo législative
    3. Cherche en base : circo législative + circo sénatoriale du département
    4. Retourne les élus des deux circos
    """
```

### 6.3 Résultat de résolution

```python
@dataclass
class ResolveResult:
    circo_legislative: Circonscription
    circo_senatoriale: Circonscription | None
    depute: Elu | None                   # Le député de la circo
    senateurs: list[Elu]                  # Les sénateurs du département
    adresse_formatee: str | None          # L'adresse normalisée par la BAN
    departement: str                      # Code département
```

### 6.4 Mise à jour de l'endpoint API

**Fichier** : `backend/app/api/circonscriptions.py`

Ajouter un 2ème endpoint acceptant une adresse textuelle :

```
GET /circonscriptions/resolve?lat=48.86&lng=2.34          → résolution par coordonnées (existant, amélioré)
GET /circonscriptions/resolve-address?q=12+rue+de+Rivoli+Paris  → résolution par adresse
```

Les deux retournent le même `CirconscriptionResolveResponse`, étendu :

```python
class CirconscriptionResolveResponse(BaseModel):
    circonscription: CirconscriptionMinimal        # Circo législative
    circonscription_senatoriale: CirconscriptionMinimal | None
    elus: list[EluListItem]                        # Député + sénateurs
    adresse_formatee: str | None                   # Adresse normalisée
```

---

## 7. Frontend — Flux de localisation

### 7.1 Nouveau composant : Saisie d'adresse avec autocomplétion

L'API BAN fournit un endpoint d'autocomplétion :
```
GET https://api-adresse.data.gouv.fr/search/?q={input}&limit=5&type=housenumber
```

Le composant affiche les suggestions au fil de la frappe (debounce 300ms).

### 7.2 Modification de `Localisation.jsx`

| Avant | Après |
|-------|-------|
| Adresse hardcodée "12 rue des Tilleuls" | Champ de saisie avec autocomplétion BAN |
| Circo hardcodée "2e circ. du Val-Fleuri" | Résultat de `/api/circonscriptions/resolve-address` |
| Élus hardcodés depuis context | Élus retournés par la résolution |
| Carte fictive (CSS) | Carte optionnelle avec contour GeoJSON de la circo |

### 7.3 Séquence utilisateur

```
1. L'utilisateur saisit son adresse dans le champ texte
2. Autocomplétion BAN → 5 suggestions
3. L'utilisateur sélectionne une adresse
4. Appel GET /api/circonscriptions/resolve-address?q={adresse}
5. Le backend résout : adresse → coordonnées → commune → circo → élus
6. Affichage : circo + député + sénateurs
7. Optionnel : stockage anonyme du compte_id + circonscription_id
```

### 7.4 Impact sur le contexte (`context.jsx`)

La résolution d'adresse met à jour :
- `deputy` → le député de la circo de l'utilisateur
- `senators` → les sénateurs du département de l'utilisateur
- Les votes nominatifs sont re-chargés pour le nouveau député

Cela signifie que la séquence de chargement `loadData` doit pouvoir être re-déclenchée avec un nouveau `elu_id` après résolution géo.

### 7.5 Mode dégradé

Si l'utilisateur refuse de donner son adresse ou si la résolution échoue :
- Conserver le comportement actuel (député demo)
- Afficher un message invitant à renseigner l'adresse pour personnaliser

---

## 8. Gestion du cache et performance

### 8.1 Cache côté backend

La résolution géo appelle 2 APIs externes (BAN + Géo). Pour éviter des appels réseau à chaque requête :

- **Cache applicatif** (TTL 24h) sur les résultats de `resolve_from_address` indexé par adresse normalisée
- **Cache en base** : La table `compte` a déjà `circonscription_id` — si le compte est connu, pas besoin de re-résoudre

### 8.2 Cache côté frontend

- Stocker le résultat de résolution dans `localStorage` (circo_id + elus)
- Au prochain chargement, utiliser le cache local pendant que la résolution est re-validée en arrière-plan

---

## 9. Considérations RGPD

| Donnée | Traitement | Base légale |
|--------|-----------|-------------|
| Adresse postale | Géocodée côté client via BAN, **jamais envoyée au backend** | — |
| Coordonnées GPS | Envoyées au backend pour résolution, **non stockées** | Intérêt légitime (art. 6.1.f) |
| Circonscription | Stockée dans `compte.circonscription_id` si consentement | Consentement (art. 6.1.a) |
| Identité des élus | Données publiques | Intérêt légitime |

**Option alternative** : Résolution entièrement côté client
- Le frontend appelle directement l'API BAN + API Géo (APIs publiques)
- Puis envoie seulement le `code_circo` au backend pour récupérer les élus
- Aucune coordonnée GPS ne transite par le serveur Azimut

---

## 10. Plan d'implémentation

### Phase 1 — Données de référence

1. Créer `CirconscriptionsConnector` : ingestion des 577 circos législatives + ~100 sénatoriales
2. Étendre `ReferentielANConnector` : parser les mandats, créer les `Mandat` avec FK circo + groupe
3. Créer `ReferentielSenatConnector` : ingestion sénateurs + mandats + groupes Sénat
4. Ajouter une commande d'ingestion : `python -m app.ingestion.run --referentiel`
5. Tests unitaires pour chaque connecteur

### Phase 2 — Service de résolution

6. Refactorer `services/geo.py` : résolution complète adresse → circo législative + sénatoriale → élus
7. Ajouter `GET /circonscriptions/resolve-address?q=...`
8. Tests d'intégration avec des adresses réelles connues

### Phase 3 — Frontend

9. Composant de saisie d'adresse avec autocomplétion BAN
10. Relier `Localisation.jsx` à l'API de résolution
11. Mettre à jour le contexte `deputy`/`senators` après résolution
12. Re-charger les votes nominatifs pour le nouveau député

### Phase 4 — Mise en production

13. Script d'ingestion initiale dans le Dockerfile / docker-compose
14. Tests E2E avec résolution géo
15. Monitoring des appels aux APIs externes (BAN, Géo)

---

## 11. APIs externes — Récapitulatif

| API | Usage | Auth | Limite | Fallback |
|-----|-------|------|--------|----------|
| BAN (api-adresse.data.gouv.fr) | Géocodage + autocomplétion | Aucune | 50 req/s/IP | Saisie manuelle du code postal |
| API Géo (geo.api.gouv.fr) | Commune → circo législative | Aucune | Pas de limite documentée | Résolution par département seul |
| Open Data AN | Référentiel députés + organes + mandats | Aucune | — | Seed statique |
| Open Data Sénat | Référentiel sénateurs | Aucune | — | Seed statique |
| data.gouv.fr | Contours GeoJSON des circos | Aucune | — | Pas de carte |

Toutes ces APIs sont publiques, gratuites, et ne nécessitent aucune clé d'API.
