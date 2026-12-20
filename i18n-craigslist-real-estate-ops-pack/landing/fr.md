# Craigslist Real Estate Ops Pack : revue des annonces locatives dans n8n, 600 observations et guide d'installation | 99 USD

> Kit manuel de revue de changements dans n8n : workflow inactif, 600 observations synthétiques de loyer mensuel pour des annonces locatives Craigslist, deux alertes attendues, feuille de revue, calculateur de budget temps et guide d'installation. 99 USD en paiement unique.

- **Titre meta:** Craigslist Real Estate Ops Pack (revue des loyers n8n + CSV de 600 lignes) | 99 USD
- **Description meta:** Kit manuel de revue de changements dans n8n : workflow inactif, 600 observations synthétiques de loyer mensuel pour des annonces locatives Craigslist, deux alertes attendues, feuille de revue, calculateur de budget temps et guide d'installation. 99 USD en paiement unique.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ko.md)
- **Prix:** 99 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Brouillon de fiche boutique:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/store-listings/fr.md
- **Référence pour LLM:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/fr.txt

Un kit manuel pour bailleurs, gestionnaires immobiliers et analystes : importez le workflow n8n inactif, comparez des relevés consécutifs de loyer mensuel par ID d'annonce et unité, signalez les changements de 10 % ou plus et triez-les dans des tableurs ou Notion. L'échantillon de 600 lignes est synthétique. Utilisez votre propre export autorisé pour de vraies revues.

**99 USD en paiement unique sur Gumroad. Les quatre observations intégrées s'exécutent sans identifiants ni connexion en direct à Craigslist. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus.**

## Ce que fait le kit

Ce kit manuel examine des loyers mensuels exportés depuis des annonces locatives Craigslist. Le workflow n8n inactif compare des relevés consécutifs par ID d'annonce et unité et signale les changements de 10 % ou plus dans chaque sens. Le ZIP contient un échantillon synthétique de 600 lignes, deux alertes attendues, une feuille de revue, un calculateur de budget temps et un guide d'installation. Pour vos exports réels, vous connectez votre propre lecteur CSV et mappez vos champs.

### Fichiers du ZIP START-HERE

- Workflow n8n inactif qui compare des relevés consécutifs de loyer mensuel d'annonces locatives Craigslist par ID d'annonce et unité et signale les changements de 10 % ou plus dans chaque sens
- CSV avec 600 observations synthétiques de loyer d'annonces locatives et un CSV attendu avec deux alertes d'exemple (+20 % et -25 %)
- Feuille de revue pour le tri dans des tableurs ou Notion
- Calculateur de budget temps avec une formule fonctionnelle pour les heures gagnées et l'économie nette mensuelle
- Guide d'installation pour l'import, le mappage des champs et les limites ; l'archive d'origine reste dans le ZIP pour référence
- L'archive d'origine reste disponible pour référence ; son workflow a des paramètres vides et vous utilisez le nouveau guide et le nouveau workflow

## Exemple calculé : Maple duplex 1

Maple duplex 1 commence à 1 600 USD, monte à 1 920 (+20 %), reste stable puis descend à 1 440 (-25 %). Les quatre observations intégrées produisent ces deux alertes, et le CSV attendu répertorie les mêmes deux alertes pour comparaison.

Utilisez les fichiers CSV fournis avec l'échantillon synthétique de 600 lignes pour confirmer l'import et le mappage des champs. Pour un travail réel, utilisez vos propres exports d'annonces, associez la même unité et le même bail, séparez les charges et les avantages de bienvenue et comparez des fenêtres de temps égales.

## Configurer le workflow

### Ouvrir le ZIP START-HERE et importer le workflow

Ouvrez d'abord le ZIP START-HERE et lisez le guide d'installation. Importez le workflow inactif dans n8n et lancez-le manuellement. Les quatre observations intégrées s'exécutent sans identifiants, sans connexion en direct à Craigslist et sans appel réseau.

### Comparer les deux alertes intégrées

Lancez le workflow et comparez les deux éléments de sortie avec le CSV attendu : +20 % et -25 % pour Maple duplex 1. Le relevé stable ne déclenche aucune alerte et le seuil est inclusif à 10 % dans chaque sens.

### Tester les 600 observations synthétiques

Remplacez l'échantillon intégré par un lecteur CSV qui renvoie un élément par ligne pour les 600 observations synthétiques. Les 600 observations sont synthétiques ; utilisez-les pour confirmer l'import et le mappage des champs avant vos propres données.

### Mapper votre propre export de loyers

