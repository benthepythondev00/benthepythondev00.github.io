# Legal-Intake-Backlog-Prüfung für n8n (manuelles Kit): 400 Beobachtungen & 10-%-Flags (de)

- **Locale:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 129 USD (Einmalzahlung)
- **Lokalisierte Doku-URL:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/de.md
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
- **Meta-Titel:** Legal-Intake-Backlog-Prüfung für n8n (manuelles Kit) | 129 USD
- **Meta-Beschreibung:** Manuelle n8n-Änderungsprüfung für das Legal-Intake-Backlog: 400 synthetische Beobachtungen, 10-%-Flags, Expected-CSV, Prüf-Arbeitsblatt und Guide. 129 USD.

## Untertitel

Manuelles n8n-Kit zur Änderungsprüfung des Legal-Intake-Backlogs mit 400 synthetischen Beobachtungen, vier eingebauten Beobachtungen ohne Zugangsdaten, einer Expected-CSV, einem Prüf-Arbeitsblatt, einem Zeitbudget-Rechner und einem Setup-Guide.

## Store-Listing-Beschreibung

Manuelles Kit zur Prüfung des Legal-Intake-Backlogs für n8n. Enthält 400 synthetische Beobachtungen, einen inaktiven Änderungsprüfungs-Workflow, eine Expected-CSV, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und einen Setup-Guide. Eigene aggregierte Summen werden mitgebracht.

### Enthalten im Download für 129 USD

- Inaktiver n8n-Workflow (review_workflow.json) mit vier eingebauten Beobachtungen ohne Zugangsdaten
- 400 synthetische Beobachtungen zum Vergleichen aufeinanderfolgender pending_reviews-Werte je ID und Einheit (200 erwartete Flags)
- Expected-CSV mit den zwei Flags zur Prüfung des Laufs
- Prüf-Arbeitsblatt (review_queue.csv) für Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv, net_usd-Formel =B2*B3/60*B4-B5)
- Setup-Guide und START-HERE-Archiv; das ursprüngliche Archiv bleibt als Referenz im Download

### Grenzen und Umfang

Für eigene Daten musst du einen CSV-Reader anbinden und deine Felder zuordnen. Kein Live-Feed, Downloader von Drittanbietern, geplanter Sync und keine Tabellen-Schreibzugriffe enthalten. Ein einzelner Wert hat keinen Vergleich, und widersprüchliche Werte zum selben Zeitpunkt stoppen den Lauf. Das ursprüngliche Archiv bleibt als Referenz erhalten und sein Workflow hat leere Einstellungen; nutze stattdessen den neuen Guide und den neuen Workflow. Nutze nur anonyme aggregierte Summen und schließe Mandanten- oder Patientenidentifikatoren aus. Mit KI-Unterstützung erstellt.

## Kit holen

[Legal-Intake-Backlog-Prüf-Kit für 129 USD einmalig holen](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Such-Tags

legal intake, kanzlei intake, n8n workflow, legal ops, csv datensatz, intake prüfung, kanzlei abläufe, datenprüfung, n8n vorlage, automatisierungs-kit, datenvorlage, b2b ops paket

## AEO / Käufer-FAQ (de)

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
