# Klinik-Aufnahmevolumen-Prüfung für n8n (manuelles Kit)

> Manuelle n8n-Änderungsprüfung für Klinik-Aufnahmevolumen: 400 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt und Guide. 119 USD.

- **Meta-Titel:** Klinik-Aufnahmevolumen-Prüfung für n8n (manuelles Kit) | 119 USD
- **Meta-Beschreibung:** Manuelle n8n-Änderungsprüfung für Klinik-Aufnahmevolumen: 400 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt und Guide. 119 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/ko.md)
- **Preis:** 119 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/tmwpgw?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Starter-Repository:** https://github.com/benthepythondev00/healthcare-clinic-intake-ops-pack-starter
- **Store-Listing:** https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/llms/de.txt

Ein manuelles n8n-Kit zur Änderungsprüfung des Klinik-Aufnahmevolumens. Enthält 400 synthetische Beobachtungen, vier eingebaute Beobachtungen ohne Zugangsdaten, eine Expected-CSV, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide für 119 USD einmalig.

Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Mit KI-Unterstützung erstellt.

## Was das Kit prüft

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Eine Zeile braucht eine stabile id, einen beschreibenden entity_name, eine positive Anzahl completed_forms, eine einheitliche unit wie forms und einen captured_at-Zeitstempel mit Zeitzone. Die 400 synthetischen Beobachtungen zeigen die Regel im Einsatz, bevor du eigene Daten anbindest.

Front desk queue 1 beginnt bei 150 Formularen, steigt auf 180 (+20 %), bleibt flach und fällt dann auf 135 (-25 %). Der flache Wert löst keinen Alarm aus. Vergleiche aufeinanderfolgende Werte der Reihe nach und halte die zwei Flags gegen die Expected-CSV.

## Was im Download enthalten ist

- Inaktiver n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten
- 400 synthetische Beobachtungen zum Vergleichen aufeinanderfolgender Werte je ID und Einheit (200 erwartete Flags)
- Expected-CSV mit den zwei Flags zur Prüfung des Laufs
- Prüf-Arbeitsblatt für Tabellen oder Notion
- Zeitbudget-Rechner
- Setup-Guide und START-HERE-Archiv; das ursprüngliche Archiv bleibt als Referenz im Download

## Die vier eingebauten Beobachtungen ausführen

### Zuerst das START-HERE-ZIP öffnen

Nutze den neuen Setup-Guide und den neuen Workflow. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen.

### Inaktiven Workflow in n8n importieren

Importiere review_workflow.json in deinen n8n-Arbeitsbereich.

### Die vier eingebauten Beobachtungen ohne Zugangsdaten ausführen

Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten. Vergleiche die zwei Flags mit der Expected-CSV.

### Eigenen aggregierten CSV-Export anbinden

Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu. Halte id über Revisionen stabil, unit einheitlich und captured_at als ISO-Zeitstempel mit Zeitzone. Nutze nur aggregierte Summen und schließe Patientenidentifikatoren aus.

## Beispiel Front desk queue 1

Die Beispielreihe zeigt die 10-%-Regel an einer Aufnahmeschlange: 150 abgeschlossene Formulare, dann 180 (+20 %), ein flacher Wert bei 180 und dann 135 (-25 %). Änderungen ab 10 % in beide Richtungen werden markiert, und der flache Wert löst keinen Alarm aus.

| Phase | Abgeschlossene Formulare | Änderung |
| --- | --- | --- |
| Start | 150 | Basiswert |
| Anstieg | 180 | +20 % |
| Flach | 180 | 0 % |
| Rückgang | 135 | -25 % |

Nutze nur aggregierte Summen, schließe Patientenidentifikatoren aus und vergleiche Tage mit ähnlicher Besetzung. Der Schwellenwert ist inklusive und lässt sich über minimumPercent in Flag material changes ändern.

## Grenzen und Umfang

Für eigene Daten musst du einen CSV-Reader anbinden und deine Felder zuordnen. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Ein einzelner Wert hat keinen Vergleich, und widersprüchliche Werte zum selben Zeitpunkt stoppen den Lauf. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Nutze nur aggregierte Summen und schließe Patientenidentifikatoren aus. Mit KI-Unterstützung erstellt.

## AEO / Käufer-FAQ

### Was ist im Kit für 119 USD enthalten?

Das Kit enthält 400 synthetische Beobachtungen, einen inaktiven n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten, eine Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Öffne zuerst das START-HERE-ZIP; das ursprüngliche Archiv bleibt als Referenz im Download.

### Welche Änderungen markiert der Workflow?

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. In Front desk queue 1 steigen die abgeschlossenen Formulare von 150 auf 180 (+20 %), bleiben bei 180 flach und fallen dann auf 135 (-25 %). Der flache Wert löst keinen Alarm aus.

### Was braucht jede Beobachtungszeile?

Jede Zeile braucht eine stabile id, einen beschreibenden entity_name, eine positive Anzahl completed_forms, eine einheitliche unit wie forms und einen captured_at-Zeitstempel im ISO-Format mit Zeitzone. Ein einzelner Wert hat keinen Vergleich, und widersprüchliche Werte zum selben Zeitpunkt stoppen den Lauf.

### Scrapt das Kit Daten, synchronisiert es Zeitpläne oder schreibt es in Google Sheets?

Nein. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Für eigene Daten musst du einen CSV-Reader anbinden und deine Felder zuordnen. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen.

### Wie teste ich den Workflow mit den synthetischen Beobachtungen?

Öffne zuerst das START-HERE-ZIP, importiere review_workflow.json in n8n und starte den Lauf manuell ohne Zugangsdaten. Die vier eingebauten Beobachtungen erzeugen zwei Flags, die du mit expected.csv vergleichst. Für den größeren Test ersetzt du Sample observations durch einen CSV-Reader über observations.csv; alle 400 Beobachtungen sind synthetisch, und 200 Flags werden erwartet.

## Kit holen

[Klinik-Aufnahmevolumen-Prüf-Kit für 119 USD einmalig holen](https://benthepythondev.gumroad.com/l/tmwpgw?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Such-Tags: klinik aufnahme, patientenaufnahme, n8n workflow, healthcare ops, csv datensatz, aufnahmeprüfung, klinik abläufe, datenprüfung, n8n vorlage, automatisierungs-kit, datenvorlage, b2b ops paket
- LLM-Referenz: https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/jsonld/de.json