Connectez un lecteur CSV et mappez vos propres champs exportés : gardez l'ID d'annonce stable entre les révisions, utilisez une unité par annonce, des loyers numériques positifs et un horodatage ISO avec fuseau horaire. Associez la même unité et le même bail, séparez les charges et les avantages de bienvenue et comparez des fenêtres de temps égales. Une seule observation n'a pas de comparaison et des relevés contradictoires au même instant arrêtent l'exécution.

### Trier avec la feuille de revue et le budget temps

Utilisez la feuille de revue dans des tableurs ou Notion, regroupez par statut et filtrez les changements non examinés. Notez la révision source, le relecteur et la décision avant d'agir. Importez le calculateur de budget temps avec les formules activées et remplacez ses entrées par des chiffres mesurés pour les heures gagnées et l'économie nette mensuelle. Le workflow n'écrit aucune feuille de calcul.

## Limites et périmètre

- Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus.
- Le kit examine des loyers mensuels exportés d'annonces locatives Craigslist. Il ne scrape pas Craigslist, ne contourne aucun contrôle d'accès et ne contacte ni bailleurs ni locataires.
- Les quatre observations intégrées s'exécutent sans identifiants. Pour vos propres données, connectez un lecteur CSV et mappez vos champs.
- L'archive d'origine reste dans le ZIP pour référence et son workflow a des paramètres vides. Utilisez le nouveau guide et le nouveau workflow.
- Kit indépendant, sans affiliation ni approbation de Craigslist. Créé avec l'aide de l'IA.

## Questions et réponses des acheteurs (fr)

### Le pack scrape-t-il Craigslist en direct ou récupère-t-il des annonces ?

Non. C'est un kit manuel de revue de changements dans n8n pour vos propres loyers mensuels exportés d'annonces locatives Craigslist. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Les quatre observations intégrées s'exécutent sans identifiants et l'échantillon de 600 lignes est synthétique.

### Que contient le kit à 99 USD ?

Le ZIP START-HERE contient un workflow n8n inactif, 600 observations synthétiques de loyer d'annonces locatives, un CSV attendu avec deux alertes d'exemple (+20 % et -25 %), une feuille de revue pour des tableurs ou Notion, un calculateur de budget temps et un guide d'installation. L'archive d'origine reste disponible pour référence avec des paramètres de workflow vides.

### Comment le workflow signale-t-il les changements de loyer ?

Il compare des relevés consécutifs par ID d'annonce et unité et signale les changements de 10 % ou plus dans chaque sens. Dans l'exemple intégré, Maple duplex 1 commence à 1 600 USD, monte à 1 920 (+20 %), reste stable puis descend à 1 440 (-25 %). Le relevé stable ne déclenche aucune alerte et une seule observation n'a pas de comparaison. Des relevés contradictoires au même instant arrêtent l'exécution. Le seuil de 10 % est inclusif dans chaque sens ; ajustez-le pour vos propres séries.

### Puis-je utiliser mon propre export d'annonces locatives Craigslist ?

Oui. Connectez un lecteur CSV et mappez vos propres champs exportés. Gardez l'ID d'annonce stable entre les révisions, utilisez une unité par annonce, des loyers numériques positifs et des horodatages ISO avec fuseau horaire. Associez la même unité et le même bail, séparez les charges et les avantages de bienvenue et comparez des fenêtres de temps égales. Utilisez les 600 observations synthétiques pour confirmer l'import et le mappage des champs avant vos propres données.

### Combien coûte le pack et où l'acheter ?

Le pack coûte 99 USD en paiement unique en USD sur Gumroad. Gumroad gère le paiement et la livraison numérique en tant que marchand enregistré. Après l'achat, ouvrez d'abord le ZIP START-HERE, importez ensuite le workflow inactif dans n8n et lancez-le manuellement sans identifiants.

## Obtenir le kit

99 USD en paiement unique sur Gumroad pour le ZIP START-HERE : workflow n8n inactif, 600 observations synthétiques, alertes attendues, feuille de revue, calculateur de budget temps et guide d'installation. Gumroad gère le paiement et la livraison numérique en tant que marchand enregistré.

- **Acheter sur Gumroad (99 USD en paiement unique):** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Tags de recherche:** craigslist location, revue des loyers, n8n workflow, n8n template, ops immobilier, changement de loyer, 600 observations, csv dataset, notion worksheet, budget temps csv, alertes loyer, kit manuel
- **Référence pour LLM:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/fr.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/jsonld/fr.json

Prix et faits du pack vérifiés le 2026-12-20 sur l'annonce Gumroad en direct https://benthepythondev.gumroad.com/l/vsdwj. La copie localisée pour de, es, fr, pt-BR, ja et ko est générée depuis i18n-craigslist-real-estate-ops-pack/locales.json et i18n-craigslist-real-estate-ops-pack/store-listings.json par scripts/build_craigslist_real_estate_ops_i18n.py.
