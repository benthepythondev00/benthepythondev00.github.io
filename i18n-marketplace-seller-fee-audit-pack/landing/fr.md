# Revue des frais vendeur marketplace pour n8n (kit manuel)

> Kit n8n manuel pour les frais vendeur marketplace : 800 observations synthétiques, alertes de variation à 10 %, CSV attendu, feuille de revue, calculateur de temps et guide. 79 USD.

- **Titre meta:** Revue des frais vendeur marketplace pour n8n (kit manuel) | 79 USD
- **Description meta:** Kit n8n manuel pour les frais vendeur marketplace : 800 observations synthétiques, alertes de variation à 10 %, CSV attendu, feuille de revue, calculateur de temps et guide. 79 USD.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ko.md)
- **Prix:** 79 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Fiche boutique:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/fr.txt
- **Dépôt de départ MIT gratuit:** https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

Kit n8n manuel pour réviser les variations de frais vendeur marketplace. Comprend 800 observations synthétiques, quatre observations intégrées qui tournent sans identifiants, un CSV attendu, une feuille de revue pour tableurs ou Notion, un calculateur de temps et un guide d'installation pour 79 USD en paiement unique.

Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ni intégration Google Sheets connectée n'est inclus. Créé avec l'aide d'une IA.

## Ce que le kit vérifie

Le workflow compare des relevés consécutifs par ID et unité et signale les variations de 10 % ou plus dans les deux sens. Les 800 observations synthétiques montrent la règle en usage avant de connecter vos propres données. Pour votre propre export, comparez le même volume de commandes et vérifiez les changements de catégorie, les promotions et les frais de préparation et d'expédition avant d'agir sur une alerte.

Outdoor SKU batch 1 commence à 240 USD, monte à 288 USD (+20 %), reste stable puis descend à 216 USD (-25 %). Comparez les relevés consécutifs dans l'ordre et vérifiez les deux alertes par rapport au CSV attendu.

## Ce que contient le téléchargement

- Workflow n8n inactif avec quatre observations intégrées qui tournent sans identifiants
- 800 observations synthétiques pour comparer des relevés consécutifs par ID et unité
- CSV attendu avec les deux alertes pour vérifier votre exécution
- Feuille de revue pour tableurs ou Notion
- Calculateur de temps
- Guide d'installation et archive START-HERE ; l'archive d'origine reste dans le téléchargement comme référence

## Exécutez les quatre observations intégrées

### Ouvrez d'abord le ZIP START-HERE

Utilisez le nouveau guide d'installation et le nouveau workflow. L'archive d'origine reste disponible comme référence et son workflow a des paramètres vides.

### Importez le workflow inactif dans n8n

Importez le JSON du workflow dans votre espace de travail n8n.

### Exécutez les quatre observations intégrées sans identifiants

Les quatre observations intégrées tournent sans identifiants. Comparez les deux alertes avec le CSV attendu.

### Connectez votre propre export CSV

Pour vos propres données, connectez un lecteur CSV et mappez vos champs. Comparez le même volume de commandes et vérifiez les changements de catégorie, les promotions et les frais de préparation et d'expédition.

## Exemple Outdoor SKU batch 1

La série d'exemple montre la règle des 10 % sur une SKU : 240 USD, puis 288 USD (+20 %), un relevé stable à 288 USD, puis 216 USD (-25 %). Les variations de 10 % ou plus dans les deux sens sont signalées.

| Étape | Valeur (USD) | Variation |
| --- | --- | --- |
| Départ | 240 | Base |
| Hausse | 288 | +20 % |
| Stable | 288 | 0 % |
| Baisse | 216 | -25 % |

Comparez les relevés consécutifs par ID et unité, gardez le même volume de commandes et vérifiez les changements de catégorie, les promotions et les frais de préparation et d'expédition avant d'agir sur une variation de frais.

## Limites et périmètre

Pour vos propres données, vous devez connecter un lecteur CSV et mapper vos champs. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ni intégration Google Sheets connectée n'est inclus. L'archive d'origine reste disponible comme référence et son workflow a des paramètres vides ; utilisez plutôt le nouveau guide et le nouveau workflow. Créé avec l'aide d'une IA.

## CLI de départ MIT gratuite

Le dépôt public de départ fournit feeaudit.py, une CLI Python 3.9+ en bibliothèque standard et une API JSON locale en lecture seule qui audite un CSV de règlement de marketplace : frais vendeur totaux, taux de frais, take rate, revenu net, bénéfice net, marge nette, bénéfice par unité, synthèses par marketplace et alertes. Sur l'échantillon inclus de 16 SKU fictifs de cinq marketplaces, il indique 58 010,00 USD de revenu brut, 16 288,23 USD de frais, un taux de frais combiné de 28,1 %, 39 491,47 USD de revenu net, 5 174,17 USD de bénéfice net et une marge nette combinée de 9,7 %, avec 1 ligne sans COGS. Aucun compte, clé d'API ou appel réseau requis : https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

## FAQ acheteur (AEO)

### Que contient le kit à 79 USD ?

Le kit comprend 800 observations synthétiques, un workflow n8n inactif avec quatre observations intégrées qui tournent sans identifiants, un CSV attendu avec deux alertes, une feuille de revue pour tableurs ou Notion, un calculateur de temps et un guide d'installation. Ouvrez d'abord le ZIP START-HERE ; l'archive d'origine reste dans le téléchargement comme référence.

### Quelles variations le workflow signale-t-il ?

Le workflow compare des relevés consécutifs par ID et unité et signale les variations de 10 % ou plus dans les deux sens. Dans l'exemple Outdoor SKU batch 1, la valeur passe de 240 USD à 288 USD (+20 %), reste stable à 288 USD puis descend à 216 USD (-25 %).

### Le kit scrape-t-il les marketplaces ou synchronise-t-il des données ?

Non. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ni intégration Google Sheets connectée n'est inclus. Pour vos propres données, connectez un lecteur CSV et mappez vos champs.

### Existe-t-il une version gratuite ?

Oui. La CLI de départ gratuite feeaudit.py sous licence MIT sur GitHub audite un CSV de règlement de marketplace avec Python 3.9+ et la bibliothèque standard, ajoute un CSV enrichi, une synthèse Markdown et du JSON, et sert une API JSON locale en lecture seule. L'échantillon contient 16 SKU fictifs sur Amazon, eBay, Etsy, Walmart et TikTok Shop. Aucun compte, clé d'API ou appel réseau requis.

### Le kit est-il un conseil comptable, fiscal ou d'investissement ?

Non. La règle des 10 % et les alertes de la CLI gratuite sont des heuristiques de dépistage qui indiquent des lignes à examiner. Confirmez les catégories de frais, les remboursements et les COGS manquants dans vos rapports de règlement avant d'agir sur une alerte. Les lignes d'exemple sont fictives.

## Achat

[Obtenir le kit de frais vendeur pour 79 USD](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

- Tags de recherche: frais vendeur, frais marketplace, n8n workflow, audit des frais, marge nette, ecommerce csv, csv reglement, frais amazon, frais etsy, modele n8n, revue marge, ventes marketplace
- Référence LLM: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/fr.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/jsonld/fr.json
