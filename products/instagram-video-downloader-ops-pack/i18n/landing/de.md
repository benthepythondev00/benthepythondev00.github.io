# Änderungen bei Instagram-Video-Plays in n8n prüfen, ohne Live-Feed

> Aufeinanderfolgende Instagram-Video-Play-Werte nach ID und Einheit in n8n vergleichen. 400 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide für 59 USD einmalig.

- **Sprache:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 59 USD (Einmalzahlung)
- **Lokalisierte Landing-Copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md
- **Englische Landing-Copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Shop-Listing-Entwurf:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/de.txt
- **Sprachen:** [English](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md)

Ein manuelles Kit für Social-Media- und Analyse-Teams: den inaktiven 3-Node-n8n-Workflow importieren, aufeinanderfolgende Video-Play-Werte nach ID und Einheit vergleichen, Änderungen ab 10% markieren und in Tabellen oder Notion prüfen. Die 400-Zeilen-Stichprobe ist synthetisch. Für echte Prüfungen nutzt du deinen eigenen, zulässigen Export.

**59 USD einmalig auf Gumroad. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten und ohne Instagram-Login. Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten.**

## Was das Kit leistet

Dieses manuelle Kit prüft exportierte Instagram-Video-Play-Zahlen. Der inaktive n8n-Workflow vergleicht aufeinanderfolgende Werte nach ID und Einheit und markiert Änderungen ab 10% in beide Richtungen. Das ZIP enthält eine synthetische Stichprobe mit 400 Zeilen, zwei erwartete Markierungen, ein Prüf-Arbeitsblatt, einen Zeitbudget-Rechner und einen Setup-Guide. Für eigene Exporte verbindest du einen CSV-Reader und ordnest deine Felder zu.

### Dateien im START-HERE-ZIP

- Inaktiver 3-Node-n8n-Workflow (review_workflow.json), der aufeinanderfolgende Werte nach ID und Einheit vergleicht und Änderungen ab 10% in beide Richtungen markiert
- CSV mit 400 synthetischen Beobachtungen (observations.csv; id, entity_name, video_plays, unit, captured_at) und expected.csv mit zwei geprüften Beispielmarkierungen (+20% und -25%)
- Prüf-Arbeitsblatt (review_queue.csv) für die Sichtung in Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv) mit funktionierender Formel für gesparte Stunden und monatliche Nettoersparnis
- Setup-Guide (START_HERE.md) für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt als Referenz im ZIP
- Ursprüngliches Archiv bleibt als Referenz erhalten; sein Workflow hat leere Einstellungen, und du nutzt stattdessen den neuen Guide und den neuen Workflow

## Gerechnetes Beispiel: Studio reel 1

Studio reel 1 startet bei 5.000 Plays, steigt auf 6.000 (+20%), bleibt flach und fällt dann auf 4.500 (-25%). Die vier eingebauten Beobachtungen in review_workflow.json erzeugen diese zwei Markierungen; expected.csv listet dieselben zwei Markierungen zum Vergleich.

Für die vollständige synthetische observations.csv mit 400 Zeilen sind 200 Markierungen zu erwarten, über 100 Reihen mit je vier Werten. Für echte Arbeit nutzt du eigene exportierte Insights, vergleichst gleiche Zeitfenster und trennst bezahlte Plays ab.

## Workflow einrichten

### START-HERE-ZIP öffnen und Workflow importieren

Öffne zuerst START_HERE.md. Importiere review_workflow.json in n8n und starte den inaktiven Workflow manuell. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten, ohne Instagram-Login und ohne Netzwerkaufruf.

### Die zwei eingebauten Markierungen vergleichen

Starte den Workflow und öffne den Node Flag material changes. Vergleiche die zwei Ausgaben mit expected.csv: +20% und -25% für Studio reel 1. Der flache Wert löst keinen Alarm aus, und der Schwellenwert liegt einschließlich bei 10% in beide Richtungen. Ändere minimumPercent im Code-Node, um ihn anzupassen.

### Alle 400 synthetischen Beobachtungen testen

Ersetze Sample observations durch einen CSV-Reader, der pro Zeile aus observations.csv ein Item liefert. Alle 400 Beobachtungen sind synthetisch. Erwarte 200 Markierungen: zwei pro Reihe bei 100 Reihen mit je vier Werten.

### Eigenen Export zuordnen

Verbinde einen CSV-Reader und ordne deine Felder zu: id über Revisionen stabil, entity_name beschreibend, video_plays positiv und numerisch, unit einheitlich (plays) und captured_at als ISO-Zeitstempel mit Zeitzone. Rechne Werte zuerst auf dieselbe Einheit um. Eine einzelne Beobachtung hat keinen Vergleich, und widersprüchliche Werte zur selben Zeit stoppen den Lauf. Vergleiche gleiche Zeitfenster und trenne bezahlte Plays ab.

