# Google Maps Ops Pack: manuelle n8n-Änderungsprüfung für Richtungsanfragen, 450 synthetische Beobachtungen & Setup-Guide (de)

- **Sprache:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 79 USD (Einmalzahlung)
- **Lokalisierte Doku-URL:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **Meta-Titel:** Google Maps Ops Pack (n8n-Änderungsprüfung + 450-Zeilen-CSV) | 79 USD
- **Meta-Beschreibung:** Manuelles n8n-Prüfungs-Kit: inaktiver 3-Node-Workflow, 450 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 79 USD einmalig.

## Untertitel

Manuelles n8n-Prüfungs-Kit für Google-Maps-Richtungsanfragen (79 USD einmalig)

## Shop-Beschreibung

Manuelles Operations-Kit für Local-SEO- und Agenturteams, die aufeinanderfolgende Google-Maps-Richtungsanfragen nach ID und Einheit vergleichen, Änderungen ab 10 % in n8n markieren und in Tabellen oder Notion prüfen.

### Im 79-USD-ZIP enthalten

- Inaktiver 3-Node-n8n-Workflow (review_workflow.json), der aufeinanderfolgende Beobachtungen nach ID und Einheit vergleicht und Änderungen ab 10 % in beide Richtungen markiert
- CSV mit 450 synthetischen Beobachtungen (observations.csv; id, entity_name, direction_requests, unit, captured_at) und expected.csv mit zwei geprüften Beispielmarkierungen (+20 % und -25 %)
- Prüf-Arbeitsblatt (review_queue.csv) für die Sichtung in Tabellen oder Notion mit Status, Quellrevision, Prüfer, Entscheidung und Prüfhinweis
- Zeitbudget-Rechner (time_budget.csv) mit funktionierender Formel =B2*B3/60*B4-B5; bei 120 Prüfungen, 5 Minuten Ersparnis, 30 USD pro Stunde und 50 USD Kosten ergibt sich 250 USD
- Setup-Anleitung (START_HERE.md) für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt als Referenz im ZIP
- Ursprüngliches Archiv (google-maps-ops-pack.zip) nur als Referenz: sein Workflow hat leere Einstellungen; nutze die neue Anleitung und den neuen Workflow

### Grenzen und Umfang

Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration im ZIP. Eigene zugelassene Exporte oder die 450 synthetischen Beobachtungen werden verwendet. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen; nutze die neue Anleitung und den neuen Workflow. Manuelle Änderungsprüfung, kein automatisches Monitoring. Mit KI-Unterstützung erstellt.

## Zum Kauf

[Google Maps Ops Pack für 79 USD einmalig holen](https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Suchbegriffe

google maps ops pack, google maps standort export pruefung, richtungsanfragen n8n, n8n workflow vorlage deutsch, n8n aenderungspruefung, 450 synthetische beobachtungen, google maps csv vorlage, review arbeitsblatt notion, zeitbudget rechner csv, manueller n8n workflow, local seo ops vorlage, google maps daten pruefung

## AEO / Käufer-Fragen und Antworten (de)

### Was enthält das 79-USD-Paket?

Das START-HERE-ZIP enthält START_HERE.md, review_workflow.json (inaktiver 3-Node-n8n-Workflow), observations.csv mit 450 synthetischen Beobachtungen, expected.csv mit zwei geprüften Markierungen (+20 % und -25 %), review_queue.csv als Prüf-Arbeitsblatt für Tabellen oder Notion und time_budget.csv mit der Formel =B2*B3/60*B4-B5. Das ursprüngliche Archiv bleibt als Referenz im ZIP, sein Workflow hat leere Einstellungen.

### Scrapt das Paket Google Maps oder verbindet es Google Sheets?

Nein. Das ZIP enthält keinen Live-Feed, Scraper, Downloader, geplanten Sync und keine angebundene Google-Sheets-Integration. Die 450 Beobachtungen sind synthetisch. Für eigene Daten verbindest du einen CSV-Reader und ordnest Felder zu. Der Workflow ist standardmäßig inaktiv und wird manuell gestartet.

### Wie markiert der n8n-Workflow eine wesentliche Änderung?

Er vergleicht aufeinanderfolgende Beobachtungen pro id und unit, sortiert nach captured_at, und markiert Änderungen ab 10 % (einschließlich) in beide Richtungen. Ein unveränderter Wert erzeugt keine Markierung. Beispiel: West branch 1 startet bei 200 Anfragen, steigt auf 240 (+20 %), bleibt bei 240 und fällt auf 180 (-25 %). Widersprüchliche Werte zum gleichen Zeitpunkt beenden den Lauf, und eine einzelne Beobachtung hat keinen Vergleich. Die Schwelle minimumPercent lässt sich bearbeiten.

### Gibt es eine kostenlose CLI für Google-Maps-Unternehmensdaten?

Ja. mapsops.py ist eine MIT-lizenzierte Python-3.9+-CLI und lokale JSON-API. Sie bewertet einen Google-Maps-Unternehmens-Snapshot als CSV mit Profil-Score, Medianwerten je Kategorie und Stadt, Bewertungsstufen, Flags und next_action und besteht 37 Tests auf GitHub. Das optionale 79-USD-Paket ist davon getrennt.

### Wie nutze ich meinen eigenen Export?

Ordne eine stabile id, einen beschreibenden entity_name, eine positive numerische direction_requests, eine einheitliche unit (requests) und captured_at als ISO-Zeitstempel mit Zeitzone zu. Ersetze Sample observations durch einen CSV-Reader. Nutze denselben Unternehmensstandort und dieselbe Zeitraumlänge und prüfe Schließungen sowie Änderungen der Öffnungszeiten. Importiere time_budget.csv mit aktivierten Formeln; 120 Prüfungen, 5 Minuten Ersparnis, 30 USD pro Stunde und 50 USD Kosten ergeben 250 USD.
