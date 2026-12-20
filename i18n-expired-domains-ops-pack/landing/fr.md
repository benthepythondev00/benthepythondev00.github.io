# Expired Domains Ops Pack : tri hors ligne des échéances et changements de statut de domaines dans n8n

> Tri hors ligne de candidats de domaine dans n8n : répartit 400 lignes synthétiques en upcoming_expiry, status_changed et past_expiry_status_unconfirmed. 3 résultats de référence, plan Notion et calculatrice. 59 USD.

- **Titre meta:** Expired Domains Ops Pack : tri hors ligne échéances et statut dans n8n | 59 USD
- **Description meta:** Tri hors ligne de candidats de domaine dans n8n : répartit 400 lignes synthétiques en upcoming_expiry, status_changed et past_expiry_status_unconfirmed. 3 résultats de référence, plan Notion et calculatrice. 59 USD.
- **Langues:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **Prix:** 59 USD (paiement unique)
- **URL du produit:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Fiche boutique:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/fr.md
- **Référence LLM:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/fr.txt

Un kit hors ligne pour n8n qui sépare les échéances de domaine proches des changements de statut confirmés au registre. Comprend un workflow à 3 nœuds, 400 lignes synthétiques, 3 résultats de référence vérifiés, un plan Notion et une calculatrice de tableur pour 59 USD une seule fois.

Une date d'échéance ne confirme jamais la disponibilité à l'enregistrement. Aucun outil d'interrogation WHOIS/RDAP, intégration d'achat chez un registraire ou source de données en direct n'est inclus. Créé avec l'aide d'une IA et vérifié dans le code.

## Ce que sépare le workflow V2

Le workflow à 3 nœuds regroupe les instantanés par domaine, compare le dernier statut à l'instantané précédent et classe chaque domaine dans upcoming_expiry, status_changed ou past_expiry_status_unconfirmed. Une échéance dans les 30 jours sans changement de statut va dans upcoming_expiry, un changement de statut entre instantanés va dans status_changed et une date d'échéance passée sans changement de statut confirmé va dans past_expiry_status_unconfirmed. Si aucun cas ne s'applique, le domaine reste dans monitored_unchanged.

Chaque résultat conserve available_confirmed: false et la note indiquant qu'une date d'échéance seule n'établit jamais la disponibilité à l'enregistrement. L'échantillon synthétique de 400 lignes couvre 300 domaines uniques et se répartit en 100 upcoming_expiry, 99 status_changed et 101 past_expiry_status_unconfirmed.

## Ce que contient le ZIP V2 à 59 USD

- Workflow n8n inactif à 3 nœuds expired-domains-ops-pack_workflow_v2.json pour Domain Expiry and Status Split
- CSV d'échantillon synthétique de 400 lignes expired-domains-ops-pack_sample_400.csv avec les colonnes domain, observed_date, status et expiry_date
- Sortie attendue expired-domains-ops-pack_expected_output.json avec 3 résultats de référence vérifiés
- Plan d'espace de travail Notion dans NOTION_TEMPLATE.md avec 3 vues de revue
- Calculatrice de tableur expired-domains-ops-pack_calculator.csv avec formules d'heures économisées et d'économie nette
- Playbook de configuration et ZIP V2 V2-expired-domains-ops-pack.zip ; l'archive d'origine reste jointe pour référence

## Exécuter l'échantillon intégré sans identifiants

### Ouvrez d'abord le ZIP V2

Utilisez V2-expired-domains-ops-pack.zip et son playbook de configuration. L'archive d'origine reste jointe uniquement pour référence.

### Importez expired-domains-ops-pack_workflow_v2.json dans n8n

Laissez le workflow inactif. Il n'utilise que des nœuds n8n intégrés et ne demande aucun identifiant ni clé API externe.

### Exécutez l'échantillon intégré et vérifiez 3 résultats

Exécutez Sample domain registry snapshots puis Split upcoming expiry vs status changes. Comparez la sortie avec expired-domains-ops-pack_expected_output.json : alpha.example est upcoming_expiry dans 6 jours, beta.example est status_changed à -9 jours et gamma.example est past_expiry_status_unconfirmed à -18 jours.

