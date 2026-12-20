# Legal-Intake-Backlog-Prüfung für n8n (manuelles Kit)

> Manuelle n8n-Änderungsprüfung für das Legal-Intake-Backlog: 400 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt und Guide. 129 USD.

- **Meta-Titel:** Legal-Intake-Backlog-Prüfung für n8n (manuelles Kit) | 129 USD
- **Meta-Beschreibung:** Manuelle n8n-Änderungsprüfung für das Legal-Intake-Backlog: 400 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt und Guide. 129 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ko.md)
- **Preis:** 129 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Store-Listing:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/de.txt
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

Ein manuelles n8n-Kit zur Änderungsprüfung des Legal-Intake-Backlogs. Enthält 400 synthetische Beobachtungen, vier eingebaute Beobachtungen ohne Zugangsdaten, eine Expected-CSV, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide für 129 USD einmalig.

Kein Live-Feed, kein Scraper, kein Downloader, kein geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Mit KI-Unterstützung erstellt.

## Was das Kit prüft

Der Workflow vergleicht aufeinanderfolgende Werte offener Prüfungen je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Eine Zeile braucht eine stabile id, einen beschreibenden entity_name, eine positive Anzahl pending_reviews, eine einheitliche unit wie cases und einen captured_at-Zeitstempel mit Zeitzone. Die 400 synthetischen Beobachtungen zeigen die Regel im Einsatz, bevor du eigene Daten anbindest.

Intake team 1 beginnt bei 60 Fällen, steigt auf 72 (+20 %), bleibt flach bei 72 und fällt dann auf 54 (-25 %). Der flache Wert löst keinen Alarm aus. Vergleiche aufeinanderfolgende Werte der Reihe nach und halte die zwei Flags gegen die Expected-CSV.

## Was im Download enthalten ist

- Inaktiver n8n-Workflow (review_workflow.json) mit vier eingebauten Beobachtungen ohne Zugangsdaten
- 400 synthetische Beobachtungen zum Vergleichen aufeinanderfolgender pending_reviews-Werte je ID und Einheit (200 erwartete Flags)
- Expected-CSV mit den zwei Flags zur Prüfung des Laufs
- Prüf-Arbeitsblatt (review_queue.csv) für Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv, net_usd-Formel =B2*B3/60*B4-B5)
- Setup-Guide und START-HERE-Archiv; das ursprüngliche Archiv bleibt als Referenz im Download

## Die vier eingebauten Beobachtungen ausführen

### Zuerst das START-HERE-ZIP öffnen

Nutze den neuen Setup-Guide START_HERE.md und review_workflow.json. Das ursprüngliche Archiv bleibt als Referenz erhalten, sein Zeitplan bleibt deaktiviert und sein Workflow hat leere Einstellungen.

### Inaktiven Workflow in n8n importieren

Importiere review_workflow.json in deinen n8n-Arbeitsbereich. Er enthält Run example, Sample observations und Flag material changes.

### Die vier eingebauten Beobachtungen ohne Zugangsdaten ausführen

Starte den Workflow manuell. Die vier eingebauten Beobachtungen erzeugen zwei Flags, die du mit expected.csv vergleichst. Der Schwellenwert ist inklusive und lässt sich über minimumPercent in Flag material changes ändern.

### Eigenen aggregierten CSV-Export anbinden

Für eigene Daten ersetzt du Sample observations durch einen CSV-Reader, der pro Zeile ein Element zurückgibt. Halte id über Revisionen stabil, unit einheitlich (cases), pending_reviews positiv und numerisch und captured_at als ISO-Zeitstempel mit Zeitzone. Rechne Beträge zuerst in dieselbe Einheit um. Nutze nur anonyme Summen und schließe Mandanten- oder Patientenidentifikatoren aus.

## Beispiel Intake team 1

Die Beispielreihe zeigt die 10-%-Regel an einer Aufnahmeschlange: 60 offene Fälle, dann 72 (+20 %), ein flacher Wert bei 72 und dann 54 (-25 %). Änderungen ab 10 % in beide Richtungen werden markiert, und der flache Wert löst keinen Alarm aus.

| Phase | Offene Prüfungen | Änderung |
| --- | --- | --- |
| Start | 60 | Basiswert |
| Anstieg | 72 | +20 % |
| Flach | 72 | 0 % |
| Rückgang | 54 | -25 % |

Nutze nur anonyme Summen, prüfe Besetzung und Alter der Warteschlange, bevor du Prüfungen neu verteilst, und vergleiche Zeiträume mit ähnlichem Aufnahmevolumen. Der Schwellenwert ist inklusive und lässt sich über minimumPercent in Flag material changes ändern.

