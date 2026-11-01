# Pokémon-Nutzungsprognose: Daten für Azure ML

## Kurzbeschreibung

**Vorhersage der Pokémon-Nutzungsrate mit Azure ML**

**Input:** Historische monatliche Nutzungsraten, Rangpositionen und Kampfanzahlen
aus vergangenen Monaten für ausgewählte Pokémon im Kampfformat Generation 9 OU.

**Output:** Prognostizierte Nutzungsrate im nächsten Monat, gemessen als
prozentualer Anteil der Teams, die das jeweilige Pokémon enthalten.

## Dateien und Reihenfolge

| Datei | Verwendung | Zeilen |
|---|---|---:|
| `pokemon_usage_train.csv` | Zuerst hochladen: 707 Reihen, jeweils zusammenhängend bis August 2026 | 25.848 |
| `pokemon_usage_test.csv` | Separater Test: September 2026, 704 der Trainingsreihen | 704 |
| `pokemon_usage_all.csv` | Nach Bewertung: Training plus Test zum finalen Training | 26.552 |
| `pokemon_usage_october_inputs.csv` | Eingabemerkmale für Oktober 2026; ohne Zielwerte | 704 |
| `source_observations.csv` | Alle 780 erfassten Bezeichnungen, Januar 2023 bis September 2026 | 31.338 |
| `pokemon_usage_all_observed_features.csv` | Alle Beobachtungen mit drei vorhandenen Vormonaten; kann Lücken/kurze Reihen enthalten | 28.577 |
| `pokemon_coverage.csv` | Abdeckung und Azure-Auswahlgrund je Pokémon-Bezeichnung | 780 |

CSV-Format: UTF-8, Komma als Trennzeichen, erste Zeile enthält Spaltennamen,
Dezimalpunkt. Keine leeren Werte. CSV direkt hochladen, nicht das ZIP.
Die Referenzdatei `source_observations.csv` nicht zum Modelltraining verwenden:
sie enthält Werte des Zielmonats, die zum Prognosezeitpunkt unbekannt sind.

## Einstellungen in Azure ML Studio

### 1. Zugang und Workspace

FHNW-Zugang gemäss Aufgabenblatt vorbereiten: nötigenfalls VPN verbinden,
zugewiesene Rollen über https://aka.ms/PIM aktivieren und erneut anmelden.
https://ml.azure.com öffnen und den eigenen Workspace auswählen. Falls noch
keiner existiert, diesen in der persönlich zugewiesenen Ressourcengruppe anlegen.

### 2. Trainingsdatei hochladen

1. **Automated ML / Automatisiertes ML → New automated ML job** öffnen.
2. Experimentname `pokemon-usage-forecast`, Jobname beispielsweise
   `pokemon-usage-first-run` verwenden.
3. **Time series forecasting / Zeitreihenprognose** auswählen.
4. Unter Daten **Create / Erstellen → Tabular / Tabellarisch → From local files**
   wählen. Datenressource `pokemon-usage-train`, Version `1` nennen.
5. Den verfügbaren Workspace-Datastore verwenden, normalerweise
   `workspaceblobstore`. Genau **pokemon_usage_train.csv** hochladen.
6. Import: **Delimited**, Trennzeichen **Comma**, Kodierung **UTF-8**,
   erste Zeile als Kopfzeile, keine zusätzlichen Zeilen überspringen.
7. Schema prüfen: `month` = Datum/DateTime (`YYYY-MM-DD`), `pokemon` = String,
   alle übrigen Spalten numerisch. Prozentwerte als Dezimalzahlen erhalten.
8. Vorschau kontrollieren: **10 Spalten**, insgesamt **25.848 Datenzeilen**.
   Vorschauen zeigen möglicherweise nur einen Ausschnitt. Keine Spalten entfernen.
9. Datenressource erstellen und als Trainingsdaten auswählen.

**Nicht hochladen:** ZIP, Quellenordner, Legendary-/Text-Datensätze oder sämtliche
CSV-Dateien gemeinsam. `pokemon_usage_all.csv` würde September bereits ins Training
aufnehmen und ist deshalb für diesen ersten Lauf ausdrücklich nicht zu verwenden.

### 3. Aufgabe konfigurieren

