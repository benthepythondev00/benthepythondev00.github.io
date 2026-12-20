# Google-Maps-Unternehmensdaten mit einem Python-Befehl prüfen

> Manuelles n8n-Prüfungs-Kit: inaktiver 3-Node-Workflow, 450 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 79 USD einmalig.

- **Meta-Titel:** Google Maps Ops Pack (n8n-Änderungsprüfung + 450-Zeilen-CSV) | 79 USD
- **Meta-Beschreibung:** Manuelles n8n-Prüfungs-Kit: inaktiver 3-Node-Workflow, 450 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 79 USD einmalig.
- **Sprachen:** [English](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md) | [Deutsch](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md)

Eine kostenlose Python-CLI unter MIT-Lizenz: Sie liest einen Google-Maps-Unternehmensexport, prüft jede Zeile, bewertet die Profilvollständigkeit von 0 bis 100, vergleicht Bewertungsanzahl und Sterne mit Medianwerten derselben Kategorie und Stadt, vergibt einen Gelegenheits-Score und eine nächste Aktion und schreibt eine angereicherte CSV, eine Markdown-Zusammenfassung und JSON. Dieselben bewerteten Zeilen stellt sie über eine lokale schreibgeschützte JSON-API für n8n, Postman oder Skripte bereit.

MIT-Lizenz. Python 3.9 oder neuer. Nur Standardbibliothek, ohne API-Schlüssel und ohne Netzwerkaufrufe.

## Was mapsops leistet

`mapsops.py` ist ein Python-3.9+-Kommandozeilentool ohne Fremdabhängigkeiten, das einen Google-Maps-Unternehmens-Snapshot als CSV prüft. Erforderlich sind `place_id`, `name`, `city`, `category`, `rating` und `review_count`; optionale Spalten sind Kontakt, Öffnungszeiten, Koordinaten, Bundesland und `captured_at`. Doppelte Place-IDs und ungültige Zahlen werden mit der CSV-Zeilennummer abgelehnt, zusätzliche Spalten bleiben in der angereicherten Ausgabe erhalten. Jede Zeile erhält `profile_score`, `opportunity_score`, Medianwerte für Kategorie und Stadt, Abweichungen bei Bewertungen und Sternen, eine Bewertungsstufe, Flags und eine `next_action`.

### Für wiederholbare Local-SEO-Triage

Gleiche Eingabe, gleiche bewertete Dateien. Ein unvollständiges Profil wird markiert und nicht ergänzt: fehlende Telefonnummer, Website, Adresse, Öffnungszeiten, Koordinaten oder Bewertungen bleiben leer. Die Beispieldatei `examples/businesses.csv` enthält 14 fiktive Unternehmen aus 4 Städten und 3 Kategorien und löst jeden Flag-Typ in der Ausgabe aus.

Die lokale API startet mit `python3 mapsops.py serve examples/businesses.csv --port 8765`. Routen sind `GET /businesses`, `GET /businesses/{place_id}`, `GET /summary`, `GET /schema` und `GET /health`. OpenAPI 3.1, Postman v2.1 und `SKILL.md` liegen im selben Repository.

### Dateien pro Lauf

- `reports/audit.csv`: angereicherte Zeilen mit allen berechneten Spalten
- `reports/summary.md`: Medianwerte, Flags und wichtigste Gelegenheiten
- `reports/audit.json`: bewertete Zeilen und Zusammenfassung für Skripte

## Schnellstart

### Öffentliches Repository klonen

Python 3.9 oder neuer. Es muss nichts installiert werden.

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
```

### Snapshot-CSV prüfen

Übergeben Sie Ihren Export oder die mitgelieferte fiktive Beispieldatei und wählen Sie die Ausgabepfade.

```bash
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

Der Befehl gibt eine Markdown-Zusammenfassung aus. Für die Beispieldatei meldet er 14 Unternehmen, 4 Städte, durchschnittlich 4,47 Sterne, 1.294 Bewertungen insgesamt, einen Median von 58 Bewertungen, einen durchschnittlichen Profil-Score von 91,1 und jeden Flag-Typ.

### Bewertete Zeilen lokal bereitstellen

Starten Sie die schreibgeschützte JSON-API auf Loopback für n8n, Postman oder ein Skript. Kein API-Schlüssel und keine ausgehende Anfrage.

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Tests laufen mit `python3 -m unittest discover -s tests -v`. Der Starter enthält 37 Tests für Formeln, Validierung, CLI-Ausgabe und HTTP-Routen.

## Ergebnis des Beispiellaufs

Die mitgelieferte [businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv) enthält 14 fiktive Unternehmen. Die Zusammenfassung meldet 4 Städte und 3 Kategorien, durchschnittlich 4,47 Sterne, 1.294 Bewertungen insgesamt, einen Median von 58 Bewertungen pro Unternehmen und einen durchschnittlichen Profil-Score von 91,1.

- **14** bewertete Unternehmen
- **4** Städte
- **3** Kategorien
- **91,1** durchschnittlicher Profil-Score
- **13** ausgelöste Flag-Typen

### Flags in der 14-zeiligen Beispieldatei

Die Beispieldatei löst missing_phone (1), missing_website (1), missing_address (1), missing_hours (2), missing_coordinates (2), missing_rating (2), low_reviews (3), no_reviews (2), below_market_reviews (7), rating_risk (2), below_market_rating (5), duplicate_phone (2) und duplicate_website (2) aus. Die Flags sind Screening-Heuristiken, keine Rankings oder Bewertungen.

## Befehle und Ausgaben

