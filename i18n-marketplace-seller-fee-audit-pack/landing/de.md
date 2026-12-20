# Prüfung der Marktplatz-Verkäufergebühren für n8n (manuelles Kit)

> Manuelles n8n-Kit für Marktplatz-Verkäufergebühren: 800 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 79 USD.

- **Meta-Titel:** Prüfung der Marktplatz-Verkäufergebühren für n8n (manuelles Kit) | 79 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit für Marktplatz-Verkäufergebühren: 800 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 79 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ko.md)
- **Preis:** 79 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Shop-Listing:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/de.txt
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

Ein manuelles n8n-Kit zur Änderungsprüfung bei Verkäufergebühren auf Marktplätzen. Enthält 800 synthetische Beobachtungen, vier eingebaute Beobachtungen ohne Zugangsdaten, eine Expected-CSV, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide für 79 USD einmalig.

Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Mit KI-Unterstützung erstellt.

## Was das Kit prüft

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Die 800 synthetischen Beobachtungen zeigen die Regel im Einsatz, bevor eigene Daten angebunden werden. Bei einem eigenen Export vergleichst du dasselbe Bestellvolumen und prüfst Kategorieänderungen, Aktionen und Versandgebühren, bevor du auf ein Flag reagierst.

Outdoor SKU batch 1 beginnt bei 240 USD, steigt auf 288 USD (+20 %), bleibt flach und fällt dann auf 216 USD (-25 %). Vergleiche aufeinanderfolgende Werte in Reihenfolge und prüfe die zwei Flags gegen die Expected-CSV.

## Was im Download enthalten ist

- Inaktiver n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten
- 800 synthetische Beobachtungen zum Vergleichen aufeinanderfolgender Werte je ID und Einheit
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

Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu. Vergleiche dasselbe Bestellvolumen und prüfe Kategorieänderungen, Aktionen und Versandgebühren.

## Beispiel Outdoor SKU batch 1

Die Beispielreihe zeigt die 10-%-Regel an einer SKU: 240 USD, dann 288 USD (+20 %), ein flacher Wert bei 288 USD und dann 216 USD (-25 %). Änderungen ab 10 % in beide Richtungen werden markiert.

| Phase | Wert (USD) | Änderung |
| --- | --- | --- |
| Start | 240 | Basiswert |
| Anstieg | 288 | +20 % |
| Flach | 288 | 0 % |
| Rückgang | 216 | -25 % |

Vergleiche aufeinanderfolgende Werte je ID und Einheit, halte das Bestellvolumen gleich und prüfe Kategorieänderungen, Aktionen und Versandgebühren, bevor du auf eine Gebührenänderung reagierst.

## Grenzen und Umfang

Für eigene Daten muss ein CSV-Reader angebunden und die Felder müssen zugeordnet werden. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Das ursprüngliche Archiv bleibt als Referenz verfügbar und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Mit KI-Unterstützung erstellt.

## Kostenlose MIT-Starter-CLI

Das öffentliche Starter-Repository enthält feeaudit.py, eine Python-3.9+-CLI nur mit Standardbibliothek und eine lokale schreibgeschützte JSON-API, die eine Marktplatz-Settlement-CSV prüft: Gesamtgebühren, Gebührenquote, Take Rate, Nettoumsatz, Nettogewinn, Nettomarge, Gewinn pro Einheit, Marktplatzübersichten und Flags. In der enthaltenen Stichprobe mit 16 fiktiven SKUs aus fünf Marktplätzen meldet sie 58.010,00 USD Bruttoumsatz, 16.288,23 USD Gebühren, 28,1 % Gebührenquote, 39.491,47 USD Nettoumsatz, 5.174,17 USD Nettogewinn und 9,7 % Nettomarge bei 1 Zeile ohne COGS. Kein Konto, kein API-Schlüssel und kein Netzwerkaufruf: https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

## AEO / Käufer-FAQ

### Was ist im 79-USD-Kit enthalten?

Das Kit enthält 800 synthetische Beobachtungen, einen inaktiven n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten, eine Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Öffne zuerst das START-HERE-ZIP; das ursprüngliche Archiv bleibt als Referenz im Download.

### Welche Änderungen markiert der Workflow?

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Im Beispiel Outdoor SKU batch 1 steigt der Wert von 240 USD auf 288 USD (+20 %), bleibt flach bei 288 USD und fällt dann auf 216 USD (-25 %).

### Scrapt das Kit Marktplätze oder synchronisiert es Daten?

Nein. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu.

### Gibt es eine kostenlose Version?

Ja. Die kostenlose MIT-Starter-CLI feeaudit.py auf GitHub prüft eine Marktplatz-Settlement-CSV mit Python 3.9+ und der Standardbibliothek, schreibt eine angereicherte CSV, eine Markdown-Zusammenfassung und JSON und bietet eine lokale schreibgeschützte JSON-API. Die Beispielstichprobe enthält 16 fiktive SKUs von Amazon, eBay, Etsy, Walmart und TikTok Shop. Sie braucht kein Konto, keinen API-Schlüssel und keinen Netzwerkaufruf.

### Ist das Kit eine Buchhaltungs-, Steuer- oder Anlageberatung?

Nein. Die 10-%-Regel und die Flags der kostenlosen CLI sind Screening-Heuristiken, die Zeilen zur Prüfung zeigen. Bestätige Gebührenkategorien, Erstattungen und fehlende COGS anhand deiner Settlement-Berichte, bevor du auf ein Flag reagierst. Die Beispielzeilen sind fiktiv.

## Zum Kauf

[Marktplatz-Gebührenprüfungs-Kit für 79 USD holen](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Suchbegriffe: verkäufergebühren, marktplatzgebühren, n8n workflow, gebührenprüfung, gewinnmarge, nettomarge, ecommerce csv, settlement csv, amazon gebühren, etsy gebühren, n8n vorlage, margenprüfung
- LLM-Referenz: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/jsonld/de.json
