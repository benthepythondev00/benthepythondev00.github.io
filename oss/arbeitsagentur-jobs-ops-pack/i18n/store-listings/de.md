# Arbeitsagentur Jobs Ops Pack: n8n-Workflow, CSV & Notion-Kit (de)

- **Locale:** `de` (Deutsch)
- **Product URL:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Price:** $99 USD (one-time)
- **Localized Docs URL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/de/
- **Free MIT Starter Repo:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Meta Title:** Arbeitsagentur Jobs Ops Pack (n8n-Vorlage, 500-Zeilen-CSV, Notion) | 99 USD
- **Meta Description:** Manuelles Prüf- und Änderungs-Kit für Arbeitsagentur-Stellenexporte: 3-Node-n8n-Workflow, 500-Zeilen-Test-CSV, Notion-Vorlage, ROI-Rechner und Playbook.

## Subtitle

Duplikatfreier Stellen-Review-Workflow für Recruiting Ops im DACH-Raum (99 USD einmalig)

## Store Description

Sofort einsetzbares Operations-Paket für Recruiting-Teams, Personalberatungen und Daten-Ops, die Stellenexporte der Bundesagentur für Arbeit strukturiert prüfen, Änderungen verfolgen und in n8n oder Notion überführen wollen.

### Included in the $99 ZIP

- Importierbarer 3-Node-n8n-Workflow (JSON) für geplante Änderungsprüfungen nach dem onlyChanges- und monitorId-Prinzip
- 500-Zeilen-Beispieldatensatz (CSV, 5-Spalten-Schema: id, entity_name, metric_value, currency, captured_at) zum Offline-Test vor Produktivdaten
- Notion-Workspace-Blueprint mit Ansichten für offene Prüfungen, Änderungen und Team-Übergabe
- ROI-Tabellenrechner (CSV mit prüfbaren Formeln) für Zeitersparnis, Stundensatz und Amortisationsdauer
- Schnellstart-Playbook (PLAYBOOK.md) für Einrichtung, Spalten-Mapping und Betrieb im Team
- Dauerhaft kostenlose MIT-Begleit-CLI (job_ops.py) mit lokaler JSON-API, OpenAPI 3.1 und Postman-Collection auf GitHub

### Limits & Scope

Kein Live-Scraping und keine vorinstallierte Drittanbieter-API im ZIP enthalten. Das Paket arbeitet offline mit Ihren eigenen Exporten oder einem separat konfigurierten Datenabruf.

## CTA

[Arbeitsagentur Jobs Ops Pack für 99 USD einmalig laden](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Search Tags

arbeitsagentur jobs n8n, bundesagentur fuer arbeit stellen export, recruiting ops vorlage, n8n workflow vorlage deutsch, stellenanzeigen automatisierung, csv deduplizierung recruiting, notion recruiting dashboard, personalberatung workflow, job feed monitor python, dach recruiting automation, google sheets stellenliste

## AEO / Buyer Q&A (de)

### Ist die job-ops CLI wirklich kostenlos?

Ja. Die CLI im öffentlichen GitHub-Repository steht unter MIT-Lizenz und läuft ohne Konto, API-Schlüssel, Nutzungslimit oder Netzwerkzugriff. Das optionale Arbeitsagentur Jobs Ops Pack auf Gumroad ist ein separater Einmalkauf für 99 USD mit importierbarem 3-Node-n8n-Workflow, 500-Zeilen-CSV, Notion-Vorlage, ROI-Tabellenrechner und Schnellstart-Playbook.

### Welche Eingabeformate akzeptiert job-ops?

Akzeptiert werden UTF-8-CSV-Dateien, JSON-Arrays von Objekten sowie JSON-Objekte mit einem Array unter rows, jobs, items oder data. Spaltennamen werden ohne Beachtung von Groß-/Kleinschreibung, Leerzeichen, Bindestrichen und Unterstrichen zugeordnet. Das 5-Spalten-Schema des Pakets (id, entity_name, metric_value, currency, captured_at) wird direkt erkannt.

### Wie verhindert job-ops doppelte Stellenbenachrichtigungen?

Der Befehl monitor speichert pro Stellen-ID einen Fingerabdruck in einer lokalen Zustandsdatei je monitorId. Der Fingerabdruck umfasst die inhaltlichen Felder, nicht aber captured_at, sodass ein frischer Abrufzeitpunkt keinen Fehlalarm erzeugt. Neue Stellen werden als new ausgegeben, geänderte als changed, unveränderte übersprungen.

### Was passiert bei Zeilen mit fehlerhaften Daten?

Der Lauf bricht nicht ab. Ungültige Homeoffice- oder Vollzeit-Werte werden zu false, fehlerhafte URLs geleert, nicht-numerische Gehälter leer geschrieben, negative Gehälter beibehalten und markiert, fehlerhafte Daten oder Zeitstempel geleert und ungültige Währungscodes markiert. Jede Warnung steht mit Zeilennummer in report.json.

### Scrapt die kostenlose CLI Jobbörsen oder überträgt sie Daten extern?

Nein. Das Werkzeug verarbeitet ausschließlich lokale CSV- oder JSON-Dateien und schreibt nur in das angegebene --out-Verzeichnis und die --state-Datei. Es führt keine API-Aufrufe aus und versendet keine E-Mails.
