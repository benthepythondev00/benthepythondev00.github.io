# Shopify Plus SKU-Margenprüfung für n8n (manuelles Kit)

> Manuelles n8n-Kit für Shopify-Plus-SKU-Margen: 750 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Guide. 79 USD.

- **Meta-Titel:** Shopify Plus SKU-Margenprüfung für n8n (manuelles Kit) | 79 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit für Shopify-Plus-SKU-Margen: 750 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Guide. 79 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/landing/ko.md)
- **Preis:** 79 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/rshzfi?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Shop-Listing:** https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/llms/de.txt
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit

Manuelles n8n-Kit zur Änderungsprüfung bei Shopify-Plus-SKU-Margen. Enthält 750 synthetische Beobachtungen, vier eingebaute Beobachtungen ohne Zugangsdaten, eine Expected-CSV, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide für 79 USD einmalig.

Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Mit KI-Unterstützung erstellt.

## Was das Kit prüft

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Nutze gleiche Mengen und eine einheitliche Kostenbasis und prüfe Retouren sowie Rabattzuordnungen. Die 750 synthetischen Beobachtungen zeigen die Regel im Einsatz, bevor eigene Daten angebunden werden.

Accessories SKU 1 beginnt bei 800 USD, steigt auf 960 USD (+20 %), bleibt flach und fällt dann auf 720 USD (-25 %). Vergleiche aufeinanderfolgende Werte in Reihenfolge und prüfe die zwei Flags gegen die Expected-CSV.

## Was im Download enthalten ist

- Inaktiver n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten
- 750 synthetische Beobachtungen zum Vergleichen aufeinanderfolgender Werte je ID und Einheit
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

Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu. Nutze gleiche Mengen und eine einheitliche Kostenbasis und prüfe Retouren sowie Rabattzuordnungen.

## Beispiel Accessories SKU 1

Die Beispielreihe zeigt die 10-%-Regel an einem SKU: 800 USD, dann 960 USD (+20 %), ein flacher Wert bei 960 USD und dann 720 USD (-25 %). Änderungen ab 10 % in beide Richtungen werden markiert.

| Phase | Bruttogewinn (USD) | Änderung |
| --- | --- | --- |
| Start | 800 | Basiswert |
| Anstieg | 960 | +20 % |
| Flach | 960 | 0 % |
| Rückgang | 720 | -25 % |

Vergleiche aufeinanderfolgende Werte je ID und Einheit, bevor du auf eine Margenänderung reagierst.

## Grenzen und Umfang

Für eigene Daten muss ein CSV-Reader angebunden und die Felder müssen zugeordnet werden. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Das ursprüngliche Archiv bleibt als Referenz verfügbar und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Mit KI-Unterstützung erstellt.

## Kostenlose MIT-Starter-CLI

Der öffentliche Starter-Ordner enthält marginop, eine Python-3.9+-CLI nur mit Standardbibliothek, die eine Shopify- oder DTC-Produkt-CSV validiert, die Bruttomarge je SKU berechnet, den Lagerbestand zu Kosten und Verkaufspreis bewertet, negative und unter dem Ziel liegende Margen markiert, MAP-Untergrenzen und Lagerbestände prüft und den Zielpreis je markiertem SKU ausgibt. Der Beispiel-Audit mit 20 Zeilen meldet 1.851 Einheiten, 57,8 % gemischte Marge, 7 markierte SKUs und 972,22 USD Preiserhöhung bis zum Ziel. Kein Konto, kein API-Schlüssel und kein Netzwerkaufruf: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit

## AEO / Käufer-FAQ

### Was ist im 79-USD-Kit enthalten?

Das Kit enthält 750 synthetische Beobachtungen, einen inaktiven n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten, eine Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Öffne zuerst das START-HERE-ZIP; das ursprüngliche Archiv bleibt als Referenz im Download.

### Welche Änderungen markiert der Workflow?

Der Workflow vergleicht aufeinanderfolgende Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Im Beispiel Accessories SKU 1 steigt der Bruttogewinn von 800 USD auf 960 USD (+20 %), bleibt flach bei 960 USD und fällt dann auf 720 USD (-25 %).

### Verbindet das Kit Shopify oder synchronisiert es Daten?

Nein. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Für eigene Daten bindest du einen CSV-Reader an und ordnest deine Felder zu. Nutze gleiche Mengen und eine einheitliche Kostenbasis und prüfe Retouren sowie Rabattzuordnungen.

### Gibt es ein kostenloses Starter-Tool?

Ja. Die MIT-lizenzierte marginop-CLI im öffentlichen Starter-Ordner validiert eine Produkt-CSV, berechnet die Bruttomarge je SKU, bewertet den Lagerbestand, markiert negative und unter dem Ziel liegende Margen, prüft MAP-Untergrenzen und Lagerbestände und braucht Python 3.9 oder neuer, kein Konto und keinen API-Schlüssel. Der Beispiel-Audit mit 20 Zeilen meldet 57,8 % gemischte Marge und 7 markierte SKUs.

### Wofür ist das ursprüngliche Archiv?

Das ursprüngliche Archiv bleibt als Referenz im Download. Sein Workflow hat leere Einstellungen. Nutze stattdessen den neuen Setup-Guide und den neuen Workflow aus dem START-HERE-ZIP. Das Kit wurde mit KI-Unterstützung erstellt.

## Zum Kauf

[Shopify-Margen-Kit für 79 USD holen](https://benthepythondev.gumroad.com/l/rshzfi?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Suchbegriffe: shopify marge, sku prüfung, n8n workflow, bruttogewinn, bruttomarge, shopify plus, cogs, produktmarge, csv prüfung, ecommerce finanz, preisprüfung, n8n vorlage
- LLM-Referenz: https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/jsonld/de.json
