# Suivre les variations des lectures vidéo Instagram dans n8n sans flux en direct

> Comparez des lectures successives de vidéos Instagram par ID et unité dans n8n. 400 observations synthétiques, alertes attendues, feuille de revue, calculateur de budget temps et guide d'installation pour 59 USD paiement unique.

- **Langue:** `fr` (Français)
- **URL du produit:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Prix:** 59 USD (paiement unique)
- **Copie d'atterrissage localisée:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md
- **Copie d'atterrissage en anglais:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Brouillon de fiche produit:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/fr.txt
- **Langues:** [English](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md)

Un kit manuel pour les équipes social media et analytics : importez le workflow inactif à 3 nœuds dans n8n, comparez des lectures successives de vidéos par ID et unité, signalez les changements de 10% ou plus et triez-les dans un tableur ou Notion. L'échantillon de 400 lignes est synthétique. Utilisez votre propre export autorisé pour de vraies revues.

**59 USD paiement unique sur Gumroad. Les quatre observations intégrées s'exécutent sans identifiants ni connexion Instagram. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus.**

## Ce que fait le kit

Ce kit manuel examine des compteurs de lectures vidéo Instagram exportés. Le workflow n8n inactif compare des lectures successives par ID et unité et signale les changements de 10% ou plus dans les deux sens. Le ZIP contient un échantillon synthétique de 400 lignes, deux alertes attendues, une feuille de revue, un calculateur de budget temps et un guide d'installation. Pour vos exports réels, vous connectez votre propre lecteur CSV et mappez vos champs.

### Fichiers du ZIP START-HERE

- Workflow n8n inactif à 3 nœuds (review_workflow.json) qui compare des lectures successives par ID et unité et signale les changements de 10% ou plus dans les deux sens
- CSV de 400 observations synthétiques (observations.csv; id, entity_name, video_plays, unit, captured_at) et expected.csv avec deux alertes d'exemple vérifiées (+20% et -25%)
- Feuille de revue (review_queue.csv) pour trier dans un tableur ou Notion
- Calculateur de budget temps (time_budget.csv) avec une formule fonctionnelle pour les heures gagnées et l'économie nette mensuelle
- Guide d'installation (START_HERE.md) pour l'import, le mappage des champs et les limites ; l'archive d'origine reste dans le ZIP pour référence
- L'archive d'origine reste disponible pour référence ; son workflow a des réglages vides et vous utilisez à la place le nouveau guide et le nouveau workflow

## Exemple travaillé : Studio reel 1

Studio reel 1 commence à 5 000 lectures, monte à 6 000 (+20%), reste stable puis descend à 4 500 (-25%). Les quatre observations intégrées dans review_workflow.json produisent ces deux alertes, et expected.csv liste les mêmes deux alertes pour comparaison.

Pour observations.csv synthétique complet de 400 lignes, attendez 200 alertes sur 100 séries de quatre lectures chacune. Utilisez vos propres insights exportés pour le travail réel, comparez des fenêtres de temps égales et séparez les lectures sponsorisées.

## Configurer le workflow

### Ouvrir le ZIP START-HERE et importer le workflow

Ouvrez d'abord START_HERE.md. Importez review_workflow.json dans n8n et lancez le workflow inactif manuellement. Les quatre observations intégrées s'exécutent sans identifiants, sans connexion Instagram et sans appel réseau.

### Comparer les deux alertes intégrées

Lancez le workflow et ouvrez le nœud Flag material changes. Comparez les deux sorties avec expected.csv : +20% et -25% pour Studio reel 1. La lecture stable ne déclenche aucune alerte, et le seuil inclut 10% dans les deux sens. Modifiez minimumPercent dans le nœud Code pour le changer.

### Tester les 400 observations synthétiques

Remplacez Sample observations par un lecteur CSV qui renvoie un élément par ligne depuis observations.csv. Les 400 observations sont synthétiques. Attendez 200 alertes : deux par série sur 100 séries de quatre lectures chacune.

### Mapper votre propre export

Connectez un lecteur CSV et mappez vos champs : id stable entre les révisions, entity_name descriptif, video_plays positif et numérique, unit constant (plays) et captured_at un horodatage ISO avec fuseau horaire. Convertissez d'abord les valeurs dans la même unité. Une seule observation n'a pas de comparaison et des lectures contradictoires à un même instant arrêtent l'exécution. Comparez des fenêtres égales et séparez les lectures sponsorisées.

### Trier avec la feuille et le budget temps

