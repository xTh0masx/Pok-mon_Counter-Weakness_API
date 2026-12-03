# Projektaufgabe 3.1: Supply Chain

Die vierseitige Kursunterlage verlangt passende Supply-Chain-Prüfungen für
DevOps lokal/cloud, deren Umsetzung und Begründung sowie einen SHA-256-Hash
des endgültigen Abgabe-ZIP. Auf Folie 2 steht abweichend «Aufgabe 3.2»;
gemeint ist hier die bereitgestellte Unterlage 3.1 Supply Chain.

## Umsetzung und Begründung

- **Abhängigkeitsscan:** `pip-audit` prüft die Python-Umgebung auf bekannte
  veröffentlichte Schwachstellen. Das passt zur FastAPI-Anwendung, deren
  Laufzeit von direkten und transitiven Python-Paketen abhängt.
- **Kontinuierliche Kontrolle:** `.github/workflows/ci.yml` prüft bei Push
  und Pull Request; `.github/workflows/security.yml` prüft zusätzlich wöchentlich
  und manuell. Neue Schwachstellen können auch ohne Codeänderungen auftreten.
- **Kontrollierte Änderungen:** Dependabot schlägt Updates vor; externe
  GitHub Actions sind an Commit-Hashes gebunden, Workflow-Token auf Leserechte
  beschränkt. Updates müssen weiterhin geprüft werden.
- **Datenintegrität:** `scripts/verify_dataset.py` vergleicht die 45 gespeicherten
  Quellberichte mit ihrem SHA-256-Manifest und prüft die Zeitreihenaufbereitung.
  Dadurch werden Änderungen gegenüber dem gespeicherten Stand erkannt.
- **Abgabeintegrität:** Ein separat übermittelter SHA-256-Hash ermöglicht den
  Vergleich mit dem hochgeladenen ZIP.

Grenzen: Ein sauberer Scan garantiert keine Sicherheit und erkennt nicht jede
bösartige Bibliothek. Hashes beweisen Übereinstimmung mit einem Referenzstand,
nicht dessen Vertrauenswürdigkeit. `constraints.txt` ist kein vollständiges
Lockfile. Die lokale Umgebung ersetzt keinen Scan der tatsächlichen Cloud-Umgebung;
CI prüft die unter Linux neu installierten Abhängigkeiten separat.

## Lokal durchführen und zeigen

PowerShell im Projektordner öffnen. Die vorhandene Projektumgebung verwenden:

```powershell
New-Item -ItemType Directory -Force reports/supply-chain | Out-Null
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip_audit --format json --output reports/supply-chain/pip-audit.json
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/supply-chain/pytest.xml
.\.venv\Scripts\python.exe scripts/verify_dataset.py
```

`pip-audit` benötigt Internet. Bei gefundenen Schwachstellen betroffene Pakete
und reparierte Versionen prüfen, Requirements/Constraints gezielt ändern und
Scan sowie Tests wiederholen. Nicht einfach die Fehlermeldung unterdrücken.

Die Berichte liegen unter `reports/supply-chain/` und werden nicht automatisch
auf GitHub veröffentlicht. Den konkreten Prüfstand und Ergebnisse dokumentieren.
Den erfolgreichen früheren CI-Lauf und die Konfiguration beschreibt [CICD.md](CICD.md).

## Durchgeführter lokaler Nachweis am 01.12.2026

Geprüfter Ausgangscommit: `285704d3f7756a56d406617d8e43735a35f8a7ab`.
`pip check` meldete keine defekten Abhängigkeiten; `pip-audit` meldete keine
bekannten Schwachstellen. Alle 55 Tests bestanden. Die Datenprüfung bestätigte
45 Quellhashes, 31.338 Beobachtungen, 25.848 Trainings- und 704 Testzeilen.
Der Testlauf meldete zusätzlich eine TestClient-Abkündigungswarnung sowie
fehlende Schreibrechte für den optionalen pytest-Cache. Der erste eingeschränkte
Testlauf lieferte kein Ergebnis; der erneute Lauf ausserhalb der Sandbox bestand.
Die JSON- und JUnit-Nachweise liegen in `reports/supply-chain/`.
Das Hash-Skript wurde mit einem separaten Beispiel-ZIP geprüft; dies ist
ausdrücklich kein Hash einer finalen Abgabe. In diesem Arbeitsschritt wurde
kein neuer GitHub-Workflow-Lauf ausgelöst.

## GitHub-Demonstration

1. Im Repository **Actions → Scheduled security audit → Run workflow** öffnen.
2. Den abgeschlossenen Job und die Audit-Ausgabe zeigen; bei Fehlern zuerst
   Ursache prüfen. Einen neuen Lauf nicht vor Abschluss als erfolgreich bezeichnen.
3. Im Workflow **CI** die Jobs `test`, `audit` und `dataset` zeigen. Der Auditbericht
   ist beim betreffenden CI-Lauf als `dependency-audit` verfügbar (14 Tage).
4. Für die Projektdemonstration kurz erklären: Paketprüfung erkennt bekannte
   Schwachstellen; Hashprüfung erkennt Änderungen. Beide ergänzen sich.

## Finales ZIP und Hash

Erst nach Fertigstellung von Bericht, Code und verlangten Nachweisen das endgültige
Abgabe-ZIP erstellen. Keine `.env`, Zugangsschlüssel, `.venv` oder temporären
Dateien aufnehmen. Das ZIP öffnen und seinen Inhalt prüfen.

```powershell
.\scripts\hash_submission.ps1 -ZipPath 'C:\Pfad\zur\finalen\Abgabe.zip'
```

Alternativ direkt:

```powershell
Get-FileHash -LiteralPath 'C:\Pfad\zur\finalen\Abgabe.zip' -Algorithm SHA256
```

Genau dieses ZIP auf Moodle hochladen. Den Hash gemäss Aufgabenblatt separat an
`roman.brun@fhnw.ch` senden. Mailentwurf:

> Betreff: Projektabgabe AI Operations – SHA-256 – [Name]
>
> Guten Tag Herr Brun
>
> Meine auf Moodle hochgeladene Datei heisst [Dateiname.zip].
> Der SHA-256-Hash lautet: [vollständigen Hash einsetzen].
>
> Freundliche Grüsse, [Name]

Nach jeder ZIP-Änderung einen neuen Hash berechnen. Das Skript berechnet nur
den Hash; es lädt nichts hoch und versendet keine E-Mail. Die finale ZIP-Datei,
der Moodle-Upload und der Versand bleiben bis zur tatsächlichen Abgabe offen.
