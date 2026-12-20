# Google Maps Ops Pack : revue manuelle des changements de demandes d'itinéraire dans n8n, 450 observations synthétiques et guide de configuration (fr)

- **Langue:** `fr` (Français)
- **URL du produit:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Prix:** 79 USD (paiement unique)
- **URL de documentation localisée:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md
- **Dépôt starter MIT gratuit:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **Meta titre:** Google Maps Ops Pack (revue de changements n8n + CSV de 450 lignes) | 79 USD
- **Meta description:** Kit manuel de revue des changements n8n : workflow inactif de 3 nœuds, 450 observations synthétiques, alertes attendues, feuille de revue, calculateur de temps et guide de configuration. 79 USD paiement unique.

## Sous-titre

Kit manuel de revue des changements n8n pour les demandes d'itinéraire Google Maps (79 USD paiement unique)

## Description de la boutique

Kit opérationnel manuel pour les équipes SEO local et agences qui comparent des observations consécutives de demandes d'itinéraire Google Maps par id et unité, signalent les changements de 10 % ou plus dans n8n et les examinent dans un tableur ou Notion.

### Inclus dans le ZIP à 79 USD

- Workflow n8n inactif de 3 nœuds (review_workflow.json) qui compare des observations consécutives par id et unité et signale les changements de 10 % ou plus dans les deux sens
- CSV de 450 observations synthétiques (observations.csv ; id, entity_name, direction_requests, unit, captured_at) et expected.csv avec deux alertes d'exemple vérifiées (+20 % et -25 %)
- Feuille de revue (review_queue.csv) pour tableur ou Notion avec statut, révision source, relecteur, décision et contrôle
- Calculateur de budget temps (time_budget.csv) avec une formule fonctionnelle =B2*B3/60*B4-B5 ; pour 120 revues, 5 minutes économisées, 30 USD par heure et 50 USD de coûts, le résultat est 250 USD
- Guide de configuration (START_HERE.md) pour l'import, le mappage des champs et les limites ; l'archive d'origine reste dans le ZIP pour référence
- Archive d'origine (google-maps-ops-pack.zip) en référence seulement : son workflow a des paramètres vides ; utilisez le nouveau guide et le nouveau workflow

### Limites et portée

Pas de flux en direct, de scraper, de téléchargeur, de synchronisation planifiée ni d'intégration Google Sheets connectée dans le ZIP. Utilisez vos propres exports autorisés ou les 450 observations synthétiques. L'archive d'origine reste disponible pour référence et son workflow a des paramètres vides ; utilisez le nouveau guide et le nouveau workflow. Revue manuelle des changements, pas une surveillance automatique. Créé avec l'assistance d'une IA.

## Acheter

[Obtenir Google Maps Ops Pack pour 79 USD en paiement unique](https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

## Termes de recherche

google maps ops pack, revue export emplacements google maps, demandes d'itineraire n8n, modele workflow n8n francais, revue de changements n8n, 450 observations synthetiques, modele csv google maps, feuille de revue notion, calculateur budget temps csv, workflow n8n manuel, modele ops seo local, revue donnees google maps

## AEO / Questions et réponses acheteurs (fr)

### Que contient le pack à 79 USD ?

Le ZIP START-HERE contient START_HERE.md, review_workflow.json (workflow n8n inactif de 3 nœuds), observations.csv avec 450 observations synthétiques, expected.csv avec deux alertes vérifiées (+20 % et -25 %), review_queue.csv comme feuille de revue pour tableur ou Notion et time_budget.csv avec la formule =B2*B3/60*B4-B5. L'archive d'origine reste dans le ZIP pour référence et son workflow a des paramètres vides.

### Le pack scrape-t-il Google Maps ou connecte-t-il Google Sheets ?

Non. Le ZIP ne contient ni flux en direct, ni scraper, ni téléchargeur, ni synchronisation planifiée, ni intégration Google Sheets connectée. Les 450 observations sont synthétiques. Pour vos propres données, connectez un lecteur CSV et mappez les champs. Le workflow est inactif par défaut et se lance manuellement.

### Comment le workflow n8n signale-t-il un changement matériel ?

Il compare les observations consécutives par id et unité, triées par captured_at, et signale les changements de 10 % ou plus (inclus) dans les deux sens. Une valeur inchangée ne déclenche pas d'alerte. Exemple : West branch 1 part de 200 demandes, monte à 240 (+20 %), reste à 240 puis descend à 180 (-25 %). Des lectures contradictoires au même instant arrêtent l'exécution et une seule observation n'a pas de comparaison. Le seuil minimumPercent est modifiable.

### Existe-t-il une CLI gratuite pour les données Google Maps ?

Oui. mapsops.py est une CLI Python 3.9+ sous licence MIT et une API JSON locale. Elle audite un CSV d'entreprises Google Maps avec score de profil, médianes par catégorie et ville, niveaux d'avis, alertes et next_action, et réussit 37 tests sur GitHub. Le pack optionnel à 79 USD est distinct.

### Comment utiliser ma propre exportation ?

Mappez un id stable, un entity_name descriptif, un direction_requests numérique positif, une unité cohérente (requests) et captured_at comme horodatage ISO avec fuseau horaire. Remplacez Sample observations par un lecteur CSV. Utilisez le même emplacement et la même durée de période, puis vérifiez fermetures et horaires. Importez time_budget.csv avec les formules activées ; 120 revues, 5 minutes économisées, 30 USD par heure et 50 USD de coûts donnent 250 USD.
