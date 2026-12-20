# Instagram Video Downloader Ops Pack: n8n-Video-Insights-Prüfung, 400 Beobachtungen & Setup-Guide (de)

- **Sprache:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 59 USD (Einmalzahlung)
- **Lokalisierte Landing-Copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/de.txt
- **Englische Landing-Copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Meta-Titel:** Instagram Video Downloader Ops Pack (n8n-Video-Insights-Prüfung + CSV mit 400 Zeilen) | 59 USD
- **Meta-Beschreibung:** Manuelles n8n-Kit zur Änderungsprüfung: inaktiver 3-Node-Workflow, 400 synthetische Instagram-Video-Play-Beobachtungen, zwei erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 59 USD einmalig.

## Untertitel

Manuelles n8n-Kit zur Änderungsprüfung von Instagram-Video-Play-Beobachtungen (400 synthetische Zeilen, 10%-Markierungen), 59 USD einmalig

## Shop-Beschreibung

Manuelles Operations-Kit für Social-Media- und Analyse-Teams, die wiederkehrende Instagram-Video-Play-Beobachtungen nach ID und Einheit vergleichen, Änderungen ab 10% in n8n markieren und in Tabellen oder Notion prüfen.

### Im 59-USD-ZIP enthalten

- Inaktiver 3-Node-n8n-Workflow (review_workflow.json), der aufeinanderfolgende Werte nach ID und Einheit vergleicht und Änderungen ab 10% in beide Richtungen markiert
- CSV mit 400 synthetischen Beobachtungen (observations.csv; id, entity_name, video_plays, unit, captured_at) und expected.csv mit zwei geprüften Beispielmarkierungen (+20% und -25%)
- Prüf-Arbeitsblatt (review_queue.csv) für die Sichtung in Tabellen oder Notion
- Zeitbudget-Rechner (time_budget.csv) mit funktionierender Formel für gesparte Stunden und monatliche Nettoersparnis
- Setup-Guide (START_HERE.md) für Import, Feldzuordnung und Grenzen; das ursprüngliche Archiv bleibt als Referenz im ZIP
- Ursprüngliches Archiv bleibt als Referenz erhalten; sein Workflow hat leere Einstellungen, und du nutzt stattdessen den neuen Guide und den neuen Workflow

### Grenzen und Umfang

Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration im ZIP. Nutze eigene exportierte Insights oder die 400 synthetischen Beobachtungen. Das Kit prüft Video-Play-Zahlen und lädt keine Instagram-Videos herunter und liest keine privaten Konten. Das ursprüngliche Archiv bleibt als Referenz im ZIP und sein Workflow hat leere Einstellungen; nutze den neuen Guide und den neuen Workflow. Unabhängiges Kit, weder mit Instagram noch mit Meta verbunden oder von ihnen unterstützt. Mit KI-Unterstützung erstellt.

## Handlungsaufruf

[Instagram Video Downloader Ops Pack für 59 USD einmalig holen](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Suchbegriffe

instagram n8n, video insights, n8n workflow, n8n vorlage, instagram reels, änderungscheck, 400 beobachtungen, csv datensatz, notion arbeitsblatt, zeitbudget csv, play markierungen, manuelles kit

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