| Befehl | Ausgabe bzw. Rückgabewert |
| --- | --- |
| `python3 mapsops.py INPUT --csv audit.csv --md summary.md --json audit.json` | angereicherte CSV, Markdown-Zusammenfassung und JSON für den geprüften Snapshot |
| `python3 mapsops.py serve INPUT --port 8765` | lokale schreibgeschützte JSON-API auf 127.0.0.1 mit /businesses, /businesses/{place_id}, /summary, /schema und /health |
| `--low-reviews N` (Standard 10) | Bewertungsanzahl, unter der eine Zeile `low_reviews` erhält |
| `--rating-risk N` (Standard 4.0) | Bewertung, unter der eine bewertete Zeile mit mindestens 5 Bewertungen `rating_risk` erhält |

Ungültige Zahlen beenden den Lauf mit der CSV-Zeilennummer und Exit-Code 2, bevor eine Ausgabedatei geschrieben wird. Doppelte `place_id`-Werte werden abgelehnt. Die OpenAPI-3.1-Spezifikation liegt in `openapi-3.1.json`, die Postman-Collection v2.1 in `postman_collection.json`.

## Was die kostenlose CLI nicht tut

- Sie ruft keine Einträge ab, scrapt Google Maps nicht, ruft keine Daten-API auf und liest keine Datenbank. Sie rechnet nur mit der CSV, die Sie übergeben.
- Die Flags und Scores sind Screening-Heuristiken, keine Rankings, Bewertungen oder ein Versprechen, dass eine Profiländerung die Sichtbarkeit erhöht. Eine niedrige Bewertungsanzahl kann auf ein neueres Unternehmen oder eine kleine Kategorie hinweisen.
- Die 14 Beispielzeilen sind fiktiv. Ersetzen Sie sie durch Ihren eigenen Export, bevor Sie auf ein Flag reagieren.
- Das kostenpflichtige Google Maps Ops Pack ist ein separates manuelles n8n-Änderungsprüfungs-Kit für Richtungsanfragen. Es enthält keinen Live-Feed, Scraper, Downloader, geplanten Sync und keine angebundene Google-Sheets-Integration.

## Häufige Fragen

### Ist die mapsops CLI wirklich kostenlos?

Ja. Die CLI und die lokale JSON-API stehen unter MIT-Lizenz und laufen ohne Konto, API-Schlüssel, Kontingent oder Netzwerkaufruf. Das optionale Google Maps Ops Pack auf Gumroad ist ein separater Einmalkauf für 79 USD mit einem inaktiven 3-Node-n8n-Änderungsprüfungs-Workflow, 450 synthetischen Beobachtungen, expected.csv, einem Prüf-Arbeitsblatt, einem Zeitbudget-Rechner und einer Einrichtungsanleitung.

### Welche CSV-Spalten braucht mapsops?

Erforderlich sind place_id, name, city, category, rating und review_count. Optional sind state, phone, website, address, has_hours, latitude, longitude und captured_at (YYYY-MM-DD). Zusätzliche Spalten bleiben in der angereicherten CSV erhalten.

### Wie werden Scores und Flags berechnet?

profile_score addiert Kategorie 10, Telefon 15, Website 15, Adresse 15, Öffnungszeiten 10, Koordinaten 10, Bundesland 5, vorhandene Bewertung 10 und mindestens eine Bewertung 10, maximal 100. opportunity_score addiert missing_phone 15, missing_website 15, missing_address 5, missing_hours 5, missing_coordinates 5, no_reviews 15, low_reviews 10, below_market_reviews 10, rating_risk 15 und below_market_rating 5, begrenzt auf 100. Medianwerte werden nach Kategorie und Stadt gruppiert.

### Scrapt mapsops Google Maps oder lädt es meine Daten hoch?

Nein. Es liest nur die übergebene CSV, schreibt nur in die gewählten Ausgabepfade und startet einen Loopback-HTTP-Server nur beim Befehl serve. Es ruft Google, Apify oder einen anderen Dienst nicht auf.

### Was enthält das 79-USD Google Maps Ops Pack?

Das aktuelle Gumroad-Angebot enthält ein START-HERE-ZIP mit START_HERE.md, review_workflow.json (inaktiver 3-Node-n8n-Workflow), observations.csv (450 synthetische Beobachtungen), expected.csv (zwei geprüfte Markierungen, +20 % und -25 %), review_queue.csv (Arbeitsblatt für Tabellen oder Notion) und time_budget.csv (Formel =B2*B3/60*B4-B5). Das ursprüngliche Archiv bleibt als Referenz mit leeren Workflow-Einstellungen erhalten. Kein Live-Feed, Scraper, Downloader, geplanter Sync und keine angebundene Google-Sheets-Integration sind enthalten. Mit KI-Unterstützung erstellt.

## Google Maps Ops Pack, 79 USD einmalig

Das kostenpflichtige Paket ergänzt einen inaktiven 3-Node-n8n-Änderungsprüfungs-Workflow für Richtungsanfragen, 450 synthetische Beobachtungen mit erwarteten Markierungen, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und eine Einrichtungsanleitung. Die kostenlose MIT-CLI und lokale JSON-API bleiben auf GitHub kostenlos.

- **79-USD-Paket holen:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Starter-Repository lesen:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **Lokalisierte Doku-URL:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md
- **Shop-Beschreibung:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/de.md

## Repository-Dateien

- [mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/mapsops.py)
- [README.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/google-maps-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/context7.json)
- [examples/businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)
- [tests/test_mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/tests/test_mapsops.py)
- [scripts/build_i18n_docs.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/scripts/build_i18n_docs.py)
- [LICENSE](https://benthepythondev00.github.io/oss/google-maps-ops-pack/LICENSE)

Veröffentlicht am 2026-12-20 von benthepythondev. Kostenloser Starter für das Google Maps Ops Pack.
