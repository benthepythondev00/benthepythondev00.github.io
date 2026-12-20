# Auditez un CSV d'entreprises Google Maps avec une commande Python

> Kit manuel de revue des changements n8n : workflow inactif de 3 nœuds, 450 observations synthétiques, alertes attendues, feuille de revue, calculateur de temps et guide de configuration. 79 USD paiement unique.

- **Meta titre:** Google Maps Ops Pack (revue de changements n8n + CSV de 450 lignes) | 79 USD
- **Meta description:** Kit manuel de revue des changements n8n : workflow inactif de 3 nœuds, 450 observations synthétiques, alertes attendues, feuille de revue, calculateur de temps et guide de configuration. 79 USD paiement unique.
- **Langues:** [English](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md) | [Deutsch](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md)

Une CLI gratuite sous licence MIT qui lit une exportation d'entreprises Google Maps, valide chaque ligne, note la complétude du profil de 0 à 100, compare le nombre d'avis et les étoiles aux médianes par catégorie et ville, attribue un score d'opportunité et une action suivante, puis écrit un CSV enrichi, un résumé Markdown et du JSON. Elle expose aussi les mêmes lignes notées via une API JSON locale en lecture seule pour n8n, Postman ou un script.

Licence MIT. Python 3.9 ou plus récent. Bibliothèque standard uniquement, sans clé API et sans appel réseau.

## Ce que fait mapsops

`mapsops.py` est un outil en ligne de commande Python 3.9+ sans dépendance qui audite un CSV d'entreprises Google Maps. Il exige `place_id`, `name`, `city`, `category`, `rating` et `review_count`, accepte les colonnes optionnelles de contact, horaires, coordonnées, région et `captured_at`, rejette les place IDs en double et les nombres invalides avec le numéro de ligne du CSV, et conserve toute colonne supplémentaire dans la sortie enrichie. Chaque ligne reçoit `profile_score`, `opportunity_score`, les médianes par catégorie et ville, les écarts d'avis et de note, un niveau d'avis, des drapeaux et une `next_action`.

### Conçu pour un triage SEO local reproductible

La même entrée produit les mêmes fichiers notés. Un profil incomplet est signalé au lieu d'être rempli : un téléphone, site web, adresse, horaire, coordonnée ou note manquant reste vide. L'exemple `examples/businesses.csv` contient 14 entreprises fictives dans 4 villes et 3 catégories et déclenche chaque type de drapeau dans la sortie.

Utilisez l'API locale avec `python3 mapsops.py serve examples/businesses.csv --port 8765`. Les routes sont `GET /businesses`, `GET /businesses/{place_id}`, `GET /summary`, `GET /schema` et `GET /health`. OpenAPI 3.1, Postman v2.1 et `SKILL.md` accompagnent le dépôt.

### Fichiers par exécution

- `reports/audit.csv`: lignes enrichies avec toutes les colonnes calculées
- `reports/summary.md`: médianes, drapeaux et meilleures opportunités
- `reports/audit.json`: lignes notées et résumé pour les scripts

## Démarrage rapide

### Cloner le dépôt public

Python 3.9 ou plus récent. Rien à installer.

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
```

### Auditer un CSV d'instantané

Passez votre exportation ou l'échantillon fictif fourni et choisissez les chemins de sortie.

```bash
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

La commande imprime un résumé Markdown. Sur l'échantillon fourni, elle indique 14 entreprises, 4 villes, une note moyenne de 4,47, 1 294 avis au total, une médiane de 58 avis, un score de profil moyen de 91,1 et tous les types de drapeau.

### Servir les lignes notées en local

Lancez l'API JSON en lecture seule sur la boucle locale pour n8n, Postman ou un script. Sans clé API et sans requête sortante.

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Exécutez les tests avec `python3 -m unittest discover -s tests -v`. Le starter livré inclut 37 tests couvrant formules, validation, sortie CLI et routes HTTP.

## Ce que produit l'échantillon

Le fichier [businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv) fourni contient 14 entreprises fictives. Le résumé indique 4 villes et 3 catégories, une note moyenne de 4,47, 1 294 avis au total, une médiane de 58 avis par entreprise et un score de profil moyen de 91,1.

- **14** entreprises notées
- **4** villes couvertes
- **3** catégories couvertes
- **91,1** score de profil moyen
- **13** types de drapeau déclenchés

### Drapeaux sur l'échantillon de 14 lignes

L'échantillon déclenche missing_phone (1), missing_website (1), missing_address (1), missing_hours (2), missing_coordinates (2), missing_rating (2), low_reviews (3), no_reviews (2), below_market_reviews (7), rating_risk (2), below_market_rating (5), duplicate_phone (2) et duplicate_website (2). Les drapeaux sont des heuristiques de triage, pas des classements ni des évaluations.

## Commandes et sorties

