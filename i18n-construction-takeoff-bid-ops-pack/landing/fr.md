# Revue des modifications d'offres de construction pour n8n (kit manuel)

> Kit n8n manuel pour les révisions d'offres de construction : 550 observations synthétiques, alertes à 10 %, CSV attendu, feuille de revue, calculateur de temps et guide. 139 USD.

- **Titre meta:** Revue des modifications d'offres de construction pour n8n (kit manuel) | 139 USD
- **Description meta:** Kit n8n manuel pour les révisions d'offres de construction : 550 observations synthétiques, alertes à 10 %, CSV attendu, feuille de revue, calculateur de temps et guide. 139 USD.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/ko.md)
- **Prix:** 139 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/noheb?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Fiche boutique:** https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/llms/fr.txt
- **Dépôt de départ MIT gratuit:** https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack

Kit n8n manuel pour revoir les changements de montant d'offre de construction. Inclut 550 observations synthétiques, quatre observations intégrées qui tournent sans identifiants, un CSV attendu avec deux alertes, une feuille de revue pour tableurs ou Notion, un calculateur de budget temps et un guide d'installation pour 139 USD en paiement unique.

Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Créé avec l'aide d'une IA.

## Ce que vérifie le kit

Le workflow compare des lectures consécutives par ID et unité et signale les changements de 10 % ou plus dans les deux sens. Associez le corps de métier, le lot d'offre et le périmètre pour que des offres différentes ne soient jamais moyennées. Les 550 observations synthétiques montrent la règle en action avant de connecter vos propres données.

Level 2 framing 1 commence à 15 000 USD, monte à 18 000 USD (+20 %), reste stable puis descend à 13 500 USD (-25 %). Vérifiez la quantité de métré révisée et le taux unitaire par rapport à l'avenant, puis comparez les deux alertes au CSV attendu.

## Ce que contient le téléchargement

- Workflow n8n inactif avec quatre observations intégrées qui tournent sans identifiants
- 550 observations synthétiques pour comparer des lectures consécutives par ID et unité
- CSV attendu avec les deux alertes pour contrôler votre exécution
- Feuille de revue pour tableurs ou Notion
- Calculateur de budget temps
- Guide d'installation et archive START-HERE ; l'archive d'origine reste dans le téléchargement pour référence

## Exécuter les quatre observations intégrées

### Ouvrez d'abord le ZIP START-HERE

Utilisez le nouveau guide d'installation et le nouveau workflow. L'archive d'origine reste disponible pour référence et son workflow a des réglages vides.

### Importez le workflow inactif dans n8n

Importez le JSON du workflow dans votre espace de travail n8n.

### Exécutez les quatre observations intégrées sans identifiants

Les quatre observations intégrées tournent sans identifiants. Comparez les deux alertes au CSV attendu.

### Connectez votre propre export CSV

Pour vos propres données, connectez un lecteur CSV et mappez vos champs. Associez le corps de métier, le lot d'offre et le périmètre, et vérifiez la quantité de métré et le taux unitaire par rapport à l'avenant.

## Exemple Level 2 framing 1

La série d'exemple montre la règle des 10 % sur un lot d'offre : 15 000 USD, puis 18 000 USD (+20 %), une lecture stable à 18 000 USD, puis 13 500 USD (-25 %). Les changements de 10 % ou plus dans les deux sens sont signalés.

| Étape | Montant de l'offre (USD) | Changement |
| --- | --- | --- |
| Début | 15 000 | Référence |
| Hausse | 18 000 | +20 % |
| Stable | 18 000 | 0 % |
| Baisse | 13 500 | -25 % |

Associez le corps de métier, le lot d'offre et le périmètre, et vérifiez la quantité de métré et le taux unitaire par rapport à l'avenant avant d'agir sur une révision d'offre.

## Limites et périmètre

Pour vos propres données, vous devez connecter un lecteur CSV et mapper vos champs. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. L'archive d'origine reste disponible pour référence dans le téléchargement et son workflow a des réglages vides ; utilisez le nouveau guide et le nouveau workflow à la place. Créé avec l'aide d'une IA.

## CLI de départ MIT gratuite

Le dépôt public de départ fournit takeoffops, une CLI Python 3.9+ limitée à la bibliothèque standard qui valide un CSV de registre d'appels d'offres, calcule la valeur active des offres, le pipeline pondéré et le taux de succès, liste les échéances en retard et à venir et audite la marge entre quantité de métré et coût unitaire. Sur l'échantillon de 20 offres fourni, elle calcule 7 957 500,00 USD de valeur active, 2 316 025,00 USD de pipeline pondéré, 50,00 % de taux de succès et 1 047 890,00 USD (12,96 %) de marge de métré avec une offre à marge négative (BID-417). Aucun compte, clé API ou appel réseau requis : https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack

## FAQ acheteur / AEO

### Que contient le kit à 139 USD ?

Le kit contient 550 observations synthétiques, un workflow n8n inactif avec quatre observations intégrées qui tournent sans identifiants, un CSV attendu avec deux alertes, une feuille de revue pour tableurs ou Notion, un calculateur de budget temps et un guide d'installation. Ouvrez d'abord le ZIP START-HERE ; l'archive d'origine reste dans le téléchargement pour référence.

### Quels changements le workflow signale-t-il ?

Le workflow compare des lectures consécutives par ID et unité et signale les changements de 10 % ou plus dans les deux sens. Dans l'exemple Level 2 framing 1, le montant de l'offre passe de 15 000 USD à 18 000 USD (+20 %), reste stable à 18 000 USD puis descend à 13 500 USD (-25 %).

### Le kit récupère-t-il des données d'appels d'offres en direct ou synchronise-t-il Google Sheets ?

Non. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Pour vos propres données, connectez un lecteur CSV et mappez vos champs.

### Existe-t-il un départ open source gratuit ?

Oui. Le dépôt de départ MIT fournit la CLI takeoffops pour Python 3.9+ sans dépendance externe. Elle valide un CSV de registre d'appels d'offres, calcule la valeur active des offres, le pipeline pondéré et le taux de succès, liste les échéances et audite la marge entre quantité de métré et coût unitaire. L'échantillon fourni de 20 offres donne 7 957 500,00 USD de valeur active, 2 316 025,00 USD de pipeline pondéré et 12,96 % de marge de métré (une offre à marge négative, BID-417).

### À quoi sert l'archive d'origine ?

L'archive d'origine reste disponible pour référence dans le téléchargement. Son workflow a des réglages vides. Utilisez le nouveau guide d'installation et le nouveau workflow du ZIP START-HERE à la place. Le kit a été créé avec l'aide d'une IA.

## Obtenir le kit

[Obtenir le kit de revue d'offres pour 139 USD en paiement unique](https://benthepythondev.gumroad.com/l/noheb?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

- Mots-clés de recherche: offres construction, revue offres, workflow n8n, métré quantités, révision offre, chantier, estimation, revue csv, marge métré, modèle n8n, entrepreneurs, date limite
- Référence LLM: https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/llms/fr.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/jsonld/fr.json
