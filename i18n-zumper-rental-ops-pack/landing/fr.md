# Zumper Rental Ops Pack : revue des changements de loyer dans n8n, 600 observations et guide d'installation | 99 USD

> Kit manuel de revue des changements dans n8n : workflow inactif, 600 observations synthétiques de loyer mensuel, deux alertes attendues, feuille de revue, calculateur de temps et guide d'installation. 99 USD en paiement unique.

- **Titre meta:** Zumper Rental Ops Pack (revue des changements de loyer n8n + CSV de 600 lignes) | 99 USD
- **Description meta:** Kit manuel de revue des changements dans n8n : workflow inactif, 600 observations synthétiques de loyer mensuel, deux alertes attendues, feuille de revue, calculateur de temps et guide d'installation. 99 USD en paiement unique.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ko.md)
- **Prix:** 99 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Brouillon de fiche boutique:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/fr.txt

Un kit manuel pour les gestionnaires immobiliers et les équipes de location : importez le workflow n8n inactif, comparez des relevés consécutifs de loyer mensuel par ID et unité, signalez les changements de 10 % ou plus et triez-les dans des tableurs ou Notion. L'échantillon de 600 lignes est synthétique. Utilisez votre propre export autorisé pour de vraies revues.

**99 USD en paiement unique sur Gumroad. Les quatre observations intégrées s'exécutent sans identifiants ni connexion Zumper. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus.**

## Ce que fait le kit

Ce kit manuel examine des changements de loyer mensuel exportés. Le workflow n8n inactif compare des relevés consécutifs par ID et unité et signale les changements de 10 % ou plus dans les deux sens. Le ZIP START-HERE contient un échantillon synthétique de 600 lignes, deux alertes attendues, une feuille de revue, un calculateur de temps et un guide d'installation. Pour vos exports réels, vous connectez votre propre lecteur CSV et mappez vos champs.

### Fichiers du ZIP START-HERE

- Workflow n8n inactif qui compare des relevés consécutifs de loyer mensuel par ID et unité et signale les changements de 10 % ou plus dans les deux sens
- observations.csv avec 600 observations synthétiques de loyer mensuel et expected.csv avec deux alertes d'exemple (+20 % et -25 %)
- Feuille de revue (review_queue.csv) pour le tri dans des tableurs ou Notion
- Calculateur de budget temps (time_budget.csv) avec une formule fonctionnelle pour les heures gagnées et l'économie nette mensuelle
- Guide d'installation (START_HERE.md) pour l'import, le mapping des champs et les limites ; l'archive d'origine reste dans le ZIP pour référence
- L'archive d'origine reste disponible pour référence ; son workflow a des paramètres vides et vous utilisez le nouveau guide et le nouveau workflow

## Exemple résolu : Harbor studio 1

Harbor studio 1 commence à 1 800 USD, monte à 2 160 (+20 %), reste stable, puis descend à 1 620 (-25 %). Les quatre observations intégrées produisent ces deux alertes, et le CSV attendu liste les mêmes deux alertes pour comparaison.

Utilisez les fichiers CSV inclus avec l'échantillon synthétique de 600 lignes pour confirmer l'import et le mapping des champs. Pour un usage réel, utilisez votre propre export autorisé, comparez la même unité et la même durée de bail, et séparez le loyer affiché des concessions de déménagement.

## Configurer le workflow

### Ouvrir le ZIP START-HERE et importer le workflow

Ouvrez d'abord le ZIP START-HERE et lisez START_HERE.md. Importez review_workflow.json inactif dans n8n et exécutez-le manuellement. Les quatre observations intégrées s'exécutent sans identifiants, sans connexion Zumper et sans appel réseau.

### Comparer les deux alertes intégrées

Exécutez le workflow et comparez les deux éléments de sortie avec expected.csv : +20 % et -25 % pour Harbor studio 1. Le relevé stable ne produit aucune alerte, et le seuil inclut 10 % dans les deux sens.

### Tester les 600 observations synthétiques

Remplacez l'échantillon intégré par un lecteur CSV qui renvoie un élément par ligne depuis observations.csv. Les 600 observations sont synthétiques et la règle des 10 % en signale 300 ; utilisez le fichier pour confirmer l'import et le mapping des champs avant vos propres données.

### Mapper votre propre export

Connectez un lecteur CSV et mappez votre propre export autorisé sur les mêmes colonnes : gardez id stable entre les révisions, entity_name descriptif, monthly_rent positif et numérique, unit cohérent (USD) et captured_at comme horodatage ISO avec fuseau horaire. Convertissez d'abord les montants dans la même unité. Une seule observation n'a pas de comparaison, et des relevés contradictoires au même instant arrêtent l'exécution. Comparez la même unité et la même durée de bail, et séparez le loyer affiché des concessions de déménagement.

### Trier avec la feuille et le budget temps

Utilisez review_queue.csv dans des tableurs ou Notion, regroupez par statut et filtrez les changements non revus. Notez la révision source, le relecteur et la décision avant d'agir. Importez time_budget.csv avec les formules activées et remplacez B2 à B5 par des chiffres mesurés ; pour 120 revues, 5 minutes gagnées chacune, 30 USD par heure et 50 USD de frais, le net est de 250 USD. Le workflow n'écrit dans aucun tableur.

## Limites et périmètre

- Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus.
- Le kit examine vos propres exports autorisés de loyer mensuel. Il ne récupère pas d'annonces sur Zumper ou d'autres portails, n'appelle pas d'API de données et ne lit pas de base de données.
- Les quatre observations intégrées s'exécutent sans identifiants. Pour vos données, connectez un lecteur CSV et mappez vos champs.
- L'archive d'origine reste dans le ZIP pour référence et son workflow a des paramètres vides. Utilisez le nouveau guide et le nouveau workflow.
- Kit indépendant, sans affiliation ni approbation de Zumper. Créé avec l'aide de l'IA.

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

## Obtenir le kit

99 USD en paiement unique sur Gumroad pour le ZIP START-HERE : workflow n8n inactif, 600 observations synthétiques, alertes attendues, feuille de revue, calculateur de temps et guide d'installation. Gumroad gère le paiement et la livraison numérique en tant que marchand de référence.

- **Acheter sur Gumroad (99 USD en paiement unique):** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Tags de recherche:** zumper n8n, changement loyer, loyer mensuel, n8n workflow, n8n template, revue de loyer, 600 observations, csv données, notion worksheet, budget temps csv, alertes 10 %, kit manuel
- **Référence LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/fr.txt
- **CLI de démarrage gratuite sous licence MIT:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- JSON-LD: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/fr.json

Prix et faits du pack vérifiés le 2026-12-20 sur l'annonce Gumroad https://benthepythondev.gumroad.com/l/qulzg et le ZIP START-HERE livré. Les copies localisées pour de, es, fr, pt-BR, ja et ko sont générées depuis i18n-zumper-rental-ops-pack/locales.json et i18n-zumper-rental-ops-pack/store-listings.json par scripts/build_zumper_rental_ops_i18n.py.
