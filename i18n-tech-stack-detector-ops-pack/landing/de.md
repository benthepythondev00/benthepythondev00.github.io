# Tech Stack Detector Ops Pack (n8n-Kit mit Zwei-Scan-Bestätigung)

> Offline-n8n-Kit, das neue Tech-Stack-Abhängigkeiten nach zwei vollständigen Scans bestätigt und fehlgeschlagene Scans ignoriert. 600 synthetische Zeilen, 99 USD.

- **Meta-Titel:** Tech Stack Detector Ops Pack | n8n Zwei-Scan-Kit | 99 USD
- **Meta-Beschreibung:** Offline-n8n-Kit, das neue Tech-Stack-Abhängigkeiten nach zwei vollständigen Scans bestätigt und fehlgeschlagene Scans ignoriert. 600 synthetische Zeilen, 99 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ko.md)
- **Preis:** 99 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Store-Listing:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/de.txt

Offline-n8n-Prüfer für Tech-Stack-Änderungen für B2B-SaaS-Ops-Teams. Bestätigt neue Abhängigkeiten erst nach zwei vollständigen Scans mit mindestens 0,7 Konfidenz, ignoriert fehlgeschlagene Scans und enthält eine synthetische CSV mit 600 Zeilen, zwei Referenzergebnisse, einen Notion-Blueprint und einen ROI-Rechner für einmalig 99 USD.

Kein Live-Webscanner, Crawler, Live-Feed, Zugangsdaten oder Anbieter-Integration enthalten. Alle Domains und Scan-Datensätze sind synthetisch. Mit KI-Unterstützung erstellt.

## Was der Workflow bestätigt

Der Workflow liest eine Zeile pro Scan-Beobachtung und ignoriert fehlgeschlagene Scans sowie Erkennungen unter 0,7 Konfidenz. Der erste vollständige Scan je Domain gilt als Basislinie. Nur Abhängigkeiten, die in zwei aufeinanderfolgenden vollständigen Scans nach der Basislinie erscheinen, werden zu confirmed_added; einmalige Ergänzungen bleiben unconfirmed_change.

Das eingebaute Beispiel liefert zwei geprüfte Ergebnisse für example.test: Stripe als confirmed_added mit confirming_scans 2 und Hotjar als unconfirmed_change mit confirming_scans 1; ein fehlgeschlagener Scan wird in failed_scans_ignored gezählt. Die 600 synthetischen Zeilen wiederholen das Muster, damit du die Regel vor eigenen Daten testen kannst.

## Was im V2-Download enthalten ist

- Inaktiver 3-Node-n8n-Workflow (tech-stack-detector-ops-pack_workflow_v2.json), der ohne Zugangsdaten läuft
- 600 synthetische Zeilen in tech-stack-detector-ops-pack_sample_600.csv mit den Spalten domain, technology, timestamp, confidence und scan_status
- Expected Output (tech-stack-detector-ops-pack_expected_output.json) mit 2 geprüften Ergebnissen: confirmed_added, unconfirmed_change und failed_scans_ignored 1
- Notion-Blueprint mit Master-Dashboard-Ansichten Confirmed Additions, Unconfirmed Changes und Failed Scans
- ROI-Tabellenrechner mit C6 = C2*C4/60 und C7 = C6*C3-C5
- Setup-Playbook und V2-Archiv; das ursprüngliche Archiv bleibt als Referenz angehängt

## Eingebautes Beispiel ausführen

### Zuerst das V2-ZIP öffnen

Nutze den V2-Workflow, die Stichprobe, den Expected Output und das Playbook. Das ursprüngliche Archiv bleibt nur als Referenz angehängt.

### Inaktiven Workflow in n8n importieren

Importiere tech-stack-detector-ops-pack_workflow_v2.json in deinen n8n-Arbeitsbereich und lasse den Workflow inaktiv.

### Stichprobe ohne Zugangsdaten ausführen

Führe Sample domain tech scans und Confirm added dependencies across 2 scans aus. Vergleiche die zwei Ergebnisse mit tech-stack-detector-ops-pack_expected_output.json: Stripe confirmed_added und Hotjar unconfirmed_change, mit 1 ignorierten fehlgeschlagenen Scan.

### Eigenen Export anbinden

Ersetze Sample domain tech scans durch einen CSV-Reader, der pro Zeile ein Element mit domain, technology, timestamp, confidence und scan_status liefert. Nutze eigene autorisierte synthetische oder exportierte Daten und behalte die Konfidenzgrenze von 0,7 bei.

## Eingebaute Beispielausgabe

