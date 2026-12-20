# Zumper Rental Ops Pack: n8n-Mietänderungsprüfung, 600 Beobachtungen & Setup-Guide | 99 USD

> Manuelles n8n-Kit zur Änderungsprüfung: inaktiver Workflow, 600 synthetische Monatsmiet-Beobachtungen, zwei erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.

- **Meta-Titel:** Zumper Rental Ops Pack (n8n-Mietänderungsprüfung + CSV mit 600 Zeilen) | 99 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit zur Änderungsprüfung: inaktiver Workflow, 600 synthetische Monatsmiet-Beobachtungen, zwei erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ko.md)
- **Preis:** 99 USD (einmalig)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Store-Listing-Entwurf:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/de.txt

Ein manuelles Kit für Hausverwaltungen und Vermietungsteams: Importiere den inaktiven n8n-Workflow, vergleiche aufeinanderfolgende Monatsmiet-Werte nach ID und Einheit, markiere Änderungen ab 10% und prüfe sie in Tabellen oder Notion. Die Stichprobe mit 600 Zeilen ist synthetisch. Nutze deinen eigenen autorisierten Export für echte Prüfungen.

**99 USD einmalig auf Gumroad. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten oder Zumper-Login. Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten.**

## Was das Kit macht

Dieses manuelle Kit prüft exportierte monatliche Mietänderungen. Der inaktive n8n-Workflow vergleicht aufeinanderfolgende Werte nach ID und Einheit und markiert Änderungen ab 10% in beide Richtungen. Das START-HERE-ZIP enthält eine synthetische Stichprobe mit 600 Zeilen, zwei erwartete Markierungen, ein Prüf-Arbeitsblatt, einen Zeitbudget-Rechner und einen Setup-Guide. Für echte Exporte verbindest du einen eigenen CSV-Reader und ordnest deine Felder zu.

### Dateien im START-HERE-ZIP

- Inaktiver n8n-Workflow, der aufeinanderfolgende Monatsmiet-Werte nach ID und Einheit vergleicht und Änderungen ab 10% in beide Richtungen markiert
- observations.csv mit 600 synthetischen Monatsmiet-Beobachtungen und expected.csv mit zwei Beispielmarkierungen (+20% und -25%)
- Prüf-Arbeitsblatt (review_queue.csv) für die Triage in Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv) mit funktionierender Formel für gesparte Stunden und monatliche Nettoersparnis
- Setup-Guide (START_HERE.md) für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt als Referenz im ZIP
- Das ursprüngliche Archiv bleibt als Referenz verfügbar; sein Workflow hat leere Einstellungen, und du nutzt stattdessen den neuen Guide und Workflow

## Durchgerechnetes Beispiel: Harbor studio 1

Harbor studio 1 startet bei 1.800 USD, steigt auf 2.160 (+20%), bleibt flach und fällt dann auf 1.620 (-25%). Die vier eingebauten Beobachtungen erzeugen diese zwei Markierungen, und die erwartete CSV listet dieselben zwei Markierungen zum Vergleich.

Nutze die mitgelieferten CSV-Dateien mit der synthetischen Stichprobe von 600 Zeilen, um Import und Feldzuordnung zu prüfen. Für echte Arbeit nutzt du deinen eigenen autorisierten Export, vergleichst dieselbe Einheit und dieselbe Mietdauer und trennst die ausgeschriebene Miete von Einzugsrabatten.

## Workflow einrichten

### START-HERE-ZIP öffnen und Workflow importieren

Öffne zuerst das START-HERE-ZIP und lies START_HERE.md. Importiere die inaktive review_workflow.json in n8n und starte sie manuell. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten, Zumper-Login oder Netzwerkaufruf.

### Die zwei eingebauten Markierungen vergleichen

Starte den Workflow und vergleiche die zwei Ausgabeobjekte mit expected.csv: +20% und -25% für Harbor studio 1. Der flache Wert löst keinen Alarm aus, und der Grenzwert ist einschließlich 10% in beide Richtungen.

### Alle 600 synthetischen Beobachtungen testen

Ersetze die eingebaute Stichprobe durch einen CSV-Reader, der ein Element pro Zeile aus observations.csv liefert. Alle 600 Beobachtungen sind synthetisch, und die 10%-Regel markiert 300 davon; nutze die Datei, um Import und Feldzuordnung vor deinen eigenen Daten zu prüfen.

### Deinen eigenen Export zuordnen

Verbinde einen CSV-Reader und ordne deinen eigenen autorisierten Export denselben Spalten zu: Halte id über Revisionen stabil, entity_name beschreibend, monthly_rent positiv und numerisch, unit einheitlich (USD) und captured_at als ISO-Zeitstempel mit Zeitzone. Rechne Beträge zuerst in dieselbe Einheit um. Eine einzelne Beobachtung hat keinen Vergleich, und widersprüchliche Werte zur selben Zeit stoppen den Lauf. Vergleiche dieselbe Einheit und Mietdauer und trenne die ausgeschriebene Miete von Einzugsrabatten.

### Mit Arbeitsblatt und Zeitbudget triagieren

Nutze review_queue.csv in Tabellen oder Notion, gruppiere nach Status und filtere nach nicht geprüften Änderungen. Halte Quellrevision, Prüfer und Entscheidung fest, bevor du handelst. Importiere time_budget.csv mit aktivierten Formeln und ersetze B2 bis B5 durch gemessene Zahlen; bei 120 Prüfungen, je 5 gesparten Minuten, 30 USD pro Stunde und 50 USD Kosten bleibt netto 250 USD. Der Workflow schreibt keine Tabellen.

## Grenzen und Umfang

- Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten.
- Das Kit prüft deine eigenen autorisierten Monatsmiet-Exporte. Es ruft keine Angebote von Zumper oder anderen Portalen ab, ruft keine Daten-API auf und liest keine Datenbank.
- Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten. Für deine eigenen Daten verbindest du einen CSV-Reader und ordnest deine Felder zu.
- Das ursprüngliche Archiv bleibt als Referenz im ZIP und sein Workflow hat leere Einstellungen. Nutze stattdessen den neuen Guide und Workflow.
- Unabhängiges Kit, weder mit Zumper verbunden noch von Zumper unterstützt. Mit KI-Unterstützung erstellt.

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

## Kit holen

99 USD einmalig auf Gumroad für das START-HERE-ZIP: inaktiver n8n-Workflow, 600 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. Gumroad übernimmt Checkout und digitale Lieferung als Merchant of Record.

- **Auf Gumroad kaufen (99 USD einmalig):** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Such-Tags:** zumper n8n, mietänderung, monatsmiete, n8n workflow, n8n template, preisprüfung, 600 beobachtungen, csv datensatz, notion worksheet, zeitbudget csv, 10 prozent flags, manuelles kit
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/de.txt
- **Kostenlose MIT-Starter-CLI:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- JSON-LD: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/de.json

Preise und Paketfakten geprüft am 2026-12-20 anhand des Live-Gumroad-Angebots https://benthepythondev.gumroad.com/l/qulzg und des gelieferten START-HERE-ZIP. Die lokalisierten Fassungen für de, es, fr, pt-BR, ja und ko werden aus i18n-zumper-rental-ops-pack/locales.json und i18n-zumper-rental-ops-pack/store-listings.json von scripts/build_zumper_rental_ops_i18n.py erzeugt.