### Mit Arbeitsblatt und Zeitbudget prüfen

Nutze review_queue.csv in Tabellen oder Notion, gruppiere nach status und filtere unreviewed changes. Halte Quellrevision, Prüfer und Entscheidung vor einer Aktion fest. Importiere time_budget.csv mit aktivierten Formeln und ersetze B2 bis B5 durch gemessene Werte: 120 Prüfungen, 5 gesparte Minuten pro Prüfung, 30 USD pro Stunde und 50 USD Kosten ergeben 250 USD. Der Workflow schreibt keine Tabellen.

## Grenzen und Umfang

- Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten.
- Das Kit prüft exportierte Video-Play-Zahlen. Es lädt keine Instagram-Videos herunter, liest keine privaten Konten und umgeht keine Zugriffsbeschränkungen.
- Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten. Für eigene Daten verbindest du einen CSV-Reader und ordnest deine Felder zu.
- Das ursprüngliche Archiv bleibt als Referenz im ZIP, und sein Workflow hat leere Einstellungen. Nutze stattdessen den neuen Guide und den neuen Workflow.
- Unabhängiges Kit, weder mit Instagram noch mit Meta verbunden oder von ihnen unterstützt. Mit KI-Unterstützung erstellt.

## Käuferfragen und Antworten (de)

### Lädt das Pack Instagram-Videos herunter oder scrapt es Live-Daten?

Nein. Es ist ein manuelles n8n-Kit zur Änderungsprüfung eigener exportierter Instagram-Video-Play-Insights. Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration enthalten. Die vier eingebauten Beobachtungen laufen ohne Zugangsdaten, und die Stichprobe mit 400 Zeilen ist synthetisch.

### Was enthält das Kit für 59 USD?

Das START-HERE-ZIP enthält einen inaktiven 3-Node-n8n-Workflow (review_workflow.json), 400 synthetische Beobachtungen (observations.csv), expected.csv mit zwei Beispielmarkierungen (+20% und -25%), ein Prüf-Arbeitsblatt (review_queue.csv), einen Zeitbudget-Rechner (time_budget.csv) und einen Setup-Guide (START_HERE.md). Das ursprüngliche Archiv bleibt als Referenz mit leeren Workflow-Einstellungen erhalten.

### Wie markiert der Workflow Änderungen?

Er vergleicht aufeinanderfolgende Werte nach ID und Einheit und markiert Änderungen ab 10% in beide Richtungen. Im eingebauten Beispiel startet Studio reel 1 bei 5.000 Plays, steigt auf 6.000 (+20%), bleibt flach und fällt dann auf 4.500 (-25%). Der flache Wert löst keinen Alarm aus, und eine einzelne Beobachtung hat keinen Vergleich. Widersprüchliche Werte zur selben Zeit stoppen den Lauf. Ändere minimumPercent im Node Flag material changes, um den einschließenden Schwellenwert anzupassen.

### Kann ich meinen eigenen Instagram-Video-Insights-Export nutzen?

Ja. Verbinde einen CSV-Reader und ordne deine Felder id, entity_name, video_plays, unit und captured_at zu. Halte id über Revisionen stabil, entity_name beschreibend, video_plays positiv und numerisch, unit einheitlich (plays) und captured_at als ISO-Zeitstempel mit Zeitzone. Vergleiche gleiche Zeitfenster und trenne bezahlte Plays ab. Für den vollständigen synthetischen Test mit 400 Zeilen sind 200 Markierungen zu erwarten. Der Zeitbudget-Rechner startet mit 120 Prüfungen, 0 gesparten Minuten, 30 USD pro Stunde und 0 USD Kosten mit der Formel =B2*B3/60*B4-B5; mit 5 gesparten Minuten und 50 USD Kosten ergibt sich 250 USD.

### Was kostet das Pack und wo kaufe ich es?

Das Pack kostet 59 USD einmalig auf Gumroad. Gumroad übernimmt Zahlung und digitale Lieferung als Merchant of Record. Öffne nach dem Kauf zuerst das START-HERE-ZIP, importiere dann review_workflow.json in n8n und starte es manuell ohne Zugangsdaten.

## Kit kaufen

59 USD einmalig auf Gumroad für das START-HERE-ZIP: inaktiver 3-Node-n8n-Workflow, 400 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. Gumroad übernimmt Zahlung und digitale Lieferung als Merchant of Record.

- **Auf Gumroad kaufen (59 USD einmalig):** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Englische Fassung lesen:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md

Preise und Pack-Angaben am 2026-12-20 gegen das Live-Listing auf Gumroad geprüft: https://benthepythondev.gumroad.com/l/hngpcu. Die lokalisierten Fassungen für de, es, fr, pt-BR, ja und ko werden von scripts/build_i18n_docs.py aus i18n/locales.json und i18n/store-listings.json erzeugt.
