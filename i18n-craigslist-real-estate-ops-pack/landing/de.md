# Craigslist Real Estate Ops Pack: n8n-Prüfung von Mietangeboten, 600 Beobachtungen & Setup-Guide | 99 USD

> Manuelles n8n-Kit zur Änderungsprüfung: inaktiver Workflow, 600 synthetische Beobachtungen zu Craigslist-Mietangeboten, zwei erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.

- **Meta-Titel:** Craigslist Real Estate Ops Pack (n8n-Mietprüfung + CSV mit 600 Zeilen) | 99 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit zur Änderungsprüfung: inaktiver Workflow, 600 synthetische Beobachtungen zu Craigslist-Mietangeboten, zwei erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ko.md)
- **Preis:** 99 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Store-Listing-Entwurf:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/de.txt

Ein manuelles Kit für Vermieter, Property Manager und Immobilien-Analysten: den inaktiven n8n-Workflow importieren, aufeinanderfolgende Monatsmieten nach Angebots-ID und Einheit vergleichen, Änderungen ab 10% markieren und in Tabellen oder Notion prüfen. Die Stichprobe mit 600 Zeilen ist synthetisch. Für echte Prüfungen nutzt du deinen eigenen, zulässigen Export.

**99 USD einmalig auf Gumroad. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten und ohne Verbindung zu Craigslist. Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten.**

## Was das Kit leistet

Dieses manuelle Kit prüft exportierte Monatsmieten aus Craigslist-Mietangeboten. Der inaktive n8n-Workflow vergleicht aufeinanderfolgende Werte nach Angebots-ID und Einheit und markiert Änderungen ab 10% in beide Richtungen. Das ZIP enthält eine synthetische Stichprobe mit 600 Zeilen, zwei erwartete Markierungen, ein Prüf-Arbeitsblatt, einen Zeitbudget-Rechner und einen Setup-Guide. Für eigene Exporte verbindest du einen CSV-Reader und ordnest deine Felder zu.

### Dateien im START-HERE-ZIP

- Inaktiver n8n-Workflow, der aufeinanderfolgende Monatsmieten aus Craigslist-Mietangeboten nach Angebots-ID und Einheit vergleicht und Änderungen ab 10% in beide Richtungen markiert
- CSV mit 600 synthetischen Beobachtungen zu Mieten in Mietangeboten und eine erwartete CSV mit zwei Beispielmarkierungen (+20% und -25%)
- Prüf-Arbeitsblatt für die Triage in Tabellen oder Notion
- Zeitbudget-Rechner mit funktionierender Formel für gesparte Stunden und monatliche Nettoersparnis
- Setup-Guide für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt im ZIP als Referenz
- Das ursprüngliche Archiv bleibt als Referenz verfügbar; sein Workflow hat leere Einstellungen, und du nutzt stattdessen den neuen Guide und Workflow

## Gerechnetes Beispiel: Maple duplex 1

Maple duplex 1 startet bei 1.600 USD, steigt auf 1.920 (+20%), bleibt flach und fällt dann auf 1.440 (-25%). Die vier eingebauten Beobachtungen erzeugen diese zwei Markierungen; die erwartete CSV listet dieselben zwei Markierungen zum Vergleich.

Für die synthetische Stichprobe mit 600 Zeilen nutzt du die mitgelieferten CSV-Dateien, um Import und Feldzuordnung zu prüfen. Für echte Arbeit nutzt du deine eigenen Angebots-Exporte, ordnest dieselbe Einheit und dieselbe Mietlaufzeit zu, trennst Nebenkosten und Einzugsrabatte ab und vergleichst gleiche Zeitfenster.

## Workflow einrichten

### START-HERE-ZIP öffnen und Workflow importieren

Öffne zuerst das START-HERE-ZIP und lies den Setup-Guide. Importiere den inaktiven Workflow in n8n und starte ihn manuell. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten, ohne Verbindung zu Craigslist und ohne Netzwerkaufruf.

### Die zwei eingebauten Markierungen vergleichen

Starte den Workflow und vergleiche die zwei Ausgaben mit der erwarteten CSV: +20% und -25% für Maple duplex 1. Der flache Wert löst keinen Alarm aus, und der Schwellenwert liegt einschließlich bei 10% in beide Richtungen.

### Alle 600 synthetischen Beobachtungen testen

Ersetze die eingebaute Stichprobe durch einen CSV-Reader, der pro Zeile aus den 600 synthetischen Beobachtungen ein Item liefert. Alle 600 Beobachtungen sind synthetisch; nutze sie, um Import und Feldzuordnung vor deinen eigenen Daten zu prüfen.

### Eigenen Mietexport zuordnen

Verbinde einen CSV-Reader und ordne deine eigenen exportierten Felder zu: Halte die Angebots-ID über Revisionen stabil, nutze eine Einheit pro Angebot, positive numerische Mietwerte und einen ISO-Zeitstempel mit Zeitzone. Ordne dieselbe Einheit und dieselbe Mietlaufzeit zu, trenne Nebenkosten und Einzugsrabatte ab und vergleiche gleiche Zeitfenster. Eine einzelne Beobachtung hat keinen Vergleich, und widersprüchliche Werte zur selben Zeit stoppen den Lauf.

