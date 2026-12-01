# CI und CD

Stand 01.12.2026. CI wird durch GitHub Actions ausgeführt, CD durch Render nach
erfolgreichen Checks. Es gibt keinen zweiten Deployment-Hook, der parallel einen
weiteren Build auslöst. Der vorhandene Blueprint `render.yaml` verwendet
`autoDeployTrigger: checksPass` für `main`.

## GitHub Workflows

- **CI** bei Push, Pull Request und manuell: `test` (pytest, pip check), `audit`
  (pip-audit mit JSON-Bericht), `dataset` (Quellhashes, Zeitaufteilung, Lag-Werte).
  Test- und Auditberichte werden 14 Tage als Actions-Artefakte aufbewahrt.
- **Scheduled security audit**: montags um 06:23 UTC und manuell. Auch ohne
  Codeänderung können neue Schwachstellen erkannt werden.
- **Cloud smoke test**: manuell nach abgeschlossenem Render-Deployment. Benötigt
  die Repository-Variable `RENDER_BASE_URL`, keine Zugangsdaten. Prüft die
  tatsächlich erreichbare Anwendung, nicht den Nachweis eines bestimmten Commits.
- Dependabot schlägt wöchentlich Updates für Python-Pakete und Actions vor.

Alle externen Actions sind auf geprüfte Commit-Hashes festgelegt, das Token hat
nur Leserechte. PR-Prüfungen benötigen keine Secrets. Es wird kein fremder
PR-Code in einem privilegierten `pull_request_target`-Workflow ausgeführt.

## Render einmalig prüfen

1. Service `srv-db6t2buk1f9s73bfg01g` im Render-Dashboard öffnen.
2. GitHub-Repository zuordnen, Branch `main`, Auto-Deploy **After CI Checks Pass**.
   Eine bereits bestehende, manuell erstellte Instanz übernimmt `render.yaml`
   nicht automatisch. Die Einstellung im Dashboard ist deshalb massgebend.
3. Build: `pip install -r requirements.txt`.
4. Start: `uvicorn App.main:app --host 0.0.0.0 --port $PORT --no-access-log`.
5. Health Check: `/health`. Nach Deploy öffentliche HTTPS-Adresse kopieren.
6. GitHub → Settings → Secrets and variables → Actions → Variables:
   `RENDER_BASE_URL` auf diese öffentliche Adresse setzen (ohne `/docs`).
7. Actions → Cloud smoke test → Run workflow. Dieser Test kann wegen
   Render-Kaltstart oder PokéAPI-Ausfall fehlschlagen und meldet dies sichtbar.

Für Branch-Schutz auf `main` die tatsächlichen Checks `test`, `audit` und
`dataset` als erforderlich wählen und PRs verlangen. Branch-Schutz und
Render-Service-Einstellungen werden nicht allein durch YAML-Dateien aktiviert.

## Prüfungen und Grenzen

Lokal am 01.12.2026: 55 API-Tests bestanden. Ein erster Audit-Lauf meldete
Schwachstellen in certifi, filelock und msgpack. Die reparierten Versionen sind
in `constraints.txt` festgehalten. Der erneute Audit-Lauf meldete keine bekannten
Schwachstellen; `pip check` sowie 55 Tests bestanden danach erneut.
Die Constraints sind kein vollständiges transitives Lockfile. `pip-audit`
erkennt bekannte veröffentlichte Schwachstellen, keine beliebigen Schadpakete
oder Prompt-Injection. Abhängigkeitsscans ersetzen keine Codeprüfung.

Die Datenprüfung liest 45 Quellhashes und 31.338 Rohbeobachtungen. Sie vergleicht
25.848 Trainings- und 704 Testzeilen mit den vergangenen Monatswerten. Ein Hash
belegt Integrität gegenüber dem gespeicherten Manifest, nicht die Vertrauens-
würdigkeit des ursprünglichen Herausgebers.

Veröffentlichter Commit: `1e96e87456d66dfa008216a04b12bb4b02ddc730`.
GitHub-Nachweis: [CI-Lauf 46597767612](https://github.com/xTh0masx/Pok-mon_Counter-Weakness_API/actions/runs/46597767612),
alle drei Jobs `test`, `audit` und `dataset` erfolgreich. Render-CD und der
Cloud-Smoke-Test sind noch nicht nachgewiesen: Dashboard-Anmeldung und öffentliche
Service-URL fehlen in der verfügbaren Sitzung. Die Browser-Prüfung endete am Login.

Für die Abgabe: Actions-Run-URL, Commit-ID, Render-Deploy-ID, öffentliche URL und
Screenvideos dokumentieren. Den SHA-256-Hash erst nach Erstellung des endgültigen
Abgabe-ZIP berechnen: `Get-FileHash -LiteralPath <Abgabe.zip> -Algorithm SHA256`.
Danach das ZIP nicht mehr verändern. Das Versenden des Hashes erfolgt durch den
Studierenden; es wird hier keine E-Mail automatisch versendet.

Quellen: https://render.com/docs/deploys und https://render.com/docs/blueprint-spec
