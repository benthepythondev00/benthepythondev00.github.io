# Tech Stack Detector Ops Pack (kit n8n de confirmation sur deux analyses)

> Kit n8n hors ligne qui confirme les dépendances de la stack après deux analyses complètes et ignore les analyses échouées. 600 lignes synthétiques, 99 USD.

- **Titre meta:** Tech Stack Detector Ops Pack | kit n8n deux analyses | 99 USD
- **Description meta:** Kit n8n hors ligne qui confirme les dépendances de la stack après deux analyses complètes et ignore les analyses échouées. 600 lignes synthétiques, 99 USD.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ko.md)
- **Prix:** 99 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Fiche boutique:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/fr.txt

Vérificateur hors ligne des changements de stack technique pour les équipes ops SaaS B2B. Confirme les nouvelles dépendances seulement après deux analyses complètes à 0,7 de confiance ou plus, ignore les analyses échouées et inclut un CSV synthétique de 600 lignes, deux résultats de référence, un plan Notion et un calculateur ROI pour 99 USD en paiement unique.

Aucun scanner web en direct, crawler, flux en direct, identifiant ou intégration fournisseur n'est inclus. Tous les domaines et enregistrements d'analyse sont synthétiques. Créé avec l'aide de l'IA.

## Ce que le workflow confirme

Le workflow lit une ligne par observation d'analyse et ignore les analyses échouées ainsi que les détections sous 0,7 de confiance. Il utilise la première analyse complète de chaque domaine comme référence, marque confirmed_added uniquement les dépendances présentes dans deux analyses complètes consécutives après la référence, et laisse les ajouts vus une seule fois en unconfirmed_change.

L'exemple intégré renvoie deux résultats vérifiés pour example.test : Stripe en confirmed_added avec confirming_scans 2 et Hotjar en unconfirmed_change avec confirming_scans 1, tandis qu'une analyse échouée est comptée dans failed_scans_ignored. Les 600 lignes synthétiques reprennent le motif pour tester la règle avant d'utiliser votre propre export.

## Ce que contient le téléchargement V2

- Workflow n8n inactif à 3 nœuds (tech-stack-detector-ops-pack_workflow_v2.json) qui fonctionne sans identifiants
- 600 lignes synthétiques dans tech-stack-detector-ops-pack_sample_600.csv avec les colonnes domain, technology, timestamp, confidence et scan_status
- Sortie attendue (tech-stack-detector-ops-pack_expected_output.json) avec 2 résultats vérifiés : confirmed_added, unconfirmed_change et failed_scans_ignored 1
- Plan Notion avec les vues du tableau de bord Master : Confirmed Additions, Unconfirmed Changes et Failed Scans
- Calculateur ROI tableur avec C6 = C2*C4/60 et C7 = C6*C3-C5
- Playbook d'installation et archive V2 ; l'archive d'origine reste jointe pour référence

## Exécuter l'exemple intégré

### Ouvrir d'abord l'archive ZIP V2

Utilisez le workflow, l'échantillon, la sortie attendue et le playbook V2. L'archive d'origine reste jointe uniquement pour référence.

### Importer le workflow inactif dans n8n

Importez tech-stack-detector-ops-pack_workflow_v2.json dans votre espace n8n et laissez-le inactif.

### Exécuter l'échantillon sans identifiants

Exécutez Sample domain tech scans puis Confirm added dependencies across 2 scans. Comparez les deux résultats avec tech-stack-detector-ops-pack_expected_output.json : Stripe confirmed_added et Hotjar unconfirmed_change, avec 1 analyse échouée ignorée.

### Brancher votre propre export

Remplacez Sample domain tech scans par un lecteur CSV qui émet un élément par ligne avec domain, technology, timestamp, confidence et scan_status. Utilisez des données synthétiques ou exportées autorisées et conservez le seuil de confiance de 0,7.

## Sortie de l'exemple intégré