| Commande | Ce qu'elle écrit ou renvoie |
| --- | --- |
| `python3 mapsops.py INPUT --csv audit.csv --md summary.md --json audit.json` | CSV enrichi, résumé Markdown et JSON de l'instantané noté |
| `python3 mapsops.py serve INPUT --port 8765` | API JSON locale en lecture seule sur 127.0.0.1 avec /businesses, /businesses/{place_id}, /summary, /schema et /health |
| `--low-reviews N` (10 par défaut) | nombre d'avis en dessous duquel une ligne reçoit `low_reviews` |
| `--rating-risk N` (4.0 par défaut) | note en dessous de laquelle une ligne notée avec 5 avis ou plus reçoit `rating_risk` |

Les nombres invalides arrêtent l'exécution avec le numéro de ligne du CSV et le code de sortie 2 avant l'écriture de tout fichier. Les valeurs `place_id` en double sont rejetées. OpenAPI 3.1 se trouve dans `openapi-3.1.json` et la collection Postman v2.1 dans `postman_collection.json`.

## Ce que la CLI gratuite ne fait pas

- Elle ne récupère pas d'annonces, ne scrape pas Google Maps, n'appelle pas d'API de données et ne lit pas de base de données. Elle calcule uniquement à partir du CSV fourni.
- Les drapeaux et scores sont des heuristiques de triage, pas des classements, des évaluations ni une promesse qu'une modification de profil augmentera la visibilité. Un faible nombre d'avis peut refléter une entreprise plus récente ou une petite catégorie.
- Les 14 lignes d'échantillon sont fictives. Remplacez-les par votre propre exportation avant d'agir sur un drapeau.
- Le Google Maps Ops Pack payant est un kit manuel distinct de revue des changements n8n pour les demandes d'itinéraire. Il ne contient pas de flux en direct, de scraper, de téléchargeur, de synchronisation planifiée ni d'intégration Google Sheets connectée.

## Questions fréquentes

### La CLI mapsops est-elle vraiment gratuite ?

Oui. La CLI et l'API JSON locale sont sous licence MIT et fonctionnent sans compte, clé API, quota ni appel réseau. Le Google Maps Ops Pack optionnel sur Gumroad est un achat unique séparé de 79 USD avec un workflow n8n inactif de 3 nœuds pour la revue des changements, 450 observations synthétiques, expected.csv, une feuille de revue, un calculateur de budget temps et un guide de configuration.

### Quelles colonnes CSV mapsops demande-t-il ?

Les colonnes requises sont place_id, name, city, category, rating et review_count. Les colonnes optionnelles sont state, phone, website, address, has_hours, latitude, longitude et captured_at (YYYY-MM-DD). Toute colonne supplémentaire est conservée dans le CSV enrichi.

### Comment sont calculés les scores et les drapeaux ?

profile_score additionne catégorie 10, téléphone 15, site web 15, adresse 15, horaires 10, coordonnées 10, région 5, note présente 10 et au moins un avis 10, jusqu'à 100. opportunity_score additionne missing_phone 15, missing_website 15, missing_address 5, missing_hours 5, missing_coordinates 5, no_reviews 15, low_reviews 10, below_market_reviews 10, rating_risk 15 et below_market_rating 5, plafonné à 100. Les médianes sont groupées par catégorie et ville.

### mapsops scrape-t-il Google Maps ou téléverse-t-il mes données ?

Non. Il lit uniquement le CSV fourni, écrit seulement dans les chemins de sortie choisis et démarre un serveur HTTP local uniquement avec serve. Il n'appelle ni Google, ni Apify, ni un autre service.

### Que contient le Google Maps Ops Pack à 79 USD ?

La fiche Gumroad actuelle contient un ZIP START-HERE avec START_HERE.md, review_workflow.json (workflow n8n inactif de 3 nœuds), observations.csv (450 observations synthétiques), expected.csv (deux alertes vérifiées, +20 % et -25 %), review_queue.csv (feuille pour tableur ou Notion) et time_budget.csv (formule =B2*B3/60*B4-B5). L'archive d'origine reste pour référence avec des paramètres de workflow vides. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou Google Sheets connecté n'est inclus. Créé avec l'assistance d'une IA.

## Google Maps Ops Pack, 79 USD en paiement unique

Le pack payant ajoute un workflow n8n inactif de 3 nœuds pour la revue des changements de demandes d'itinéraire, 450 observations synthétiques avec alertes attendues, une feuille de revue pour tableur ou Notion, un calculateur de budget temps et un guide de configuration. La CLI MIT gratuite et l'API JSON locale restent gratuites sur GitHub.

- **Obtenir le pack à 79 USD:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Lire le dépôt starter:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- **Dépôt starter MIT gratuit:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **URL de documentation localisée:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md
- **Description de la boutique:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/fr.md

## Fichiers du dépôt

- [mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/mapsops.py)
- [README.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/google-maps-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/context7.json)
- [examples/businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)
- [tests/test_mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/tests/test_mapsops.py)
- [scripts/build_i18n_docs.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/scripts/build_i18n_docs.py)
- [LICENSE](https://benthepythondev00.github.io/oss/google-maps-ops-pack/LICENSE)

Publié le 2026-12-20 par benthepythondev. Starter gratuit pour Google Maps Ops Pack.
