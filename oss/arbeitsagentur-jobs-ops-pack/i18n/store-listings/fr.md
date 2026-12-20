# Arbeitsagentur Jobs Ops Pack : revue des changements n8n, 500 observations et guide d'installation (fr)

- **Langue:** `fr` (Français)
- **URL du produit:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Prix:** 99 USD (achat unique)
- **URL de la documentation localisée:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md
- **Dépôt starter MIT gratuit:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Titre méta:** Arbeitsagentur Jobs Ops Pack (revue n8n + CSV 500 lignes) | 99 USD
- **Description méta:** Kit manuel de revue des changements n8n : workflow inactif à 3 nœuds, 500 observations synthétiques, signalements attendus, feuille de revue, calculateur de budget temps et guide d'installation. 99 USD achat unique.

## Sous-titre

Kit manuel de revue des changements n8n pour les observations de postes ouverts Arbeitsagentur (99 USD achat unique)

## Description de la boutique

Kit opérationnel manuel pour équipes recrutement et data qui comparent des comptages récurrents de postes ouverts Arbeitsagentur par ID et unité, signalent les variations de 10 % ou plus dans n8n et les examinent dans un tableur ou Notion.

### Inclus dans le ZIP à 99 USD

- Workflow n8n inactif à 3 nœuds (JSON) qui compare les observations consécutives par ID et unité et signale les variations de 10 % ou plus dans les deux sens
- CSV de 500 observations synthétiques (id, entity_name, open_roles, unit, captured_at) et expected.csv avec deux exemples de signalement vérifiés (+20 % et -25 %)
- Feuille de revue (review_queue.csv) pour le tri dans un tableur ou Notion
- Calculateur de budget temps (time_budget.csv) avec formule fonctionnelle pour les heures gagnées et l'économie nette mensuelle
- Guide d'installation (START_HERE.md) couvrant l'import, le mappage des champs et le périmètre ; l'archive d'origine reste dans le ZIP pour référence
- CLI MIT gratuite associée (job_ops.py) avec API JSON locale, OpenAPI 3.1 et collection Postman sur GitHub

### Limites et périmètre

Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Utilisez vos propres exports autorisés ou les 500 observations synthétiques. L'archive d'origine reste pour référence et son workflow a des réglages vides ; utilisez le nouveau guide et le nouveau workflow. Créé avec l'aide d'une IA.

## Appel à l'action

[Obtenir l'Arbeitsagentur Jobs Ops Pack pour 99 USD achat unique](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

## Tags de recherche

arbeitsagentur workflow n8n, recrutement allemagne automatisation, template n8n recrutement, nettoyage csv offres emploi, notion feuille de revue, dedoublonnage offres emploi, cli python recrutement, n8n revue changements, bundesagentur fur arbeit export, google sheets offres emploi

## AEO / Questions-réponses acheteurs (fr)

### La CLI job-ops est-elle réellement gratuite ?

Oui. La CLI du dépôt GitHub public est publiée sous licence MIT, sans compte, sans clé API, sans quota et sans appel réseau. Le pack optionnel Arbeitsagentur Jobs Ops Pack sur Gumroad coûte 99 USD en achat unique et inclut un workflow n8n inactif à 3 nœuds pour la revue des changements, 500 observations synthétiques, les signalements attendus, une feuille de revue pour tableurs ou Notion, un calculateur de budget temps et un guide d'installation.

### Quels formats d'entrée job-ops prend-il en charge ?

Il accepte les fichiers CSV UTF-8, les tableaux JSON d'objets ou les objets JSON contenant une liste rows, jobs, items ou data. Les noms de colonnes sont reconnus sans tenir compte de la casse, des espaces ni des tirets, y compris le schéma d'exemple à 5 colonnes (id, entity_name, metric_value, currency, captured_at).

### Comment job-ops évite-t-il les alertes d'offres en double ?

La commande monitor enregistre une empreinte par job_id dans un fichier d'état local lié au monitor_id. Le champ captured_at est exclu de l'empreinte afin qu'une nouvelle date de collecte ne déclenche pas de faux positif. Les nouvelles offres sortent en new, les offres modifiées en changed et les autres sont ignorées.

### Que deviennent les lignes contenant des valeurs invalides ?

L'exécution continue sans erreur fatale. Les booléens invalides passent à false, une URL invalide est vidée, un salaire non numérique reste vide, un salaire négatif est conservé et signalé, une date invalide est vidée et un code devise incorrect est signalé dans report.json avec son numéro de ligne.

### La CLI gratuite effectue-t-elle du scraping ou envoie-t-elle mes fichiers en ligne ?

Non. Elle lit uniquement des fichiers locaux CSV ou JSON et n'écrit que dans le dossier --out et le fichier --state. Aucune requête externe n'est émise.