Utilisez review_queue.csv dans un tableur ou Notion, regroupez par status et filtrez les changements unreviewed. Notez la révision source, le relecteur et la décision avant d'agir. Importez time_budget.csv avec les formules activées et remplacez B2 à B5 par des valeurs mesurées : 120 revues, 5 minutes gagnées chacune, 30 USD de l'heure et 50 USD de coûts donnent 250 USD. Le workflow n'écrit aucune feuille de calcul.

## Limites et périmètre

- Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus.
- Le kit examine des compteurs exportés de lectures vidéo. Il ne télécharge pas de vidéos Instagram, ne lit pas de comptes privés et ne contourne pas les contrôles d'accès.
- Les quatre observations intégrées s'exécutent sans identifiants. Pour vos propres données, connectez un lecteur CSV et mappez vos champs.
- L'archive d'origine reste dans le ZIP pour référence et son workflow a des réglages vides. Utilisez plutôt le nouveau guide et le nouveau workflow.
- Kit indépendant, non affilié ni approuvé par Instagram ou Meta. Créé avec l'aide d'une IA.

## Questions et réponses des acheteurs (fr)

### Le pack télécharge-t-il des vidéos Instagram ou extrait-il des données en direct ?

Non. C'est un kit manuel de revue des changements dans n8n pour vos propres insights exportés de lectures vidéo Instagram. Aucun flux en direct, scraper, téléchargeur, synchronisation planifiée ou intégration Google Sheets connectée n'est inclus. Les quatre observations intégrées s'exécutent sans identifiants et l'échantillon de 400 lignes est synthétique.

### Que contient le kit à 59 USD ?

Le ZIP START-HERE contient un workflow n8n inactif à 3 nœuds (review_workflow.json), 400 observations synthétiques (observations.csv), expected.csv avec deux alertes d'exemple (+20% et -25%), une feuille de revue (review_queue.csv), un calculateur de budget temps (time_budget.csv) et un guide d'installation (START_HERE.md). L'archive d'origine reste disponible pour référence avec son workflow aux réglages vides.

### Comment le workflow signale-t-il les changements ?

Il compare des lectures successives par ID et unité et signale les changements de 10% ou plus dans les deux sens. Dans l'exemple intégré, Studio reel 1 commence à 5 000 lectures, monte à 6 000 (+20%), reste stable puis descend à 4 500 (-25%). La lecture stable ne déclenche aucune alerte et une seule observation n'a pas de comparaison. Des lectures contradictoires au même instant arrêtent l'exécution. Modifiez minimumPercent dans le nœud Flag material changes pour changer le seuil inclusif.

### Puis-je utiliser mon propre export d'insights vidéo Instagram ?

Oui. Connectez un lecteur CSV et mappez vos champs vers id, entity_name, video_plays, unit et captured_at. Gardez id stable entre les révisions, entity_name descriptif, video_plays positif et numérique, unit constant (plays) et captured_at un horodatage ISO avec fuseau horaire. Comparez des fenêtres égales et séparez les lectures sponsorisées. Pour le test synthétique complet de 400 lignes, attendez 200 alertes. Le calculateur de budget temps démarre à 120 revues, 0 minute gagnée, 30 USD de l'heure et 0 USD de frais avec la formule =B2*B3/60*B4-B5 ; avec 5 minutes gagnées et 50 USD de coûts, il renvoie 250 USD.

### Combien coûte le pack et où l'acheter ?

Le pack coûte 59 USD paiement unique sur Gumroad. Gumroad gère le paiement et la livraison numérique comme marchand de référence. Après l'achat, ouvrez d'abord le ZIP START-HERE, importez review_workflow.json dans n8n et exécutez-le manuellement sans identifiants.

## Obtenir le kit

59 USD paiement unique sur Gumroad pour le ZIP START-HERE : workflow n8n inactif à 3 nœuds, 400 observations synthétiques, alertes attendues, feuille de revue, calculateur de budget temps et guide d'installation. Gumroad gère le paiement et la livraison numérique comme marchand de référence.

- **Acheter sur Gumroad (59 USD paiement unique):** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Lire la version anglaise:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md

Prix et faits du pack vérifiés le 2026-12-20 sur la fiche Gumroad en ligne https://benthepythondev.gumroad.com/l/hngpcu. Les copies localisées pour de, es, fr, pt-BR, ja et ko sont générées à partir de i18n/locales.json et i18n/store-listings.json par scripts/build_i18n_docs.py.