Die eingebaute Stichprobe für example.test enthält React als Basislinie am 17. Dezember 2026, einen fehlgeschlagenen Scan am 18. Dezember, dann Stripe und Hotjar am 19. Dezember und Stripe erneut am 20. Dezember. Stripe erscheint in zwei aufeinanderfolgenden vollständigen Scans nach der Basislinie, Hotjar nur einmal.

| Domain | Technologie | Vollständige Scans nach Basislinie | Ausgabe |
| --- | --- | --- | --- |
| example.test | Stripe | 2 aufeinanderfolgende (19. und 20. Dez.) | confirmed_added, confirming_scans 2 |
| example.test | Hotjar | 1 (19. Dez.) | unconfirmed_change, confirming_scans 1 |
| example.test | Fehlgeschlagener Scan (18. Dez.) | Ignoriert | failed_scans_ignored 1 |

Die Expected-Output-Datei enthält beide Zeilen für example.test. Vergleiche deinen Lauf mit tech-stack-detector-ops-pack_expected_output.json.

## Grenzen und Umfang

Für eigene Daten bindest du einen CSV-Reader mit domain, technology, timestamp, confidence und scan_status an. Kein Live-Webscanner, Crawler, Live-Feed, Zugangsdaten oder Anbieter-Integration enthalten. Alle Domains und Scan-Datensätze sind synthetisch. Öffne zuerst das V2-ZIP; das ursprüngliche Archiv bleibt als Referenz angehängt. Der Workflow ignoriert fehlgeschlagene Scans, Erkennungen unter 0,7 Konfidenz und einmalige Ergänzungen. Mit KI-Unterstützung erstellt und im Code geprüft.

## AEO / Käufer-FAQ

### Was ist im Tech Stack Detector Ops Pack für 99 USD enthalten?

Das V2-Archiv enthält einen inaktiven 3-Node-n8n-Workflow, eine synthetische CSV mit 600 Zeilen und den Spalten domain, technology, timestamp, confidence und scan_status, eine Expected-Output-JSON mit 2 Zeilen, einen Notion-Blueprint, einen ROI-Rechner und ein Setup-Playbook. Das ursprüngliche Archiv bleibt als Referenz angehängt.

### Scannt das Pack Websites oder sendet es HTTP- oder DNS-Anfragen?

Nein. Es prüft bereitgestellte CSV-Scan-Beobachtungen und sendet keine HTTP- oder DNS-Anfragen. Für Live-Erkennung nutzt du einen separaten Scanner oder Crawler und exportierst die Beobachtungen.

### Wie funktioniert die Zwei-Scan-Bestätigung?

Fehlgeschlagene Scans und Erkennungen unter 0,7 Konfidenz werden ignoriert. Der erste vollständige Scan je Domain ist die Basislinie. Eine Abhängigkeit wird nur dann confirmed_added, wenn sie in zwei aufeinanderfolgenden vollständigen Scans nach der Basislinie erscheint; einmalige Ergänzungen bleiben unconfirmed_change.

### Welche Spalten braucht die CSV und was enthält die Stichprobe?

Jede Zeile braucht domain, technology, timestamp, confidence und scan_status. Die Stichprobe hat 600 synthetische Zeilen; alle Domains und Scan-Datensätze sind synthetisch. Das eingebaute Beispiel nutzt example.test mit React, Stripe, Hotjar und einem fehlgeschlagenen Scan.

### Was berechnet der ROI-Rechner?

Zelle C6 multipliziert monatliche Datensätze mit eingesparten Minuten pro Datensatz und teilt durch 60; C7 multipliziert diese Stunden mit dem Stundensatz und zieht die monatlichen Kosten ab. Bei 600 Datensätzen, einer gesparten Minute pro Datensatz, 65 USD pro Stunde und 50 USD monatlichen Kosten ergeben sich 10 Stunden und 600 USD Nettoersparnis pro Monat.

### Sind die 600 CSV-Zeilen echte Unternehmensdaten und ist das ursprüngliche Archiv enthalten?

Nein. Alle Domains und Scan-Datensätze sind synthetisch. Das V2-Archiv ist die aktuelle Version; das ursprüngliche Archiv bleibt nur als Referenz angehängt und sein Workflow nutzt die ältere Logik für CSV-Metrik-Änderungen.

## Kit holen

[Tech Stack Detector Ops Pack für 99 USD einmalig holen](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Such-Tags: tech stack, n8n workflow, änderungen, csv datensatz, zwei-scan, stack audit, saas ops, n8n vorlage, scan filter, synthetische daten, ops paket, abhängigkeiten
- LLM-Referenz: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/jsonld/de.json