### Remplacez l'échantillon par votre propre export CSV

Mappez votre export autorisé sur domain, observed_date, status et expiry_date et testez d'abord sur le CSV synthétique de 400 lignes. Importez ensuite la calculatrice CSV avec l'évaluation des formules activée et remplacez C2 à C5 par vos mesures.

## Les 3 résultats de référence vérifiés

L'échantillon intégré comporte 5 lignes sur 3 domaines et produit ces 3 éléments de sortie. Chaque résultat conserve available_confirmed à false.

| Domaine | Statut | Échéance | Bucket |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry, 6 jours |
| beta.example | pending_delete | 2026-12-10 | status_changed, -9 jours |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed, -18 jours |

Une date d'échéance seule n'établit jamais la disponibilité à l'enregistrement. Vérifiez séparément la disponibilité actuelle chez le registraire avant d'agir sur un domaine.

## Limites et portée

Tous les domaines et dates sont synthétiques. Aucun outil d'interrogation WHOIS/RDAP, intégration d'achat chez un registraire, flux en direct, identifiant ou intégration fournisseur n'est inclus. L'archive d'origine reste jointe pour référence ; utilisez le ZIP V2 et le workflow V2. Créé avec l'aide d'une IA et vérifié dans le code.

## FAQ acheteurs et AEO

### Que contient le kit V2 à 59 USD ?

Le ZIP V2 contient un workflow n8n inactif à 3 nœuds (expired-domains-ops-pack_workflow_v2.json), 400 lignes synthétiques avec domain, observed_date, status et expiry_date, une sortie JSON attendue avec 3 résultats de référence vérifiés, un plan Notion avec 3 vues, une calculatrice de tableur et un playbook de configuration. Ouvrez d'abord le ZIP V2 ; l'archive d'origine reste jointe pour référence.

### Comment le workflow choisit-il chaque bucket ?

Il regroupe les lignes par domaine et trie les instantanés par observed_date. Un changement de statut entre les deux derniers instantanés devient status_changed. Sinon, une échéance antérieure à la date observée devient past_expiry_status_unconfirmed, une échéance dans les 30 jours devient upcoming_expiry et les domaines ultérieurs inchangés restent monitored_unchanged. Chaque élément conserve available_confirmed: false.

### Une date d'échéance signifie-t-elle que le domaine est disponible à l'enregistrement ?

Non. Une date d'échéance seule n'établit jamais la disponibilité à l'enregistrement. Chaque sortie met available_confirmed à false et ajoute cette note. Vérifiez séparément la disponibilité en direct chez le registraire ; aucun outil WHOIS/RDAP ni intégration d'achat chez un registraire n'est inclus.

### Comment exécuter l'échantillon intégré sans identifiants ?

Ouvrez le ZIP V2, importez expired-domains-ops-pack_workflow_v2.json dans n8n et laissez-le inactif. Exécutez Sample domain registry snapshots puis Split upcoming expiry vs status changes. Comparez les 3 résultats avec expired-domains-ops-pack_expected_output.json.

### Quelles sont les limites et y a-t-il des données en direct ?

Aucune donnée en direct n'est incluse. Tous les domaines et dates de l'échantillon sont synthétiques ; il n'y a ni interrogation WHOIS/RDAP, ni intégration d'achat chez un registraire, ni scraper, ni synchronisation planifiée. Apportez votre propre export CSV autorisé d'instantanés et mappez ses colonnes. Créé avec l'aide d'une IA et vérifié dans le code.

## Obtenir le kit

[Obtenir Expired Domains Ops Pack pour 59 USD](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr)

- Termes de recherche: domaines expirés, expiration domaine, statut domaine, workflow n8n, modèle n8n, domaines portfolio, seo ops, revue csv, suivi domaines, validation données, plan notion, workflow hors ligne
- Référence LLM: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/fr.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/fr.json
