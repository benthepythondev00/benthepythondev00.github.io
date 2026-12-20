# Arbeitsagentur-Stellenexporte mit einem Python-Befehl bereinigen

> Kostenlose MIT-Python-CLI, die Arbeitsagentur-Stellenexporte (CSV oder JSON) bereinigt, Duplikate filtert, Fehler markiert und einen Google-Sheets- und n8n-Feed erstellt.

- **Meta-Titel:** Arbeitsagentur Jobs Ops Pack (n8n-Änderungsprüfung + 500-Zeilen-CSV) | 99 USD
- **Meta-Beschreibung:** Manuelles n8n-Änderungsprüfungs-Kit: inaktiver 3-Node-Workflow, 500 synthetische Beobachtungen, erwartete Markierungen, Prüf-Arbeitsblatt, Zeitbudget-Rechner und Setup-Guide. 99 USD einmalig.
- **Sprachen:** [English](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/) | [Deutsch](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md)

Eine kostenlose CLI für Recruiting-Teams im DACH-Raum: Sie ordnet unterschiedliche Spaltennamen einem festen Datenschema zu, entfernt doppelte Referenznummern, markiert fehlerhafte Gehälter, Daten, URLs und Wahrheitswerte und schreibt eine Google-Sheets-CSV sowie JSON für n8n oder Webhooks. Der Befehl monitor meldet nur neue oder geänderte Stellen.

MIT-Lizenz. Python 3.11 oder neuer. Nur Standardbibliothek, ohne API-Schlüssel und ohne Netzwerkaufrufe.

## Was job-ops leistet

job-ops ist ein kostenloses Python-Kommandozeilentool unter MIT-Lizenz, das Stellenexporte der Bundesagentur für Arbeit in saubere, duplikatfreie Datensätze verwandelt. Es liest CSV oder JSON, ordnet typische Spaltenaliase festen Feldern zu, entfernt doppelte Referenznummern, meldet ungültige Gehälter, Zeitstempel, Daten, URLs und Wahrheitswerte und erzeugt fünf Ausgabedateien. Der Befehl `monitor` speichert pro Stellen-ID einen Fingerabdruck in einer lokalen Zustandsdatei und gibt nur neue oder geänderte Einträge aus, analog zum Muster `onlyChanges` und `monitorId` in n8n.

### Entwickelt für wiederholbare Stellen-Alerts

Dieselbe Eingabe liefert immer byte-identische Dateien. Tägliche Exporte lassen sich ohne manuelle Nacharbeit vergleichen und in n8n, Google Sheets oder einen Webhook übernehmen. Bei doppelten Stellen-IDs gewinnt die erste Zeile; alle weiteren landen in `duplicates.csv`.

Der Monitor-Fingerabdruck klammert `captured_at` aus, sodass ein neuer Abrufzeitstempel keinen Fehlalarm auslöst. Neue Einträge erhalten den Typ `new`, geänderte Einträge `changed`. Die Zustandsdatei wird atomar nach den Ausgabedateien geschrieben.

### Dateien pro Lauf

- `jobs.jsonl`: normalisierte Datensätze
- `jobs_handoff.json`: Payload für Webhook oder n8n
- `sheets.csv`: direkt für Google Sheets
- `duplicates.csv`: entfernte Duplikate mit Grund
- `report.json`: Zählungen und Warnungen

## Schnellstart

### Öffentliches Repository klonen

Python 3.11 oder neuer genügt. Externe Pakete sind nicht nötig.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
```

### Export normalisieren

Übergeben Sie eine CSV- oder JSON-Datei oder `-` für stdin sowie ein Ausgabeverzeichnis.

```bash
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

Der Lauf gibt eine JSON-Zusammenfassung aus und schreibt fünf Dateien:

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

### Bericht prüfen, Monitor oder lokale API starten

