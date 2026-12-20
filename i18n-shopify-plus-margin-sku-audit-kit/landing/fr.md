# Revue des marges par SKU Shopify Plus pour n8n (kit manuel)

> Kit n8n manuel pour les marges par SKU Shopify Plus : 750 observations synthétiques, alertes de variation à 10 %, CSV attendu, feuille de revue, calculateur de temps et guide. 79 USD.

- **Titre meta:** Revue des marges par SKU Shopify Plus pour n8n (kit manuel) | 79 USD
- **Description meta:** Kit n8n manuel pour les marges par SKU Shopify Plus : 750 observations synthétiques, alertes de variation à 10 %, CSV attendu, feuille de revue, calculateur de temps et guide. 79 USD.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/ko.md)
- **Prix:** 79 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/rshzfi?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Fiche boutique:** https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/llms/fr.txt
- **Dépôt de démarrage MIT gratuit:** https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit

Kit n8n manuel pour réviser les variations de marges par SKU Shopify Plus. Inclut 750 observations synthétiques, quatre observations intégrées qui s'exécutent sans identifiants, un CSV attendu, une feuille de revue pour tableurs ou Notion, un calculateur de temps et un guide d'installation pour 79 USD en un seul paiement.

Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ni intégration connectée à Google Sheets n'est inclus. Créé avec l'aide d'une IA.

## Ce que le kit vérifie

Le workflow compare des relevés consécutifs par ID et par unité et signale les variations d'au moins 10 % dans les deux sens. Utilisez des quantités égales et une base de coûts cohérente, puis vérifiez les retours et les affectations de remises. Les 750 observations synthétiques montrent la règle en usage avant de connecter vos propres données.

Accessories SKU 1 commence à 800 USD, monte à 960 USD (+20 %), reste stable puis descend à 720 USD (-25 %). Comparez les relevés consécutifs dans l'ordre et vérifiez les deux alertes avec le CSV attendu.

## Contenu du téléchargement

- Workflow n8n inactif avec quatre observations intégrées qui s'exécutent sans identifiants
- 750 observations synthétiques pour comparer des relevés consécutifs par ID et par unité
- CSV attendu avec les deux alertes pour vérifier votre exécution
- Feuille de revue pour tableurs ou Notion
- Calculateur de temps
- Guide d'installation et archive START-HERE ; l'archive d'origine reste dans le téléchargement comme référence

## Exécuter les quatre observations intégrées

### Ouvrez d'abord le ZIP START-HERE

Utilisez le nouveau guide d'installation et le nouveau workflow. L'archive d'origine reste disponible comme référence et son workflow a des paramètres vides.

### Importez le workflow inactif dans n8n

Importez le JSON du workflow dans votre espace n8n.

### Exécutez les quatre observations intégrées sans identifiants

Les quatre observations intégrées s'exécutent sans identifiants. Comparez les deux alertes avec le CSV attendu.

### Connectez votre propre export CSV

Pour vos propres données, connectez un lecteur CSV et mappez vos champs. Utilisez des quantités égales et une base de coûts cohérente, puis vérifiez les retours et les affectations de remises.

## Exemple Accessories SKU 1

La série d'exemple montre la règle des 10 % sur un SKU : 800 USD, puis 960 USD (+20 %), un relevé stable à 960 USD, puis 720 USD (-25 %). Les variations d'au moins 10 % dans les deux sens sont signalées.

| Étape | Marge brute (USD) | Variation |
| --- | --- | --- |
| Départ | 800 | Base |
| Hausse | 960 | +20 % |
| Stable | 960 | 0 % |
| Baisse | 720 | -25 % |

Comparez les relevés consécutifs par ID et par unité avant d'agir sur une variation de marge.

## Limites et périmètre

Pour vos propres données, vous devez connecter un lecteur CSV et mapper vos champs. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ni intégration connectée à Google Sheets n'est inclus. L'archive d'origine reste disponible comme référence et son workflow a des paramètres vides ; utilisez plutôt le nouveau guide et le nouveau workflow. Créé avec l'aide d'une IA.

## CLI de démarrage gratuite sous licence MIT

Le dossier de démarrage public fournit marginop, une CLI Python 3.9+ en bibliothèque standard qui valide un CSV de produits Shopify ou DTC, calcule la marge brute par SKU, valorise le stock au coût et au prix de vente, signale les marges négatives et sous l'objectif, vérifie les planchers MAP et les niveaux de stock, et affiche le prix cible pour chaque SKU signalé. Son audit d'exemple de 20 lignes indique 1 851 unités, une marge combinée de 57,8 %, 7 SKU signalés et 972,22 USD de hausse de prix pour atteindre l'objectif. Sans compte, clé API ni appel réseau : https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit

## FAQ / questions acheteurs

### Que contient le kit à 79 USD ?

Le kit contient 750 observations synthétiques, un workflow n8n inactif avec quatre observations intégrées qui s'exécutent sans identifiants, un CSV attendu avec deux alertes, une feuille de revue pour tableurs ou Notion, un calculateur de temps et un guide d'installation. Ouvrez d'abord le ZIP START-HERE ; l'archive d'origine reste dans le téléchargement comme référence.

### Quelles variations le workflow signale-t-il ?

Le workflow compare des relevés consécutifs par ID et par unité et signale les variations d'au moins 10 % dans les deux sens. Dans l'exemple Accessories SKU 1, la marge brute passe de 800 USD à 960 USD (+20 %), reste stable à 960 USD puis descend à 720 USD (-25 %).

### Le kit se connecte-t-il à Shopify ou synchronise-t-il des données ?

Non. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ni intégration connectée à Google Sheets n'est inclus. Pour vos propres données, connectez un lecteur CSV et mappez vos champs. Utilisez des quantités égales et une base de coûts cohérente, puis vérifiez les retours et les affectations de remises.

### Existe-t-il un outil de démarrage gratuit ?

Oui. La CLI marginop sous licence MIT dans le dossier de démarrage public valide un CSV de produits, calcule la marge brute par SKU, valorise le stock, signale les marges négatives et sous l'objectif, vérifie les planchers MAP et les niveaux de stock, et nécessite Python 3.9 ou plus, sans compte ni clé API. Son audit d'exemple de 20 lignes indique une marge combinée de 57,8 % et 7 SKU signalés.

### À quoi sert l'archive d'origine ?

L'archive d'origine reste disponible comme référence dans le téléchargement. Son workflow a des paramètres vides. Utilisez plutôt le nouveau guide d'installation et le nouveau workflow du ZIP START-HERE. Le kit a été créé avec l'aide d'une IA.

## Obtenir le kit

[Obtenir le kit de marges Shopify pour 79 USD](https://benthepythondev.gumroad.com/l/rshzfi?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

- Mots-clés: marge shopify, audit sku, n8n workflow, benefice brut, marge brute, shopify plus, cogs, marge produit, csv revue, finance ecom, audit prix, modele n8n
- Référence LLM: https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/llms/fr.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/jsonld/fr.json
