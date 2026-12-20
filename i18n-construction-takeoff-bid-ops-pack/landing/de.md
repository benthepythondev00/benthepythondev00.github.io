# Bauangebots-Revisionsprüfung für n8n (manuelles Kit)

> Manuelles n8n-Kit für Bauangebots-Revisionen: 550 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 139 USD.

- **Meta-Titel:** Bauangebots-Revisionsprüfung für n8n (manuelles Kit) | 139 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit für Bauangebots-Revisionen: 550 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 139 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/ko.md)
- **Preis:** 139 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/noheb?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Store-Eintrag:** https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/llms/de.txt
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack

Ein manuelles n8n-Kit zur Revisionsprüfung von Angebotssummen. Enthält 550 synthetische Beobachtungen, vier eingebaute Beobachtungen, die ohne Zugangsdaten laufen, ein Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide für einmalig 139 USD.

Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Mit KI-Unterstützung erstellt.

## Was das Kit prüft

Der Workflow vergleicht aufeinanderfolgende Werte nach ID und Einheit und markiert jede Änderung von 10 % oder mehr in beide Richtungen. Gleiche Gewerke, Angebotspakete und Leistungsbereiche zuordnen, damit ungleiche Angebote nie gemittelt werden. Die 550 synthetischen Beobachtungen zeigen die Regel im Einsatz, bevor eigene Daten angebunden werden.

Level 2 framing 1 startet bei 15.000 USD, steigt auf 18.000 USD (+20 %), bleibt flach und fällt dann auf 13.500 USD (-25 %). Prüfe die revidierte Mengenermittlung und den Einheitspreis gegen das Addendum und halte danach die zwei Flags gegen das Expected-CSV.

## Was im Download enthalten ist

- Inaktiver n8n-Workflow mit vier eingebauten Beobachtungen, die ohne Zugangsdaten laufen
- 550 synthetische Beobachtungen zum Vergleich aufeinanderfolgender Werte nach ID und Einheit
- Expected-CSV mit den zwei Flags zur Kontrolle des Laufs
- Prüf-Arbeitsblatt für Tabellen oder Notion
- Zeitbudget-Rechner
- Setup-Guide und START-HERE-Archiv; das ursprüngliche Archiv bleibt als Referenz im Download

## Die vier eingebauten Beobachtungen ausführen

### Zuerst das START-HERE-ZIP öffnen

Nutze den neuen Setup-Guide und den neuen Workflow. Das ursprüngliche Archiv bleibt als Referenz verfügbar und sein Workflow hat leere Einstellungen.

### Den inaktiven Workflow in n8n importieren

Importiere die Workflow-JSON in deinen n8n-Arbeitsbereich.

### Die vier eingebauten Beobachtungen ohne Zugangsdaten ausführen

Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten. Vergleiche die zwei Flags mit dem Expected-CSV.

### Eigenen CSV-Export anbinden

Für eigene Daten einen CSV-Reader anbinden und die Felder zuordnen. Gleiche Gewerke, Angebotspakete und Leistungsbereiche zuordnen und die revidierte Mengenermittlung sowie den Einheitspreis gegen das Addendum prüfen.

## Beispiel Level 2 framing 1

Die Beispielreihe zeigt die 10-%-Regel an einem Angebotspaket: 15.000 USD, dann 18.000 USD (+20 %), ein flacher Wert bei 18.000 USD und danach 13.500 USD (-25 %). Änderungen von 10 % oder mehr in beide Richtungen werden markiert.

| Phase | Angebotssumme (USD) | Änderung |
| --- | --- | --- |
| Start | 15.000 | Ausgangswert |
| Anstieg | 18.000 | +20 % |
| Flach | 18.000 | 0 % |
| Fall | 13.500 | -25 % |

Gleiche Gewerke, Angebotspakete und Leistungsbereiche zuordnen und die revidierte Mengenermittlung sowie den Einheitspreis gegen das Addendum prüfen, bevor du auf eine Angebotsrevision reagierst.

## Grenzen und Umfang

Für eigene Daten muss ein CSV-Reader angebunden und die Felder müssen zugeordnet werden. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Das ursprüngliche Archiv bleibt als Referenz im Download und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Mit KI-Unterstützung erstellt.

## Kostenlose MIT-Starter-CLI

Das öffentliche Starter-Repository liefert takeoffops, eine Python-3.9+-CLI nur mit der Standardbibliothek. Sie validiert eine Bieterprotokoll-CSV, berechnet aktiven Angebotswert, gewichtete Pipeline und Gewinnquote, listet überfällige und kommende Abgabefristen und prüft die Marge aus Mengenermittlung mal Einheitskosten. Auf dem beigefügten Beispiel mit 20 Geboten ergeben sich 7.957.500,00 USD aktiver Angebotswert, 2.316.025,00 USD gewichtete Pipeline, 50,00 % Gewinnquote und 1.047.890,00 USD (12,96 %) Takeoff-Marge mit einem negativen Margengebot (BID-417). Kein Konto, kein API-Schlüssel und kein Netzwerkaufruf nötig: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack

## AEO / Käufer-Fragen und Antworten

### Was ist im 139-USD-Kit enthalten?

Das Kit enthält 550 synthetische Beobachtungen, einen inaktiven n8n-Workflow mit vier eingebauten Beobachtungen, die ohne Zugangsdaten laufen, ein Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Öffne zuerst das START-HERE-ZIP; das ursprüngliche Archiv bleibt als Referenz im Download.

### Welche Änderungen markiert der Workflow?

Der Workflow vergleicht aufeinanderfolgende Werte nach ID und Einheit und markiert Änderungen von 10 % oder mehr in beide Richtungen. Im Beispiel Level 2 framing 1 steigt die Angebotssumme von 15.000 USD auf 18.000 USD (+20 %), bleibt bei 18.000 USD flach und fällt dann auf 13.500 USD (-25 %).

### Ruft das Kit Live-Angebotsdaten ab oder synchronisiert es Google Sheets?

Nein. Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Für eigene Daten einen CSV-Reader anbinden und die Felder zuordnen.

### Gibt es einen kostenlosen Open-Source-Starter?

Ja. Das MIT-Starter-Repository liefert die takeoffops-CLI für Python 3.9+ ohne Fremdabhängigkeiten. Sie validiert eine Bieterprotokoll-CSV, berechnet aktiven Angebotswert, gewichtete Pipeline und Gewinnquote, listet Fristen und prüft die Marge aus Mengenermittlung mal Einheitskosten. Das beigefügte Beispiel mit 20 Geboten ergibt 7.957.500,00 USD aktiven Angebotswert, 2.316.025,00 USD gewichtete Pipeline und 12,96 % Takeoff-Marge (ein negatives Margengebot, BID-417).

### Wofür ist das ursprüngliche Archiv da?

Das ursprüngliche Archiv bleibt als Referenz im Download. Sein Workflow hat leere Einstellungen. Nutze stattdessen den neuen Setup-Guide und den neuen Workflow aus dem START-HERE-ZIP. Das Kit wurde mit KI-Unterstützung erstellt.

## Zum Kit

[Bauangebots-Kit für 139 USD holen](https://benthepythondev.gumroad.com/l/noheb?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Suchbegriffe: bauangebote, angebotsprüfung, n8n workflow, mengenermittlung, angebotsrevision, baustelle, kalkulation, csv prüfung, takeoff marge, n8n vorlage, handwerker, abgabefrist
- LLM-Referenz: https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/jsonld/de.json
