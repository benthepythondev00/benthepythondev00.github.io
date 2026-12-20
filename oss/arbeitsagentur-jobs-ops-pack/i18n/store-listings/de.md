# Arbeitsagentur Jobs Ops Pack: n8n-Änderungsprüfung, 500 Beobachtungen & Setup-Guide (de)

- **Sprache:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 99 USD (Einmalzahlung)
- **Lokalisierte Doku-URL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Meta-Titel:** Arbeitsagentur Jobs Ops Pack (n8n-Änderungsprüfung + 500-Zeilen-CSV) | 99 USD
- **Meta-Beschreibung:** Manuelles n8n-Änderungsprüfungs-Kit: inaktiver 3-Node-Workflow, 500 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.

## Untertitel

Manuelles n8n-Änderungsprüfungs-Kit für Arbeitsagentur-Beobachtungen offener Stellen (99 USD einmalig)

## Shop-Beschreibung

Manuelles Operations-Kit für Recruiting- und Datenteams, die wiederkehrende Arbeitsagentur-Beobachtungen offener Stellen nach ID und Einheit vergleichen, Änderungen ab 10 % in n8n markieren und in Tabellen oder Notion prüfen.

### Im 99-USD-ZIP enthalten

- Inaktiver 3-Node-n8n-Workflow (JSON), der aufeinanderfolgende Beobachtungen nach ID und Einheit vergleicht und Änderungen ab 10 % in beide Richtungen markiert
- CSV mit 500 synthetischen Beobachtungen (id, entity_name, open_roles, unit, captured_at) und expected.csv mit zwei geprüften Beispielmarkierungen (+20 % und -25 %)
- Prüf-Arbeitsblatt (review_queue.csv) für die Sichtung in Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv) mit funktionierender Formel für gesparte Stunden und monatliche Nettoersparnis
- Setup-Anleitung (START_HERE.md) für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt als Referenz im ZIP
- Dauerhaft kostenlose MIT-Begleit-CLI (job_ops.py) mit lokaler JSON-API, OpenAPI 3.1 und Postman-Collection auf GitHub

### Grenzen und Umfang

Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration im ZIP. Eigene zugelassene Exporte oder die 500 synthetischen Beobachtungen werden verwendet. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen; nutze die neue Anleitung und den neuen Workflow. Mit KI-Unterstützung erstellt.

## Zum Kauf

[Arbeitsagentur Jobs Ops Pack für 99 USD einmalig holen](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Suchbegriffe

arbeitsagentur jobs n8n, bundesagentur fuer arbeit stellen export, recruiting ops vorlage, n8n workflow vorlage deutsch, stellenanzeigen automatisierung, csv deduplizierung recruiting, notion review arbeitsblatt, n8n aenderungspruefung, job feed monitor python, dach recruiting automation, google sheets stellenliste

## AEO / Käufer-Fragen und Antworten (de)

### Ist die job-ops CLI wirklich kostenlos?

Ja. Die CLI im öffentlichen GitHub-Repository steht unter MIT-Lizenz und läuft ohne Konto, API-Schlüssel, Nutzungslimit oder Netzwerkzugriff. Das optionale Arbeitsagentur Jobs Ops Pack auf Gumroad ist ein separater Einmalkauf für 99 USD mit einem inaktiven 3-Node-n8n-Änderungsprüfungs-Workflow, 500 synthetischen Beobachtungen, erwarteten Markierungen, einem Prüf-Arbeitsblatt, einem Zeitbudget-Rechner und einer Einrichtungsanleitung.

### Welche Eingabeformate akzeptiert job-ops?

Akzeptiert werden UTF-8-CSV-Dateien, JSON-Arrays von Objekten sowie JSON-Objekte mit einem Array unter rows, jobs, items oder data. Spaltennamen werden ohne Beachtung von Groß-/Kleinschreibung, Leerzeichen, Bindestrichen und Unterstrichen zugeordnet. Das 5-Spalten-Beispielschema (id, entity_name, metric_value, currency, captured_at) wird direkt erkannt.

### Wie verhindert job-ops doppelte Stellenbenachrichtigungen?

Der Befehl monitor speichert pro Stellen-ID einen Fingerabdruck in einer lokalen Zustandsdatei je monitorId. Der Fingerabdruck umfasst die inhaltlichen Felder, nicht aber captured_at, sodass ein frischer Abrufzeitpunkt keinen Fehlalarm erzeugt. Neue Stellen werden als new ausgegeben, geänderte als changed, unveränderte übersprungen.

### Was passiert bei Zeilen mit fehlerhaften Daten?

Der Lauf bricht nicht ab. Ungültige Homeoffice- oder Vollzeit-Werte werden zu false, fehlerhafte URLs geleert, nicht-numerische Gehälter leer geschrieben, negative Gehälter beibehalten und markiert, fehlerhafte Daten oder Zeitstempel geleert und ungültige Währungscodes markiert. Jede Warnung steht mit Zeilennummer in report.json.

### Scrapt die kostenlose CLI Jobbörsen oder überträgt sie Daten extern?

Nein. Das Werkzeug verarbeitet ausschließlich lokale CSV- oder JSON-Dateien und schreibt nur in das angegebene --out-Verzeichnis und die --state-Datei. Es führt keine API-Aufrufe aus und versendet keine E-Mails.
