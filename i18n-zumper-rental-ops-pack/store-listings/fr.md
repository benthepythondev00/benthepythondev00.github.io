# Zumper Rental Ops Pack : revue des changements de loyer dans n8n, 600 observations et guide d'installation (fr)

- **Paramètre régional:** `fr` (Français)
- **URL du produit:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Prix:** 99 USD (paiement unique)
- **Copie de landing localisée:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/fr.txt
- **CLI de démarrage gratuite sous licence MIT:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- **Titre meta:** Zumper Rental Ops Pack (revue des changements de loyer n8n + CSV de 600 lignes) | 99 USD
- **Description meta:** Kit manuel de revue des changements dans n8n : workflow inactif, 600 observations synthétiques de loyer mensuel, deux alertes attendues, feuille de revue, calculateur de temps et guide d'installation. 99 USD en paiement unique.

## Sous-titre

Kit manuel de revue des changements dans n8n pour observations de loyer mensuel (600 lignes synthétiques, alertes à 10 %), 99 USD en paiement unique

## Description boutique

Kit opérationnel manuel pour les gestionnaires immobiliers et les équipes de location qui comparent des observations récurrentes de loyer mensuel par ID et unité, signalent les changements de 10 % ou plus dans n8n et les examinent dans des tableurs ou Notion.

### Inclus dans le ZIP à 99 USD

- Workflow n8n inactif qui compare des relevés consécutifs de loyer mensuel par ID et unité et signale les changements de 10 % ou plus dans les deux sens
- observations.csv avec 600 observations synthétiques de loyer mensuel et expected.csv avec deux alertes d'exemple (+20 % et -25 %)
- Feuille de revue (review_queue.csv) pour le tri dans des tableurs ou Notion
- Calculateur de budget temps (time_budget.csv) avec une formule fonctionnelle pour les heures gagnées et l'économie nette mensuelle
- Guide d'installation (START_HERE.md) pour l'import, le mapping des champs et les limites ; l'archive d'origine reste dans le ZIP pour référence
- L'archive d'origine reste disponible pour référence ; son workflow a des paramètres vides et vous utilisez le nouveau guide et le nouveau workflow

### Limites et périmètre

Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Utilisez votre propre export autorisé de loyer mensuel ou les 600 observations synthétiques. Ce kit examine des lignes de changements de loyer et ne récupère pas d'annonces sur Zumper, n'appelle pas d'API de données et ne lit pas de base de données. L'archive d'origine reste dans le ZIP pour référence et son workflow a des paramètres vides ; utilisez le nouveau guide et le nouveau workflow. Kit indépendant, sans affiliation ni approbation de Zumper. Créé avec l'aide de l'IA.

## Appel à l'action

[Obtenir le Zumper Rental Ops Pack pour 99 USD en paiement unique](https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

## Tags de recherche

zumper n8n, changement loyer, loyer mensuel, n8n workflow, n8n template, revue de loyer, 600 observations, csv données, notion worksheet, budget temps csv, alertes 10 %, kit manuel

## Questions et réponses acheteurs (fr)

### Le pack récupère-t-il des annonces Zumper en direct ou des données de loyer ?

Non. C'est un kit manuel de revue des changements dans n8n pour vos propres exports autorisés de loyer mensuel. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Les quatre observations intégrées s'exécutent sans identifiants et l'échantillon de 600 lignes est synthétique.

### Que contient le kit à 99 USD ?

Le ZIP START-HERE contient un workflow n8n inactif (review_workflow.json), 600 observations synthétiques de loyer mensuel (observations.csv), un CSV attendu avec deux alertes d'exemple (+20 % et -25 %), une feuille de revue (review_queue.csv) pour des tableurs ou Notion, un calculateur de temps (time_budget.csv) et un guide d'installation (START_HERE.md). L'archive d'origine reste disponible pour référence avec des paramètres de workflow vides.

### Comment le workflow signale-t-il les changements de loyer ?

Il compare des relevés consécutifs par ID et unité et signale les changements de 10 % ou plus dans les deux sens. Dans l'exemple intégré, Harbor studio 1 commence à 1 800 USD, monte à 2 160 (+20 %), reste stable, puis descend à 1 620 (-25 %). Le relevé stable ne produit aucune alerte et une seule observation n'a pas de comparaison. Des relevés contradictoires au même instant arrêtent l'exécution. Sur l'ensemble d'observations.csv, 300 des 600 relevés synthétiques produisent des alertes. Le seuil de 10 % inclut les bornes dans les deux sens ; modifiez minimumPercent dans Flag material changes pour le changer.

### Puis-je utiliser mon propre export de loyer mensuel ?

Oui. Connectez un lecteur CSV et mappez votre propre export autorisé sur les mêmes colonnes : gardez id stable entre les révisions, entity_name descriptif, monthly_rent positif et numérique, unit cohérent (USD) et captured_at comme horodatage ISO avec fuseau horaire. Convertissez d'abord les montants dans la même unité. Comparez la même unité et la même durée de bail, et séparez le loyer affiché des concessions de déménagement. Utilisez les 600 observations synthétiques pour confirmer l'import et le mapping des champs avant vos propres données.

### Combien coûte le pack et où l'acheter ?

Le pack coûte 99 USD en paiement unique en USD sur Gumroad. Gumroad gère le paiement et la livraison numérique en tant que marchand de référence. Après l'achat, ouvrez d'abord le ZIP START-HERE, importez review_workflow.json dans n8n et exécutez-le manuellement sans identifiants.