Prüfen Sie `out/report.json` und `out/duplicates.csv` auf Warnungen und entfernte Zeilen. Importieren Sie `out/sheets.csv` in Google Sheets, schalten Sie `monitor` vor einen n8n-Alert oder starten Sie mit `serve` die lokale schreibgeschützte JSON-API. Mit `--strict` bricht der Lauf bei jeder Warnung mit Code 1 ab.

```bash
python3 job_ops.py audit examples/sample_jobs.csv
python3 job_ops.py monitor examples/sample_jobs.csv \
  --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
python3 job_ops.py payback
```

## Ergebnis des Beispiellaufs

Die mitgelieferte Datei [sample_jobs.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/sample_jobs.csv) umfasst 20 Zeilen mit UTC-Zeitzonenkonvertierung, reinem Datumsstempel, doppelter Stellen-ID, ungültigem Homeoffice-Wert, Textgehalt, negativem Gehalt, fehlerhafter URL, ungültigem Zeitstempel, fehlerhaftem Eintrittsdatum, ungültigem Währungscode, fehlender Referenznummer und leerem Titel. Die CLI übernimmt 19 von 20 Zeilen, entfernt 1 Duplikat und protokolliert 10 Warnungen.

- **20** Zeilen gelesen
- **19** übernommene Stellen
- **1** Duplikat
- **10** Warnungen

### Warnungen im Beispiellauf nach Fehlercode

Ein 5-Spalten-Beispielschema (`id, entity_name, metric_value, currency, captured_at`) wird über Aliasse direkt abgebildet: `id` auf `job_id`, `entity_name` auf `employer`, `metric_value` auf `salary`. In [pack_schema_sample.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/pack_schema_sample.csv) laufen alle 5 Zeilen mit 0 Warnungen durch.

## Befehle und Ausgabedateien

| Befehl | Ausgabe bzw. Rückgabewert |
| --- | --- |
| `normalize INPUT --out DIR` | `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv`, `report.json` |
| `audit INPUT` | Derselbe Qualitätsbericht als JSON, ohne Dateien zu schreiben |
| `monitor INPUT --state FILE --out DIR` | `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv`, `duplicates.csv`, `report.json` und atomares Zustands-Update |
| `serve INPUT --port 8765` | Lokale schreibgeschützte JSON-API auf 127.0.0.1: `/health`, `/schema`, `/summary`, `/jobs`, `/jobs/{job_id}` |
| `payback` | Monatlicher Zeitwert, monatlicher Nutzen, Amortisation in Tagen und Nettoeffekt im ersten Jahr |

Die Spaltenköpfe von `sheets.csv` lauten `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`. Bei `monitor` kommt die Spalte `Change Type` hinzu.

## Amortisationsmodell

`python3 job_ops.py payback` rechnet mit 4 eingesparten Stunden pro Woche, 65 USD Stundensatz, 0 USD ersetzten SaaS-Kosten pro Monat, 99 USD Einmalpreis und 52 Wochen pro Jahr. Alle Werte sind frei änderbare Modellannahmen und keine Einspargarantie.

| Kennzahl | Standardwert |
| --- | --- |
| Monatlicher Zeitwert | 1.126,67 USD |
| Monatlicher Nutzen | 1.126,67 USD |
| Amortisationsdauer | 2,67 Tage |
| Netto im ersten Jahr nach Paketpreis | 13.421,04 USD |

Eigene Annahmen setzen Sie mit `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` und `--pack-price`.

## Was die kostenlose CLI bewusst nicht tut

- Sie scrapt weder die Bundesagentur für Arbeit noch andere Stellenbörsen und sendet weder E-Mails noch Aufrufe an ATS- oder Tabellen-APIs.
- Sie speichert keine Daten in einem Cloud-Dienst. Jeder Befehl liest lokale Dateien und schreibt nur in `--out` sowie die Zustandsdatei `--state`.
- Sie ersetzt keinen n8n-Workflow, sondern liefert saubere JSON- und CSV-Nutzdaten sowie eine zuverlässige Änderungserkennung.
- Sie enthält nicht den n8n-Workflow, die 500 synthetischen Beobachtungen, die erwarteten Markierungen, das Prüf-Arbeitsblatt, den Zeitbudget-Rechner oder die Einrichtungsanleitung aus dem kostenpflichtigen Paket.

