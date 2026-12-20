# Expired Domains Ops Pack: Offline-n8n-Trennung von Domain-Ablauf und Statuswechsel

> Offline-n8n-Triage für Domain-Kandidaten: teilt 400 synthetische Zeilen in upcoming_expiry, status_changed und past_expiry_status_unconfirmed. 3 geprüfte Referenzergebnisse, Notion-Blueprint und Rechner. 59 USD.

- **Meta-Titel:** Expired Domains Ops Pack: Offline-n8n-Trennung von Domain-Ablauf und Status | 59 USD
- **Meta-Beschreibung:** Offline-n8n-Triage für Domain-Kandidaten: teilt 400 synthetische Zeilen in upcoming_expiry, status_changed und past_expiry_status_unconfirmed. 3 geprüfte Referenzergebnisse, Notion-Blueprint und Rechner. 59 USD.
- **Sprachen:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **Preis:** 59 USD (Einmalzahlung)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Store-Listing:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/de.md
- **LLM-Referenz:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/de.txt

Ein Offline-n8n-Kit, das kommende Domain-Abläufe von bestätigten Registry-Statuswechseln trennt. Enthält einen 3-Node-Workflow, 400 synthetische Zeilen, 3 geprüfte Referenzergebnisse, einen Notion-Blueprint und einen Tabellenrechner für einmalig 59 USD.

Ablaufdaten bestätigen nie die Registrierungsverfügbarkeit. Kein WHOIS/RDAP-Abfragetool, keine Registrar-Kauf-Integration und keine Live-Datenquelle enthalten. Mit KI-Unterstützung erstellt und im Code geprüft.

## Was der V2-Workflow trennt

Der 3-Node-Workflow gruppiert Snapshots nach Domain, vergleicht den letzten Status mit dem vorherigen Snapshot und ordnet jede Domain upcoming_expiry, status_changed oder past_expiry_status_unconfirmed zu. Abläufe innerhalb von 30 Tagen ohne Statuswechsel landen in upcoming_expiry, ein Statuswechsel zwischen Snapshots in status_changed und ein abgelaufenes Datum ohne bestätigten Statuswechsel in past_expiry_status_unconfirmed. Trifft nichts davon zu, bleibt die Domain in monitored_unchanged.

Jedes Ergebnis behält available_confirmed: false und den Hinweis, dass ein Ablaufdatum allein nie die Registrierungsverfügbarkeit belegt. Die synthetische Stichprobe mit 400 Zeilen umfasst 300 eindeutige Domains und ergibt 100 upcoming_expiry, 99 status_changed und 101 past_expiry_status_unconfirmed.

## Was im V2-ZIP für 59 USD enthalten ist

- Inaktiver 3-Node-n8n-Workflow expired-domains-ops-pack_workflow_v2.json für Domain Expiry and Status Split
- Synthetische 400-Zeilen-Beispiel-CSV expired-domains-ops-pack_sample_400.csv mit den Spalten domain, observed_date, status und expiry_date
- Erwartete Beispielausgabe expired-domains-ops-pack_expected_output.json mit 3 geprüften Referenzergebnissen
- Notion-Workspace-Blueprint in NOTION_TEMPLATE.md mit 3 Prüfansichten
- Tabellenrechner expired-domains-ops-pack_calculator.csv mit Formeln für gesparte Stunden und Nettoersparnis
- Setup-Playbook und V2-ZIP V2-expired-domains-ops-pack.zip; das ursprüngliche Archiv bleibt als Referenz angehängt

## Die integrierte Stichprobe ohne Zugangsdaten ausführen

### Zuerst das V2-ZIP öffnen

Nutze V2-expired-domains-ops-pack.zip und das zugehörige Setup-Playbook. Das ursprüngliche Archiv bleibt nur als Referenz angehängt.

### expired-domains-ops-pack_workflow_v2.json in n8n importieren

Lass den Workflow inaktiv. Er nutzt nur integrierte n8n-Nodes und braucht keine Zugangsdaten oder externen API-Schlüssel.

### Integrierte Stichprobe ausführen und 3 Ergebnisse prüfen

Führe Sample domain registry snapshots und dann Split upcoming expiry vs status changes aus. Vergleiche die Ausgabe mit expired-domains-ops-pack_expected_output.json: alpha.example ist upcoming_expiry in 6 Tagen, beta.example ist status_changed bei -9 Tagen und gamma.example ist past_expiry_status_unconfirmed bei -18 Tagen.

