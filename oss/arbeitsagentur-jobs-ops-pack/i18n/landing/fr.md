# Exports d'offres Arbeitsagentur nettoyés en une commande Python

> CLI Python sous licence MIT qui normalise les exports d'offres Arbeitsagentur (CSV ou JSON) en flux sans doublons, CSV Google Sheets et rapport d'audit JSON.

- **Titre méta:** Arbeitsagentur Jobs Ops Pack (revue n8n + CSV 500 lignes) | 99 USD
- **Description méta:** Kit manuel de revue des changements n8n : workflow inactif à 3 nœuds, 500 observations synthétiques, signalements attendus, feuille de revue, calculateur de budget temps et guide d'installation. 99 USD achat unique.
- **Langues:** [English](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/) | [Deutsch](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md)

Une CLI gratuite qui lit un export d'offres Arbeitsagentur, aligne les en-têtes hétérogènes sur un schéma unique, écarte les références en double, signale salaires, dates, URL et booléens invalides, puis génère un CSV prêt pour Google Sheets et un JSON pour n8n ou un webhook. La commande monitor n'émet que les postes nouveaux ou modifiés.

Licence MIT. Python 3.11 ou plus récent. Bibliothèque standard uniquement, sans clé API ni appel réseau.

## Ce que fait job-ops

job-ops est un outil en ligne de commande Python sous licence MIT qui transforme les exports d'offres de la Bundesagentur für Arbeit en enregistrements propres et dédupliqués. Il lit le CSV ou le JSON, associe les alias de colonnes courants aux champs canoniques, écarte les références répétées, signale les salaires, horodatages, dates, URL et booléens invalides, et écrit cinq fichiers de sortie. La commande `monitor` conserve une empreinte par identifiant dans un fichier d'état local et n'émet que les lignes nouvelles ou modifiées, selon le principe `onlyChanges` et `monitorId` utilisé dans n8n.

### Conçu pour des alertes fiables et reproductibles

Une même entrée produit toujours des fichiers strictement identiques octet par octet, ce qui permet de comparer un export quotidien et de l'envoyer vers n8n, Google Sheets ou un webhook sans nettoyage manuel. En cas d'identifiant répété, la première ligne est conservée et les suivantes sont consignées dans `duplicates.csv`.

L'empreinte de suivi ignore `captured_at` afin qu'un nouvel horodatage de collecte ne déclenche pas de fausse alerte. Les nouvelles offres sortent en `new` et les offres modifiées en `changed`. Le fichier d'état est mis à jour de manière atomique après les sorties.

### Fichiers générés par exécution

- `jobs.jsonl`: enregistrements normalisés
- `jobs_handoff.json`: charge utile webhook ou n8n
- `sheets.csv`: prêt pour Google Sheets
- `duplicates.csv`: doublons écartés et motif
- `report.json`: comptages et avertissements

## Démarrage rapide

### Cloner le dépôt public

Python 3.11 ou supérieur suffit. Aucune dépendance externe à installer.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
```

### Normaliser votre export

Passez un fichier CSV ou JSON, ou `-` pour lire stdin, puis choisissez le dossier de sortie.

```bash
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

La commande affiche un résumé JSON sur une ligne et écrit les cinq fichiers :

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

### Vérifier le rapport, lancer monitor ou l'API locale

Ouvrez `out/report.json` et `out/duplicates.csv` pour examiner les alertes et doublons. Importez `out/sheets.csv` dans Google Sheets, exécutez `monitor` avant une étape n8n pour n'émettre que les nouveautés, ou démarrez l'API JSON locale en lecture seule avec `serve`. Ajoutez `--strict` pour échouer dès qu'une anomalie est détectée.

```bash
python3 job_ops.py audit examples/sample_jobs.csv
python3 job_ops.py monitor examples/sample_jobs.csv \
  --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
python3 job_ops.py payback
```

## Résultat du jeu d'essai

Le fichier [sample_jobs.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/sample_jobs.csv) contient 20 lignes couvrant la conversion UTC, une date sans heure, une référence dupliquée, un booléen invalide, un salaire non numérique, un salaire négatif, une URL invalide, un horodatage erroné, une date d'entrée invalide, un code devise incorrect, une référence manquante et un intitulé vide. La CLI retient 19 lignes sur 20, écarte 1 doublon et enregistre 10 avertissements.

- **20** lignes lues
- **19** offres retenues
- **1** doublon
- **10** avertissements

### Nombre d'avertissements de l'exemple par code

Un schéma d'exemple à 5 colonnes (`id, entity_name, metric_value, currency, captured_at`) est mappé directement par alias : `id` vers `job_id`, `entity_name` vers `employer` et `metric_value` vers `salary`. Voir [pack_schema_sample.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/pack_schema_sample.csv) ; les 5 lignes passent avec 0 avertissement.

## Commandes et sorties