### Mit Arbeitsblatt und Zeitbudget triagieren

Nutze das Prüf-Arbeitsblatt in Tabellen oder Notion, gruppiere nach Status und filtere nach ungeprüften Änderungen. Halte Quellrevision, Prüfer und Entscheidung fest, bevor du handelst. Importiere den Zeitbudget-Rechner mit aktivierten Formeln und ersetze die Eingaben durch gemessene Zahlen für gesparte Stunden und monatliche Nettoersparnis. Der Workflow schreibt keine Tabellen.

## Grenzen und Umfang

- Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten.
- Das Kit prüft exportierte Monatsmieten aus Craigslist-Mietangeboten. Es scrapt Craigslist nicht, umgeht keine Zugriffskontrollen und kontaktiert weder Vermieter noch Mieter.
- Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten. Für eigene Daten verbindest du einen CSV-Reader und ordnest deine Felder zu.
- Das ursprüngliche Archiv bleibt im ZIP als Referenz, und sein Workflow hat leere Einstellungen. Nutze stattdessen den neuen Guide und Workflow.
- Unabhängiges Kit, nicht mit Craigslist verbunden und nicht von Craigslist empfohlen. Mit KI-Unterstützung erstellt.

## Käuferfragen und Antworten (de)

### Durchsucht das Paket Craigslist live oder ruft es Angebote ab?

Nein. Es ist ein manuelles n8n-Kit zur Änderungsprüfung für deine eigenen exportierten Monatsmieten aus Craigslist-Mietangeboten. Es enthält keinen Live-Feed, Scraper, Downloader, geplanten Sync und keine angebundene Google-Sheets-Integration. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten, und die Stichprobe mit 600 Zeilen ist synthetisch.

### Was ist im 99-USD-Kit enthalten?

Das START-HERE-ZIP enthält einen inaktiven n8n-Workflow, 600 synthetische Beobachtungen zu Mieten in Mietangeboten, eine erwartete CSV mit zwei Beispielmarkierungen (+20% und -25%), ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Das ursprüngliche Archiv bleibt als Referenz mit leeren Workflow-Einstellungen verfügbar.

### Wie markiert der Workflow Mietänderungen?

Er vergleicht aufeinanderfolgende Werte nach Angebots-ID und Einheit und markiert Änderungen ab 10% in beide Richtungen. Im eingebauten Beispiel startet Maple duplex 1 bei 1.600 USD, steigt auf 1.920 (+20%), bleibt flach und fällt dann auf 1.440 (-25%). Der flache Wert löst keinen Alarm aus, und eine einzelne Beobachtung hat keinen Vergleich. Widersprüchliche Werte zur selben Zeit stoppen den Lauf. Der Grenzwert von 10% gilt in beide Richtungen inklusive; passe ihn für deine eigenen Reihen an.

### Kann ich meinen eigenen Export aus Craigslist-Mietangeboten nutzen?

Ja. Verbinde einen CSV-Reader und ordne deine eigenen exportierten Felder zu. Halte die Angebots-ID über Revisionen stabil, nutze eine Einheit pro Angebot, positive Zahlen und ISO-Zeitstempel mit Zeitzone. Ordne dieselbe Einheit und dieselbe Mietlaufzeit zu, trenne Nebenkosten und Einzugsrabatte ab und vergleiche gleiche Zeitfenster. Nutze die 600 synthetischen Beobachtungen, um Import und Feldzuordnung vor deinen eigenen Daten zu prüfen.

### Wie viel kostet das Paket und wo kaufe ich es?

Das Paket kostet 99 USD einmalig in USD auf Gumroad. Gumroad wickelt Checkout und digitalen Versand als Merchant of Record ab. Öffne nach dem Kauf zuerst das START-HERE-ZIP, importiere dann den inaktiven Workflow in n8n und starte ihn manuell ohne Zugangsdaten.

## Kit holen

99 USD einmalig auf Gumroad für das START-HERE-ZIP: inaktiver n8n-Workflow, 600 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. Gumroad wickelt Checkout und digitalen Versand als Merchant of Record ab.

- **Auf Gumroad kaufen (99 USD einmalig):** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Such-Tags:** craigslist miete, mietpreis prüfung, n8n workflow, n8n template, immobilien ops, änderungsprüfung, 600 beobachtungen, csv datensatz, notion worksheet, zeitbudget csv, miet-alerts, manuelles kit
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/jsonld/de.json

Preise und Paketangaben am 2026-12-20 gegen das Live-Gumroad-Angebot https://benthepythondev.gumroad.com/l/vsdwj geprüft. Die Übersetzungen für de, es, fr, pt-BR, ja und ko werden aus i18n-craigslist-real-estate-ops-pack/locales.json und i18n-craigslist-real-estate-ops-pack/store-listings.json von scripts/build_craigslist_real_estate_ops_i18n.py erzeugt.