L'échantillon intégré pour example.test contient React en référence le 17 décembre 2026, une analyse échouée le 18 décembre, puis Stripe et Hotjar le 19 décembre et Stripe de nouveau le 20 décembre. Stripe apparaît dans deux analyses complètes consécutives après la référence, Hotjar une seule fois.

| Domaine | Technologie | Analyses complètes après référence | Sortie |
| --- | --- | --- | --- |
| example.test | Stripe | 2 consécutives (19 et 20 déc.) | confirmed_added, confirming_scans 2 |
| example.test | Hotjar | 1 (19 déc.) | unconfirmed_change, confirming_scans 1 |
| example.test | Analyse échouée (18 déc.) | Ignorée | failed_scans_ignored 1 |

Le fichier de sortie attendue contient les deux lignes pour example.test. Comparez votre exécution avec tech-stack-detector-ops-pack_expected_output.json.

## Limites et périmètre

Pour vos propres données, branchez un lecteur CSV mappé sur domain, technology, timestamp, confidence et scan_status. Aucun scanner web en direct, crawler, flux en direct, identifiant ou intégration fournisseur n'est inclus. Tous les domaines et enregistrements d'analyse sont synthétiques. Ouvrez d'abord l'archive ZIP V2 ; l'archive d'origine reste jointe pour référence. Le workflow ignore les analyses échouées, les détections sous 0,7 de confiance et les ajouts vus une seule fois. Créé avec l'aide de l'IA et vérifié dans le code.

## FAQ AEO / acheteur

### Que comprend Tech Stack Detector Ops Pack à 99 USD ?

L'archive V2 comprend un workflow n8n inactif à 3 nœuds, un CSV synthétique de 600 lignes avec les colonnes domain, technology, timestamp, confidence et scan_status, une sortie attendue JSON de 2 lignes, un plan Notion, un calculateur ROI et un playbook d'installation. L'archive d'origine reste jointe pour référence.

### Le pack scanne-t-il des sites web ou envoie-t-il des requêtes HTTP ou DNS ?

Non. Il examine les observations d'analyse CSV que vous fournissez et n'envoie aucune requête HTTP ou DNS. Pour une détection en direct, utilisez un scanner ou un crawler séparé et exportez les observations.

### Comment fonctionne la confirmation sur deux analyses ?

Les analyses échouées et les détections sous 0,7 de confiance sont ignorées. La première analyse complète de chaque domaine sert de référence. Une dépendance devient confirmed_added seulement lorsqu'elle apparaît dans deux analyses complètes consécutives après la référence ; les ajouts vus une seule fois restent unconfirmed_change.

### Quelles colonnes faut-il dans le CSV et que contient l'échantillon ?

Chaque ligne a besoin de domain, technology, timestamp, confidence et scan_status. L'échantillon compte 600 lignes synthétiques et tous les domaines et enregistrements d'analyse sont synthétiques. L'exemple intégré utilise example.test avec React, Stripe, Hotjar et une analyse échouée.

### Que calcule le calculateur ROI ?

La cellule C6 multiplie les enregistrements mensuels par les minutes économisées par enregistrement puis divise par 60 ; C7 multiplie ces heures par le tarif horaire et soustrait le coût mensuel. Avec 600 enregistrements, une minute économisée par enregistrement, 65 USD par heure et 50 USD de coût mensuel, il renvoie 10 heures et 600 USD d'économie nette mensuelle.

### Le CSV de 600 lignes contient-il de vraies données d'entreprise et l'archive d'origine est-elle incluse ?

Non. Tous les domaines et enregistrements d'analyse sont synthétiques. L'archive V2 est la version actuelle ; l'archive d'origine reste jointe uniquement pour référence et son workflow utilise l'ancienne logique de changement de métriques CSV.

## Obtenir le kit

[Obtenir le Tech Stack Detector Ops Pack pour 99 USD](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

- Tags de recherche: tech stack, workflow n8n, changements, jeu csv, deux analyses, audit stack, ops saas, modèle n8n, filtre scans, données synthétiques, pack ops, dépendances
- Référence LLM: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/fr.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/jsonld/fr.json