| Einstellung | Wert |
|---|---|
| Aufgabentyp | Zeitreihenprognose / Forecasting |
| Trainingsdaten | `pokemon_usage_train.csv` als tabellarische Datenressource |
| Zielspalte | `usage_pct` |
| Zeitspalte | `month`, als Datum einlesen |
| Zeitreihen-ID | `pokemon`, als Text einlesen |
| Frequenz | Monatlich, Monatsanfang (`MS`) |
| Prognosehorizont | **1** Monat |
| Primäre Metrik | Normalized root mean squared error |
| Validierung | Zeitliche/rollierende Kreuzvalidierung, z. B. 3 Folds, Schrittweite 1 |
| Compute | Kleine verfügbare CPU-Instanz, kein GPU-Training erforderlich |

Alle übrigen Spalten sind numerische Merkmale. Vergangenheitswerte sind bereits
vorberechnet: zusätzliche automatische Feature-Lags, Target-Lags und Rolling
Windows für den ersten Versuch deaktivieren. Keine zufällige Aufteilung verwenden.
Bei dieser kurzen Historie keine jährliche Saisonalität erzwingen. Wenn Azure eine
zu kurze Zeitreihe meldet, zuerst automatisch hinzugefügte Lags, Fenster und die
Anzahl der Validierungs-Folds prüfen; keine künstlichen Beobachtungen ergänzen.

Eine kurze Job-Laufzeit festlegen, z. B. 30 Minuten, und Kosten überwachen.
Die Dateien sind lokal geprüft; ein Azure-Upload oder Trainingslauf wurde noch
nicht durchgeführt.

Zusätzlich **Enable deep learning** deaktivieren. Für den ersten Lauf höchstens
einen parallelen Versuch einstellen. Wenn die Oberfläche nur automatische
Frequenzerkennung anbietet, nach Erkennung monatliche Frequenz prüfen; die Daten
sind keine Tagesreihe. Menübezeichnungen können je nach Studio-Version abweichen.

### 4. Validierung und separater Test

Unter **Validate and test / Validieren und testen** Kreuzvalidierung mit drei
Folds wählen. Beim Aufgabentyp Forecasting erfolgt diese zeitabhängig; nicht zu
einer gewöhnlichen Regression mit zufälligen Folds wechseln. Schrittweite 1
setzen, falls das Feld angeboten wird.

Für **Test data / Testdaten** eine zweite tabellarische Datenressource
`pokemon-usage-test`, Version `1`, aus **pokemon_usage_test.csv** erstellen.
Gleiche Import- und Datentypeinstellungen verwenden: **704 Zeilen, 10 Spalten**.
Diese Ressource nur als Testdaten auswählen, niemals als Validierungsdaten.
Die Zielspalte `usage_pct` bleibt für die Auswertung in dieser Datei enthalten.

Falls der Assistent keine separate Testressource anbietet, das Testen dort
überspringen und September nach Modellauswahl separat auswerten. Keine zufällig
abgezweigten Testdaten als Ersatz für den September-Test verwenden. Ein späterer
Endpoint-Aufruf benötigt die neun Eingabespalten ohne den bekannten Zielwert.

### 5. Compute und Training starten

Eine verfügbare CPU-Compute-Ressource verwenden. Für einen eigenen Compute-Cluster
als Ausgangspunkt **Minimum 0, Maximum 1 Knoten** und automatische Skalierung bei
Inaktivität einstellen. Eine von Azure für den Job empfohlene, durch eure Quote
erlaubte VM wählen; eine bestimmte VM-Grösse ist nicht garantiert verfügbar.
30 Minuten Experimentlaufzeit sind ein erster Versuch, keine Preisgarantie.

Vor **Submit / Absenden** noch einmal prüfen: Forecasting, Ziel `usage_pct`,
Zeit `month`, ID `pokemon`, Horizont 1, Trainingsdatei mit 25.848 Zeilen.
Danach unter **Jobs → Models + child jobs** den Fortschritt verfolgen.

### 6. Ergebnis sichern und Endpoint testen

