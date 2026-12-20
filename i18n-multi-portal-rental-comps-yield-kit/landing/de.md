# Multi-Portal-Mietvergleich für n8n (manuelles Kit)

> Manuelles n8n-Kit für Mietvergleiche über Portale: 650 synthetische Beobachtungen, 10-%-Flags, Deduplizierung, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Guide. 99 USD.

- **Meta-Titel:** Multi-Portal-Mietvergleich für n8n (manuelles Kit) | 99 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit für Mietvergleiche über Portale: 650 synthetische Beobachtungen, 10-%-Flags, Deduplizierung, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Guide. 99 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/ko.md)
- **Preis:** 99 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/yphvuz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Shop-Listing:** https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/llms/de.txt
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit

Manuelles n8n-Kit zur Änderungsprüfung bei Mietvergleichen über mehrere Portale. Enthält 650 synthetische Beobachtungen, vier eingebaute Beobachtungen ohne Zugangsdaten, eine Expected-CSV, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide für 99 USD einmalig.

Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Mit KI-Unterstützung erstellt.

## Was das Kit prüft

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Er entfernt doppelte Einträge syndizierter Anzeigen und hält Schlafzimmer, Fläche und Mietdauer konstant, damit keine ungleichen Einheiten gemittelt werden. Die 650 synthetischen Beobachtungen zeigen die Regel im Einsatz, bevor eigene Daten angebunden werden.

Riverside two bedrooms 1 beginnt bei 2.200 USD, steigt auf 2.640 USD (+20 %), bleibt flach und fällt dann auf 1.980 USD (-25 %). Vergleiche aufeinanderfolgende Werte in Reihenfolge und prüfe die zwei Flags gegen die Expected-CSV.

## Was im Download enthalten ist

- Inaktiver n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten
- 650 synthetische Beobachtungen zum Vergleichen aufeinanderfolgender Werte je ID und Einheit
- Expected-CSV mit den zwei Flags zur Prüfung des Laufs
- Prüf-Arbeitsblatt für Tabellen oder Notion
- Zeitbudget-Rechner
- Setup-Guide und START-HERE-Archiv; das ursprüngliche Archiv bleibt als Referenz im Download

## Die vier eingebauten Beobachtungen ausführen

### Zuerst das START-HERE-ZIP öffnen

Nutze den neuen Setup-Guide und den neuen Workflow. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen.

### Inaktiven Workflow in n8n importieren

Importiere die Workflow-JSON in deinen n8n-Arbeitsbereich.

### Die vier eingebauten Beobachtungen ohne Zugangsdaten ausführen

Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten. Vergleiche die zwei Flags mit der Expected-CSV.

### Eigenen CSV-Export anbinden

Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu. Halte Schlafzimmer, Fläche und Mietdauer innerhalb einer Einheit konstant.

## Beispiel Riverside two bedrooms 1

Die Beispielreihe zeigt die 10-%-Regel an einer Zwei-Zimmer-Einheit: 2.200 USD, dann 2.640 USD (+20 %), ein flacher Wert bei 2.640 USD und dann 1.980 USD (-25 %). Änderungen ab 10 % in beide Richtungen werden markiert.

| Phase | Medianmiete (USD) | Änderung |
| --- | --- | --- |
| Start | 2.200 | Basiswert |
| Anstieg | 2.640 | +20 % |
| Flach | 2.640 | 0 % |
| Rückgang | 1.980 | -25 % |

Vergleiche aufeinanderfolgende Werte je ID und Einheit, bevor du auf eine Mietänderung reagierst.

## Grenzen und Umfang

Für eigene Daten muss ein CSV-Reader angebunden und die Felder müssen zugeordnet werden. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Das ursprüngliche Archiv bleibt als Referenz verfügbar und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Mit KI-Unterstützung erstellt.

## Kostenlose MIT-Starter-CLI

Das öffentliche Starter-Repository enthält rental_comps_ops.py, eine Python-3.9+-CLI nur mit Standardbibliothek und eine lokale schreibgeschützte JSON-API, die Mietwerte aus mehreren Portalen prüft, syndizierte Anzeigen dedupliziert, Mietspannen pro Quadratfuß berechnet und Kurzzeitmiet-Renditen bewertet. Kein Konto, kein API-Schlüssel und kein Netzwerkaufruf: https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit

## AEO / Käufer-FAQ

### Was ist im 99-USD-Kit enthalten?

Das Kit enthält 650 synthetische Beobachtungen, einen inaktiven n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten, eine Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Öffne zuerst das START-HERE-ZIP; das ursprüngliche Archiv bleibt als Referenz im Download.

### Welche Änderungen markiert der Workflow?

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Im Beispiel Riverside two bedrooms 1 steigt die Medianmiete von 2.200 USD auf 2.640 USD (+20 %), bleibt flach bei 2.640 USD und fällt dann auf 1.980 USD (-25 %).

### Scrapt das Kit Portale oder synchronisiert es Daten?

Nein. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu.

### Kann ich Anzeigen von mehreren Portalen deduplizieren?

Ja. Das Kit dedupliziert syndizierte Anzeigen und hält Schlafzimmer, Fläche und Mietdauer konstant, damit ungleiche Einheiten getrennt bleiben. Die kostenlose MIT-Starter-CLI berechnet aus denselben Zeilen Mietspannen pro Quadratfuß.

### Wofür ist das ursprüngliche Archiv?

Das ursprüngliche Archiv bleibt als Referenz im Download. Sein Workflow hat leere Einstellungen. Nutze stattdessen den neuen Setup-Guide und den neuen Workflow aus dem START-HERE-ZIP. Das Kit wurde mit KI-Unterstützung erstellt.

## Zum Kauf

[Multi-Portal-Mietvergleichs-Kit für 99 USD holen](https://benthepythondev.gumroad.com/l/yphvuz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Suchbegriffe: mietvergleich, mietspiegel, n8n workflow, mietrendite, immobilien csv, medianmiete, prüf arbeitsblatt, zeitbudget, deduplizierung, vermietung, n8n vorlage, hausverwaltung
- LLM-Referenz: https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/jsonld/de.json