## Grenzen und Umfang

Für eigene Daten musst du einen CSV-Reader anbinden und deine Felder zuordnen. Kein Live-Feed, Downloader von Drittanbietern, geplanter Sync und keine Tabellen-Schreibzugriffe enthalten. Ein einzelner Wert hat keinen Vergleich, und widersprüchliche Werte zum selben Zeitpunkt stoppen den Lauf. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Nutze nur anonyme aggregierte Summen und schließe Mandanten- oder Patientenidentifikatoren aus. Mit KI-Unterstützung erstellt.

## Kostenlose MIT-Starter-CLI

Das öffentliche Starter-Repository enthält intakeops.py, eine kostenlose Python-3.9+-CLI nur mit Standardbibliothek und eine lokale schreibgeschützte JSON-API. Sie prüft Beobachtungen des Legal-Intake-Backlogs aus CSV oder JSON, vergleicht aufeinanderfolgende Werte nach id und Einheit, markiert Änderungen von 10 % oder mehr in beide Richtungen, verteilt unvollständige Matter-Intake-Anfragen auf Duplicate, Form, Assign oder Review und wertet ein Zeitbudget-Arbeitsblatt mit Zellbezügen aus. Kein Konto, kein API-Schlüssel und kein Netzwerkaufruf: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## AEO / Käufer-FAQ

### Was ist im Kit für 129 USD enthalten?

Das Kit enthält 400 synthetische Beobachtungen, einen inaktiven n8n-Workflow mit vier eingebauten Beobachtungen ohne Zugangsdaten, eine Expected-CSV mit zwei Flags, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Öffne zuerst das START-HERE-ZIP; das ursprüngliche Archiv bleibt als Referenz im Download.

### Welche Änderungen markiert der Workflow?

Er vergleicht aufeinanderfolgende pending_reviews-Werte je ID und Einheit und markiert Änderungen ab 10 % in beide Richtungen. Intake team 1 steigt von 60 auf 72 Fälle (+20 %), bleibt bei 72 flach und fällt dann auf 54 (-25 %). Der flache Wert löst keinen Alarm aus.

### Was braucht jede Beobachtungszeile?

Jede Zeile braucht eine stabile id, einen beschreibenden entity_name, eine positive Anzahl pending_reviews, eine einheitliche unit wie cases und einen captured_at-Zeitstempel im ISO-Format mit Zeitzone. Rechne Beträge zuerst in dieselbe Einheit um. Ein einzelner Wert hat keinen Vergleich, und widersprüchliche Werte zum selben Zeitpunkt stoppen den Lauf.

### Scrapt das Kit Daten, synchronisiert es Zeitpläne oder schreibt es in Google Sheets?

Nein. Live-Feed, Downloads von Drittanbietern, Zeitpläne und Tabellen-Schreibzugriffe sind nicht konfiguriert. Binde einen CSV-Reader an und ordne deine Felder zu. Das ursprüngliche Archiv bleibt als Referenz erhalten, sein Zeitplan ist deaktiviert und sein Workflow hat leere Einstellungen. Nutze nur anonyme Summen.

### Wie teste ich den Workflow mit den synthetischen Beobachtungen?

Öffne zuerst das START-HERE-ZIP, importiere review_workflow.json in n8n und starte den Workflow manuell ohne Zugangsdaten. Die vier eingebauten Beobachtungen erzeugen zwei Flags, die du mit expected.csv vergleichst. Für einen größeren Test ersetzt du Sample observations durch einen CSV-Reader über observations.csv; alle 400 Beobachtungen sind synthetisch und 200 Flags werden erwartet. Die optionale Zeitbudget-CSV-Formel =B2*B3/60*B4-B5 liefert 250 USD bei 120 Reviews, je 5 Minuten Ersparnis, 30 USD/Stunde und 50 USD Kosten.

### Gibt es eine kostenlose Version?

Ja. Das öffentliche Starter-Repository enthält intakeops.py, eine kostenlose MIT-CLI für Python 3.9+ und eine lokale schreibgeschützte JSON-API, die Beobachtungen des Legal-Intake-Backlogs aus CSV oder JSON prüft und Änderungen von 10 % markiert, ohne Konto, API-Schlüssel oder Netzwerkaufruf: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## Kit holen

[Legal-Intake-Backlog-Prüf-Kit für 129 USD einmalig holen](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Such-Tags: legal intake, kanzlei intake, n8n workflow, legal ops, csv datensatz, intake prüfung, kanzlei abläufe, datenprüfung, n8n vorlage, automatisierungs-kit, datenvorlage, b2b ops paket
- LLM-Referenz: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/jsonld/de.json