Das Modell anhand der zeitlichen Validierung auswählen; bei RMSE ist kleiner
besser. Danach September-Testmetriken separat dokumentieren. Falls Azure nur
normalisierte Fehler anzeigt, zusätzlich MAE in ursprünglichen Prozentpunkten
aus Vorhersage und tatsächlichem `usage_pct` berechnen. Nur dieser Wert ist direkt
mit der unten angegebenen Baseline vergleichbar. Warnungen zu übersprungenen
Reihen prüfen und die tatsächlich bewertete Zahl dokumentieren.

Für die Aufgabenabgabe das gewählte Modell registrieren, soweit dies nicht beim
Deploy automatisch geschieht, und **Deploy → Real-time endpoint** verwenden.
Einen eindeutigen Endpoint-Namen, eine zulässige VM und zunächst eine Instanz
wählen. In **Endpoints → Test / Consume** das von Azure bereitgestellte
Anfrageschema verwenden. Für dieses bis August trainierte Modell September-
Eingaben aus der Testdatei senden, **ohne** die Zielspalte. Nicht einfach eine
beliebige CSV als JSON in das Testfeld kopieren. API-Schlüssel nicht veröffentlichen.

Screenshots/Screenvideo von Einstellungen, Metriken und erfolgreichem Aufruf
sichern. Anschliessend den für diese Aufgabe erstellten Endpoint löschen und
Compute stoppen bzw. auf null skalieren. Keine gemeinsam genutzten Ressourcen
entfernen. Ein laufender Endpoint kann auch ohne Aufrufe Kosten verursachen.

Die Oktober-Datei ist erst für ein nach der Testauswertung neu trainiertes Modell
mit Daten bis September vorgesehen; siehe nächsten Abschnitt.

