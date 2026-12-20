# Zumper Rental Ops Pack: n8n-Mietänderungsprüfung, 600 Beobachtungen & Setup-Guide (de)

- **Gebietsschema:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 99 USD (einmalig)
- **Lokalisierte Landing-Copy:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/de.txt
- **Kostenlose MIT-Starter-CLI:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- **Meta-Titel:** Zumper Rental Ops Pack (n8n-Mietänderungsprüfung + CSV mit 600 Zeilen) | 99 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit zur Änderungsprüfung: inaktiver Workflow, 600 synthetische Monatsmiet-Beobachtungen, zwei erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.

## Untertitel

Manuelles n8n-Kit zur Änderungsprüfung für Monatsmiet-Beobachtungen (600 synthetische Zeilen, 10%-Markierungen), 99 USD einmalig

## Store-Beschreibung

Manuelles Betriebs-Kit für Hausverwaltungen und Vermietungsteams, die wiederkehrende Monatsmiet-Beobachtungen nach ID und Einheit vergleichen, Änderungen ab 10% in n8n markieren und in Tabellen oder Notion prüfen.

### Im 99-USD-ZIP enthalten

- Inaktiver n8n-Workflow, der aufeinanderfolgende Monatsmiet-Werte nach ID und Einheit vergleicht und Änderungen ab 10% in beide Richtungen markiert
- observations.csv mit 600 synthetischen Monatsmiet-Beobachtungen und expected.csv mit zwei Beispielmarkierungen (+20% und -25%)
- Prüf-Arbeitsblatt (review_queue.csv) für die Triage in Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv) mit funktionierender Formel für gesparte Stunden und monatliche Nettoersparnis
- Setup-Guide (START_HERE.md) für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt als Referenz im ZIP
- Das ursprüngliche Archiv bleibt als Referenz verfügbar; sein Workflow hat leere Einstellungen, und du nutzt stattdessen den neuen Guide und Workflow

### Grenzen und Umfang

Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Nutze deinen eigenen autorisierten Monatsmiet-Export oder die 600 synthetischen Beobachtungen. Dieses Kit prüft Mietänderungszeilen und ruft keine Angebote von Zumper ab, ruft keine Daten-API auf und liest keine Datenbank. Das ursprüngliche Archiv bleibt als Referenz im ZIP und sein Workflow hat leere Einstellungen; nutze den neuen Guide und Workflow. Unabhängiges Kit, weder mit Zumper verbunden noch von Zumper unterstützt. Mit KI-Unterstützung erstellt.

## Handlungsaufruf

[Zumper Rental Ops Pack für 99 USD einmalig holen](https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Such-Tags

zumper n8n, mietänderung, monatsmiete, n8n workflow, n8n template, preisprüfung, 600 beobachtungen, csv datensatz, notion worksheet, zeitbudget csv, 10 prozent flags, manuelles kit

## Käuferfragen und Antworten (de)

### Ruft das Paket Live-Angebote von Zumper ab oder holt es Mietdaten?

Nein. Es ist ein manuelles n8n-Kit zur Änderungsprüfung für deine eigenen autorisierten Monatsmiet-Exporte. Es enthält keinen Live-Feed, Scraper, Downloader, geplanten Sync und keine angebundene Google-Sheets-Integration. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten, und die Stichprobe mit 600 Zeilen ist synthetisch.

### Was ist im 99-USD-Kit enthalten?

Das START-HERE-ZIP enthält einen inaktiven n8n-Workflow (review_workflow.json), 600 synthetische Monatsmiet-Beobachtungen (observations.csv), eine erwartete CSV mit zwei Beispielmarkierungen (+20% und -25%), ein Prüf-Arbeitsblatt (review_queue.csv) für Tabellen oder Notion, einen Zeitbudget-Rechner (time_budget.csv) und einen Setup-Guide (START_HERE.md). Das ursprüngliche Archiv bleibt als Referenz mit leeren Workflow-Einstellungen verfügbar.

### Wie markiert der Workflow Mietänderungen?

Er vergleicht aufeinanderfolgende Werte nach ID und Einheit und markiert Änderungen ab 10% in beide Richtungen. Im eingebauten Beispiel startet Harbor studio 1 bei 1.800 USD, steigt auf 2.160 (+20%), bleibt flach und fällt dann auf 1.620 (-25%). Der flache Wert löst keinen Alarm aus, und eine einzelne Beobachtung hat keinen Vergleich. Widersprüchliche Werte zur selben Zeit stoppen den Lauf. Über die gesamte observations.csv erzeugen 300 der 600 synthetischen Werte Markierungen. Der Grenzwert von 10% ist einschließlich in beide Richtungen; ändere minimumPercent in Flag material changes, um ihn anzupassen.

### Kann ich meinen eigenen Monatsmiet-Export nutzen?

Ja. Verbinde einen CSV-Reader und ordne deinen eigenen autorisierten Export denselben Spalten zu: Halte id über Revisionen stabil, entity_name beschreibend, monthly_rent positiv und numerisch, unit einheitlich (USD) und captured_at als ISO-Zeitstempel mit Zeitzone. Rechne Beträge zuerst in dieselbe Einheit um. Vergleiche dieselbe Einheit und Mietdauer und trenne die ausgeschriebene Miete von Einzugsrabatten. Nutze die 600 synthetischen Beobachtungen, um Import und Feldzuordnung vor deinen eigenen Daten zu prüfen.

### Wie viel kostet das Paket und wo kaufe ich es?

Das Paket kostet 99 USD einmalig auf Gumroad. Gumroad übernimmt Checkout und digitale Lieferung als Merchant of Record. Öffne nach dem Kauf zuerst das START-HERE-ZIP, importiere dann review_workflow.json in n8n und starte ihn manuell ohne Zugangsdaten.