| Commande | Fichiers écrits ou retour |
| --- | --- |
| `normalize INPUT --out DIR` | `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv`, `report.json` |
| `audit INPUT` | Même rapport en JSON sans écrire de fichiers |
| `monitor INPUT --state FILE --out DIR` | `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv`, `duplicates.csv`, `report.json` et mise à jour atomique de l'état |
| `serve INPUT --port 8765` | API JSON locale en lecture seule sur 127.0.0.1 : `/health`, `/schema`, `/summary`, `/jobs`, `/jobs/{job_id}` |
| `payback` | Valeur mensuelle du temps gagné, gain mensuel, délai de retour en jours et net sur un an |

Les en-têtes de `sheets.csv` sont `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`. La sortie de `monitor` ajoute la colonne `Change Type`.

## Modèle de rentabilité

`python3 job_ops.py payback` repose sur 4 heures économisées par semaine, 65 USD par heure, 0 USD par mois de SaaS remplacé et 99 USD d'achat unique, sur 52 semaines par an. Ce sont des paramètres modifiables, non une promesse d'économie.

| Indicateur | Valeur par défaut |
| --- | --- |
| Valeur mensuelle du temps | 1 126,67 USD |
| Gain mensuel | 1 126,67 USD |
| Délai de retour | 2,67 jours |
| Net première année après achat | 13 421,04 USD |

Personnalisez ces hypothèses via `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` et `--pack-price`.

## Ce que la CLI gratuite ne fait pas

- Elle ne fait aucun scraping de la Bundesagentur für Arbeit ni d'autres sites d'emploi, n'envoie aucun e-mail et n'appelle aucune API d'ATS ou de tableur.
- Elle ne stocke aucune donnée sur un serveur distant. Chaque commande lit vos fichiers locaux et n'écrit que dans `--out` et `--state`.
- Elle ne remplace pas un scénario n8n ; elle prépare des données JSON et CSV propres et détecte les évolutions d'une exécution à l'autre.
- Elle ne contient pas le workflow n8n, les 500 observations synthétiques, les signalements attendus, la feuille de revue, le calculateur de budget temps ni le guide d'installation du pack payant.

## Questions fréquentes

### La CLI job-ops est-elle réellement gratuite ?

Oui. La CLI du dépôt GitHub public est publiée sous licence MIT, sans compte, sans clé API, sans quota et sans appel réseau. Le pack optionnel Arbeitsagentur Jobs Ops Pack sur Gumroad coûte 99 USD en achat unique et inclut un workflow n8n inactif à 3 nœuds pour la revue des changements, 500 observations synthétiques, les signalements attendus, une feuille de revue pour tableurs ou Notion, un calculateur de budget temps et un guide d'installation.

### Quels formats d'entrée job-ops prend-il en charge ?

Il accepte les fichiers CSV UTF-8, les tableaux JSON d'objets ou les objets JSON contenant une liste rows, jobs, items ou data. Les noms de colonnes sont reconnus sans tenir compte de la casse, des espaces ni des tirets, y compris le schéma à 5 colonnes (id, entity_name, metric_value, currency, captured_at).

### Comment job-ops évite-t-il les alertes d'offres en double ?

La commande monitor enregistre une empreinte par job_id dans un fichier d'état local lié au monitor_id. Le champ captured_at est exclu de l'empreinte afin qu'une nouvelle date de collecte ne déclenche pas de faux positif. Les nouvelles offres sortent en new, les offres modifiées en changed et les autres sont ignorées.

### Que deviennent les lignes contenant des valeurs invalides ?

L'exécution continue sans erreur fatale. Les booléens invalides passent à false, une URL invalide est vidée, un salaire non numérique reste vide, un salaire négatif est conservé et signalé, une date invalide est vidée et un code devise incorrect est signalé dans report.json avec son numéro de ligne.

### La CLI gratuite effectue-t-elle du scraping ou envoie-t-elle mes fichiers en ligne ?

Non. Elle lit uniquement des fichiers locaux CSV ou JSON et n'écrit que dans le dossier --out et le fichier --state. Aucune requête externe n'est émise.

## Arbeitsagentur Jobs Ops Pack, 99 USD achat unique

Le pack payant ajoute un workflow n8n inactif à 3 nœuds pour la revue des changements, 500 observations synthétiques de postes, les signalements attendus, une feuille de revue pour tableurs ou Notion, un calculateur de budget temps et un guide d'installation. La CLI gratuite reste libre.

- **Obtenir le pack à 99 USD:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=fr
- **Lire le guide d'achat:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- **Dépôt starter MIT gratuit:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **URL de la documentation localisée:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md
- **Description de la boutique:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/fr.md

## Fichiers du dépôt

- [job_ops.py](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/job_ops.py)
- [README.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/context7.json)
- [LICENSE](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/LICENSE)

Publié le 2026-12-15, localisé le 2026-12-20 par benthepythondev. Starter gratuit pour Arbeitsagentur Jobs Ops Pack.