## Häufige Fragen

### Ist die job-ops CLI wirklich kostenlos?

Ja. Die CLI im öffentlichen GitHub-Repository steht unter MIT-Lizenz und läuft ohne Konto, API-Schlüssel, Nutzungslimit oder Netzwerkzugriff. Das optionale Arbeitsagentur Jobs Ops Pack auf Gumroad ist ein separater Einmalkauf für 99 USD mit einem inaktiven 3-Node-n8n-Workflow zur Änderungsprüfung, 500 synthetischen Beobachtungen, erwarteten Markierungen, einem Prüf-Arbeitsblatt für Tabellen oder Notion, einem Zeitbudget-Rechner und einer Einrichtungsanleitung.

### Welche Eingabeformate akzeptiert job-ops?

Akzeptiert werden UTF-8-CSV-Dateien, JSON-Arrays von Objekten sowie JSON-Objekte mit einem Array unter rows, jobs, items oder data. Spaltennamen werden ohne Beachtung von Groß-/Kleinschreibung, Leerzeichen, Bindestrichen und Unterstrichen zugeordnet. Das 5-Spalten-Schema des Pakets (id, entity_name, metric_value, currency, captured_at) wird direkt erkannt.

### Wie verhindert job-ops doppelte Stellenbenachrichtigungen?

Der Befehl monitor speichert pro Stellen-ID einen Fingerabdruck in einer lokalen Zustandsdatei je monitorId. Der Fingerabdruck umfasst die inhaltlichen Felder, nicht aber captured_at, sodass ein frischer Abrufzeitpunkt keinen Fehlalarm erzeugt. Neue Stellen werden als new ausgegeben, geänderte als changed, unveränderte übersprungen.

### Was passiert bei Zeilen mit fehlerhaften Daten?

Der Lauf bricht nicht ab. Ungültige Homeoffice- oder Vollzeit-Werte werden zu false, fehlerhafte URLs geleert, nicht-numerische Gehälter leer geschrieben, negative Gehälter beibehalten und markiert, fehlerhafte Daten oder Zeitstempel geleert und ungültige Währungscodes markiert. Jede Warnung steht mit Zeilennummer in report.json.

### Scrapt die kostenlose CLI Jobbörsen oder überträgt sie Daten extern?

Nein. Das Werkzeug verarbeitet ausschließlich lokale CSV- oder JSON-Dateien und schreibt nur in das angegebene --out-Verzeichnis und die --state-Datei. Es führt keine API-Aufrufe aus und versendet keine E-Mails.

## Arbeitsagentur Jobs Ops Pack, 99 USD einmalig

Das kostenpflichtige Paket ergänzt einen inaktiven 3-Node-n8n-Workflow zur Änderungsprüfung, 500 synthetische Stellenbeobachtungen, erwartete Markierungen, ein Prüf-Arbeitsblatt für Tabellen oder Notion, einen Zeitbudget-Rechner und eine Einrichtungsanleitung. Die MIT-CLI bleibt dauerhaft kostenlos.

- **99-USD-Paket auf Gumroad holen:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=de
- **Kaufleitfaden lesen:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- **Kostenloses MIT-Starter-Repo:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Lokalisierte Doku-URL:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md
- **Shop-Beschreibung:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/de.md

## Dateien im Repository

- [job_ops.py](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/job_ops.py)
- [README.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/context7.json)
- [LICENSE](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/LICENSE)

Veröffentlicht 2026-12-15, lokalisiert 2026-12-20 von benthepythondev. Kostenloser Starter zum Arbeitsagentur Jobs Ops Pack.