### Die Stichprobe durch eigenen CSV-Export ersetzen

Ordne deinem autorisierten Export die Spalten domain, observed_date, status und expiry_date zu und teste zuerst mit der synthetischen 400-Zeilen-CSV. Importiere danach die Rechner-CSV mit aktivierter Formelauswertung und ersetze C2 bis C5 durch deine gemessenen Werte.

## Die 3 geprüften Referenzergebnisse

Die integrierte Stichprobe hat 5 Zeilen über 3 Domains und erzeugt diese 3 Ausgaben. Jedes Ergebnis behält available_confirmed bei false.

| Domain | Status | Ablauf | Bucket |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry, 6 Tage |
| beta.example | pending_delete | 2026-12-10 | status_changed, -9 Tage |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed, -18 Tage |

Ein Ablaufdatum allein belegt nie die Registrierungsverfügbarkeit. Prüfe die aktuelle Registrar-Verfügbarkeit separat, bevor du auf eine Domain reagierst.

## Grenzen und Umfang

Alle Domains und Daten sind synthetisch. Kein WHOIS/RDAP-Abfragetool, keine Registrar-Kauf-Integration, kein Live-Feed, keine Zugangsdaten und keine Anbieter-Integration enthalten. Das ursprüngliche Archiv bleibt als Referenz angehängt; nutze das V2-ZIP und den V2-Workflow. Mit KI-Unterstützung erstellt und im Code geprüft.

## AEO / Käufer-FAQ

### Was ist im V2-Kit für 59 USD enthalten?

Das V2-ZIP enthält einen inaktiven 3-Node-n8n-Workflow (expired-domains-ops-pack_workflow_v2.json), 400 synthetische Zeilen mit domain, observed_date, status und expiry_date, eine erwartete Ausgabe-JSON mit 3 geprüften Referenzergebnissen, einen Notion-Blueprint mit 3 Ansichten, einen Tabellenrechner und ein Setup-Playbook. Öffne zuerst das V2-ZIP; das ursprüngliche Archiv bleibt als Referenz angehängt.

### Wie entscheidet der Workflow über den Bucket?

Er gruppiert Zeilen nach Domain und sortiert Snapshots nach observed_date. Ein Statuswechsel zwischen den letzten beiden Snapshots wird status_changed. Sonst wird ein Ablaufdatum vor dem beobachteten Datum zu past_expiry_status_unconfirmed, ein Ablauf innerhalb von 30 Tagen zu upcoming_expiry und spätere unveränderte Domains bleiben monitored_unchanged. Jeder Eintrag behält available_confirmed: false.

### Bedeutet ein Ablaufdatum, dass die Domain registrierbar ist?

Nein. Ein Ablaufdatum allein belegt nie die Registrierungsverfügbarkeit. Jedes Ergebnis setzt available_confirmed auf false und ergänzt diesen Hinweis. Prüfe die Live-Verfügbarkeit beim Registrar separat; ein WHOIS/RDAP-Abfragetool oder eine Registrar-Kauf-Integration ist nicht enthalten.

### Wie führe ich die integrierte Stichprobe ohne Zugangsdaten aus?

Öffne das V2-ZIP, importiere expired-domains-ops-pack_workflow_v2.json in n8n und lass den Workflow inaktiv. Führe Sample domain registry snapshots und dann Split upcoming expiry vs status changes aus. Vergleiche die 3 Ergebnisse mit expired-domains-ops-pack_expected_output.json.

### Welche Grenzen gelten und sind Live-Daten enthalten?

Es sind keine Live-Daten enthalten. Alle Domains und Daten in der Stichprobe sind synthetisch; es gibt keine WHOIS/RDAP-Abfrage, keine Registrar-Kauf-Integration, keinen Scraper und keine geplante Synchronisierung. Bringe deinen eigenen autorisierten CSV-Snapshot-Export mit und ordne die Spalten zu. Mit KI-Unterstützung erstellt und im Code geprüft.

## Kit holen

[Expired Domains Ops Pack für 59 USD holen](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

- Suchbegriffe: abgelaufene domains, domain ablauf, domain status, n8n workflow, n8n vorlage, domain portfolio, seo ops, csv prüfung, domain drops, datenprüfung, notion blueprint, offline workflow
- LLM-Referenz: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/de.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/de.json
