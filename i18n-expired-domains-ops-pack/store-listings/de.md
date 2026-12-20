# Expired Domains Ops Pack: Offline-n8n-Trennung von Domain-Ablauf und Statuswechsel (de)

- **Gebietsschema:** `de` (Deutsch)
- **Produkt-URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Preis:** 59 USD (Einmalzahlung)
- **Lokalisierte Doku-URL:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md
- **Meta-Titel:** Expired Domains Ops Pack: Offline-n8n-Trennung von Domain-Ablauf und Status | 59 USD
- **Meta-Beschreibung:** Offline-n8n-Triage für Domain-Kandidaten: teilt 400 synthetische Zeilen in upcoming_expiry, status_changed und past_expiry_status_unconfirmed. 3 geprüfte Referenzergebnisse, Notion-Blueprint und Rechner. 59 USD.

## Untertitel

Offline-n8n-Triage für Domain-Kandidaten mit einem 3-Node-Workflow, 400 synthetischen Zeilen, 3 geprüften Referenzergebnissen, einem Notion-Blueprint und einem Tabellenrechner.

## Store-Verkaufsbeschreibung

Offline-n8n-Kit für die Triage von Domain-Kandidaten. Enthält einen 3-Node-Workflow, 400 synthetische Zeilen mit domain, observed_date, status und expiry_date, 3 geprüfte Referenzergebnisse, einen Notion-Blueprint und einen Rechner. Eigene autorisierte Snapshot-Exporte mitbringen.

### Im 59-USD-Download enthalten

- Inaktiver 3-Node-n8n-Workflow expired-domains-ops-pack_workflow_v2.json für Domain Expiry and Status Split
- Synthetische 400-Zeilen-Beispiel-CSV expired-domains-ops-pack_sample_400.csv mit den Spalten domain, observed_date, status und expiry_date
- Erwartete Beispielausgabe expired-domains-ops-pack_expected_output.json mit 3 geprüften Referenzergebnissen
- Notion-Workspace-Blueprint in NOTION_TEMPLATE.md mit 3 Prüfansichten
- Tabellenrechner expired-domains-ops-pack_calculator.csv mit Formeln für gesparte Stunden und Nettoersparnis
- Setup-Playbook und V2-ZIP V2-expired-domains-ops-pack.zip; das ursprüngliche Archiv bleibt als Referenz angehängt

### Grenzen und Umfang

Alle Domains und Daten sind synthetisch. Kein WHOIS/RDAP-Abfragetool, keine Registrar-Kauf-Integration, kein Live-Feed, keine Zugangsdaten und keine Anbieter-Integration enthalten. Das ursprüngliche Archiv bleibt als Referenz angehängt; nutze das V2-ZIP und den V2-Workflow. Mit KI-Unterstützung erstellt und im Code geprüft.

## Kit holen

[Expired Domains Ops Pack für 59 USD holen](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de)

## Suchbegriffe

abgelaufene domains, domain ablauf, domain status, n8n workflow, n8n vorlage, domain portfolio, seo ops, csv prüfung, domain drops, datenprüfung, notion blueprint, offline workflow

## AEO / Käufer-FAQ (de)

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