Studio-Ablauf geprüft gegen das
[Microsoft-Tutorial](https://learn.microsoft.com/en-us/azure/machine-learning/tutorial-automated-ml-forecast?view=azureml-api-2).
Dateinamen, Datenaufteilung und Parameter hier sind projektspezifisch.

## Spalten

Für eine Zeile mit Datum im Monat t gilt:

| Spalte | Bedeutung |
|---|---|
| `month` | Prognosemonat; erster Kalendertag ist der Monatsindex, keine Tagesmessung |
| `pokemon` | Eindeutige Pokémon-Bezeichnung je Zeitreihe |
| `usage_pct` | Zielwert: Nutzungsrate im Monat t; 10 bedeutet 10 %, nicht 0,10 |
| `usage_lag1` | Nutzungsrate in t−1 |
| `usage_lag2` | Nutzungsrate in t−2 |
| `usage_lag3` | Nutzungsrate in t−3 |
| `usage_mean3` | Mittelwert der Nutzungsraten in t−1 bis t−3 |
| `rank_lag1` | Rangposition in t−1 |
| `battles_lag1` | Gesamtzahl der Kämpfe im Format in t−1 |
| `calendar_month` | Monatsnummer von t, 1 bis 12; im Voraus bekannt |

Die ersten drei Quellmonate dienen nur zum Aufbau der Lag-Merkmale. Es werden
keine künftigen Beobachtungen für die Merkmalsberechnung verwendet. Die Merkmale
sind für **einen Monat im Voraus** verfügbar, sobald der vorherige Monatsbericht
veröffentlicht wurde. Mehrmonatige Vorhersagen benötigen eine andere Aufbereitung.

## Test und nächste Vorhersage

1. Nur Trainingsdaten bis August 2026 für Training und zeitliche Modellauswahl nutzen.
2. Mit den Merkmalen in `pokemon_usage_test.csv` September prognostizieren. Die
   Spalte `usage_pct` dient als tatsächlicher Vergleichswert, nicht als Eingabe.
3. MAE in Prozentpunkten, RMSE und Fehler je Pokémon dokumentieren. Baseline:
   «Nutzungsrate bleibt wie im Vormonat». Deren Test-MAE beträgt **0,072796
   Prozentpunkte**. Das ist kein trainiertes Modellergebnis.
4. Erst nach der Bewertung das finale Modell mit `pokemon_usage_all.csv` bis
   September trainieren. Dann können die vorbereiteten Oktober-Eingaben verwendet
   werden. Vorhersagen nicht als gemessene Oktober-Daten darstellen.

Der Test enthält 704 Beobachtungen, aber weiterhin nur einen Monat. Er ist ein einfacher
Demonstrationstest, kein stabiler Leistungsnachweis. Für eine gründliche Bewertung
mehrere historische Prognosemonate rollierend testen. Je Prognose dürfen nur
bis dahin veröffentlichte Werte und Modelle benutzt werden. Keine sechsmonatige
Prognose aus einem einzigen Startpunkt mit tatsächlichen späteren Lag-Werten
bewerten; das wäre Informationsleckage.

## Herkunft und Grenzen

Quelle: [Smogon-Monatsarchiv](https://www.smogon.com/stats/), Dateien
`YYYY-MM/gen9ou-0.txt`, Januar 2023 bis September 2026. Format: Generation 9 OU,
Bewertungsgrenze 0. Beispiel:
[September 2026](https://www.smogon.com/stats/2026-09/gen9ou-0.txt).

Die 45 Originalberichte sind unter `sources/` gespeichert. Das Manifest enthält
für jeden Bericht die URL und den SHA-256-Hash. Es wurden echte veröffentlichte
Werte übernommen, keine Nutzungsraten synthetisch erzeugt. Aufbereitung am
27.10.2026. Erneute lokale Aufbereitung: `python datasets/pokemon_usage/prepare_dataset.py`.

Alle 780 in den 45 Berichten erfassten Bezeichnungen sind enthalten, inklusive
separat geführter Formen. Das sind nicht sämtliche existierenden Pokémon,
sondern alle in diesem Format und Zeitraum berichteten Bezeichnungen.
Fehlende Einträge werden weder als Null noch durch Interpolation ergänzt.
Tatsächlich berichtete Nullwerte bleiben erhalten. Eine Merkmalszeile entsteht
nur, wenn der Zielmonat und die drei direkt vorherigen Kalendermonate existieren.

Für die separate Azure-Upload-Datei wird je Pokémon der jüngste zusammenhängende
Abschnitt bis August 2026 verwendet, sofern er mindestens zwölf aufbereitete
Monatszeilen umfasst. Dies ist eine gewählte Projektregel, kein garantierter
Azure-Mindestwert. Sie ergibt 707 Trainingsreihen. Die Auswahl verwendet keine
September-Zielwerte. 73 kürzere oder zuletzt unterbrochene Reihen bleiben in den
Gesamtdaten und in der Abdeckungsübersicht, werden aber nicht in die empfohlene
Upload-Datei aufgenommen. Ältere Abschnitte bleiben ebenfalls in den Gesamtdaten.
Drei der Trainingsreihen fehlen im September und können daher dort weder bewertet
noch mit vollständigen September-Eingangsmerkmalen für Oktober verwendet werden.

Viele seltene Pokémon haben sehr kleine Nutzungsraten. Deshalb zusätzlich zu
Gesamtmetriken Fehler je Pokémon und für häufig genutzte Pokémon berichten;
ein niedriger Gesamt-MAE allein kann die Prognosequalität überzeichnen.

Jede Zeitreihe hat höchstens 42 aufbereitete Monatsbeobachtungen; mehr Pokémon
bedeuten nicht mehr unabhängige Zeitpunkte. Regeländerungen, neue Inhalte und
Änderungen der Spielerbasis können Trends verändern. Nutzungsrate bedeutet
Beliebtheit in Teams, nicht Gewinnchance oder Stärke. Modelle können Werte
ausserhalb 0–100 liefern; solche Fälle dokumentieren und eine eventuelle
Begrenzung bei der Bewertung offenlegen.

Die Quelle zählt Teams: geprüft wurde `usage_pct ≈ raw_count / (2 × battles) × 100`.
Es handelt sich nicht um den Anteil der Kämpfe, in denen mindestens ein Spieler
das Pokémon verwendet. Die Kampfanzahl ist innerhalb eines Monats für alle
Pokémon gleich, und die Pokémon-Reihen können miteinander korreliert sein.

## Azure-Referenzen

- [Zeitreihenprognosen konfigurieren](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-auto-train-forecast?view=azureml-api-2)
- [Bekannte zukünftige Eingangsmerkmale](https://learn.microsoft.com/en-us/azure/machine-learning/concept-automl-forecasting-methods?view=azureml-api-2)
- [Rollierende Bewertung](https://learn.microsoft.com/en-us/azure/machine-learning/concept-automl-forecasting-evaluation?view=azureml-api-2)
