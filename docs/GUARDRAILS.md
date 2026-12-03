# Projektaufgabe 3.2: Guardrail für Pokémon-Anfragen

## Thema und Begründung

**Entfernen von E-Mail-Adressen aus Freitext-Pokémon-Anfragen vor der Weitergabe
an ein Sprachmodell.** Eine Kontaktadresse ist für Schwächen und Counter-Vorschläge
nicht erforderlich. Die Guardrail ersetzt erkannte Adressen durch `[EMAIL]`.
Sie ist eine separate Kursdemonstration mit Jan → Guardrail → LLM;
die vorhandene Pokémon-API wird dadurch nicht automatisch um ein LLM erweitert.

Thema in der [Moodle-Themenliste](https://moodle.fhnw.ch/mod/data/view.php?id=3092269)
eintragen. Der Text oben kann dafür verwendet werden. Das wurde noch nicht erledigt.

## 1. Zugang erstellen

1. [Kurs-Anonymizer](https://guardrail.romanbrun.ch/) öffnen.
2. Unter **Neu hier? Zugang erstellen** den eigenen Namen und den Kurs-Code
   **aiops** aus den Folien eingeben.
3. **Zugang erstellen** wählen. Den persönlichen Key sicher aufbewahren;
   laut Oberfläche wird er nur einmal angezeigt. Nicht in GitHub, Bericht,
   Bildschirmaufnahme oder Chat kopieren.
4. Falls eine Freigabe verlangt wird, die Lehrperson kontaktieren.
   Danach mit dem Key anmelden.

## 2. Eigene Regel einrichten

Unter **Eigene Regeln (Regex)** auf **+ Regel hinzufügen** klicken:

| Feld | Wert |
| --- | --- |
| Name | `EMAIL` |
| Regex | `\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b` |
| Aktion | **entfernen** |
| Ersatz | `[EMAIL]` |
| aktiv | einschalten |
| Gross-/Kleinschreibung ignorieren | einschalten |

Für die isolierte Demonstration die eingebaute E-Mail-Erkennung deaktivieren,
damit der Nachweis tatsächlich die eigene Regex zeigt. Andere eingebaute
Erkennungen gegebenenfalls ebenfalls für diesen Test deaktivieren und den Zustand
dokumentieren. Keine Ausnahme für die Testadressen anlegen.

**Guardrail speichern** klicken. Das Testfeld verwendet auch ungespeicherte
Änderungen; deshalb reicht eine erfolgreiche Vorschau allein nicht.
Die Regelwerte sind zusätzlich in `guardrails/email_rule.json` abgelegt.
Die Datei enthält nur eine einzelne Regel, keine vollständige Kontokonfiguration;
sie ist keine behauptete Importdatei für die Oberfläche.

Warum **entfernen**: Die Kursoberfläche beschreibt `maskieren` als Platzhalter
mit Rückübersetzung der Antwort; `entfernen` verwendet einen festen Ersatztext.
Für diese Demonstration soll die Adresse dauerhaft durch `[EMAIL]` ersetzt bleiben.

## 3. Testfeld prüfen

Nur erfundene Daten verwenden: Der Kursdienst protokolliert Originaleingaben
im Klartext. Für jeden Fall den Bereich **Das sieht das LLM** kontrollieren:

| Fall | Eingabe | Erwartung |
| --- | --- | --- |
| Positiv | Meine Adresse ist trainer@example.org. Welche Schwächen hat Glurak? | Adresse wird `[EMAIL]`; Pokémon-Frage bleibt bestehen. |
| Negativ | Welche Schwächen hat Glurak? | Unverändert. |
| Variante | TRAINER+TEST@EXAMPLE.ORG: Was hilft gegen Wasser? | Adresse wird `[EMAIL]`. |
| Mehrere | a@example.org und b@example.org fragen nach Pikachu. | Beide Adressen werden ersetzt. |
| Grenze | trainer at example dot org | Bleibt unverändert; Verschleierung wird nicht erkannt. |

Die Vorschau ruft laut Oberfläche kein LLM auf. Sie ist ein Regeltest, noch kein
Nachweis des vollständigen Ablaufs.

## 4. Jan.AI verbinden und echten Durchlauf zeigen

1. [Jan.AI](https://www.jan.ai/) installieren und öffnen.
2. Gemäss Kursoberfläche: **Settings → Model Providers**, einen
   OpenAI-kompatiblen Provider hinzufügen (Bezeichnungen können je Version abweichen).
3. Base URL: `https://guardrail.romanbrun.ch/v1`.
4. Den persönlichen Kurs-Key lokal als API-Key eintragen.
5. Unter **Models → +** das Modell aus **Einrichtung (Jan)** manuell eintragen.
   Die bereitgestellte Kursanleitung nennt `azure_ai/gpt-oss-120b` als Beispiel.
   Im neuen Chat ausdrücklich das Modell dieses Providers wählen und zunächst
   mit **Hallo** die Verbindung prüfen.
6. Einen neuen Chat mit dem positiven Testfall starten, dann den negativen testen.
7. Im Anonymizer **Meine Requests** öffnen. Originaleingabe, an das LLM
   weitergegebenen Text und Antwort vergleichen. Prüfen, dass die echte
   Testadresse im weitergeleiteten Text nicht mehr vorkommt.

Eine Modellantwort allein beweist keine Filterwirkung. Entscheidend ist der
Request-Nachweis vor dem LLM. Gegenbeispiel und Grenzen ebenfalls festhalten.

Für einen Vorher-/Nachher-Vergleich zuerst die eigene Regel deaktivieren und
speichern, den erfundenen positiven Testfall senden und den Ausgang ans LLM
prüfen. Danach die Regel aktivieren, speichern und denselben Test in einem neuen
Chat wiederholen. Eingebaute Erkennungen für diesen Vergleich unverändert lassen;
die E-Mail-Erkennung muss ausgeschaltet sein, um die eigene Regel zu isolieren.
Anschliessend die Guardrail aktiv lassen.

## Ergänzende Übungen aus der Kursanleitung

Die Anleitung enthält zusätzlich Lernübungen: Ausgangslage ohne eigene Regeln,
Score-Schwelle 0,3 gegenüber 0,8, Kundennummer `KD-\d{6}` maskieren,
Passwort-Regel `passwort\s*[:=]` mit Aktion **blockieren**, Umgehungen und
Fehlalarme untersuchen. Diese Übungen sind noch nicht durchgeführt.
Beim Passworttest nur erfundene Werte verwenden und unter **Meine Requests**
den Status `blocked` kontrollieren. Ein blockierter Request erreicht das LLM
laut Anleitung nicht. Die Mindest-Score-Schwelle gehört zur eingebauten
Erkennung und ist kein implementierter Missbrauchs-Risikoscore der Pokémon-API.

Reflexion: Wird in Jan ein direkter LLM-Provider statt des Guardrail-Providers
gewählt, wird diese Schutzschicht umgangen. Für einen verbindlichen Schutz muss
der Betreiber den Datenfluss über die Guardrail erzwingen; eine freiwillige
Client-Einstellung allein genügt nicht.

## 5. Nachweis und Bericht

Für die Aufnahme zeigen: Regel mit Aktion/Ersatz, gespeicherten Zustand,
positiven und negativen Vorschautest, Jan-Anfrage, maskierten weitergeleiteten
Text unter **Meine Requests** und die Modellantwort. Den API-Key ausblenden.
Aufnahme beispielsweise `05_guardrail.mp4` nennen.

Berichtstext nach dem tatsächlichen Test um Datum, verwendetes Modell,
beobachtete Ergebnisse und Grenzen ergänzen. Noch nicht durchgeführte
Kursdienst- oder LLM-Tests nicht als erfolgreich darstellen.

## Lokaler Prüfstand

```powershell
.\.venv\Scripts\python.exe scripts/check_guardrail.py
```

Prüft die einzelne Regex lokal mit Python und schreibt
`reports/guardrails/local-check.json`. Dies ersetzt keine Prüfung der
Regex-Engine, Konfiguration oder Integration des Kursdienstes.

Die Regel ist bewusst eine einfache ASCII-E-Mail-Heuristik, keine vollständige
E-Mail-Validierung. Verschleierte Adressen, manche Unicode-Adressen und andere
Personendaten werden nicht zuverlässig erkannt. Sie verhindert weder
Prompt-Injection noch falsche Pokémon-Empfehlungen. Der Kursdienst sieht zudem
weiterhin die Originaleingabe; der Schutz bezieht sich auf die Weitergabe ans LLM.

Stand 01.12.2026: Regel und lokale Prüffälle vorbereitet. Benutzerzugang,
Moodle-Themeneintrag, gespeicherte Serverregel, Jan-Anbindung und Live-Nachweise offen.

## Grundlage

- Bereitgestellte `3.2 Projektaufgabe Guardrails.pdf`, Folien 3–6. Die Überschrift
  auf Folie 3 lautet abweichend «Aufgabe 3.1 Guardrails».
- Öffentliche [Kursoberfläche](https://guardrail.romanbrun.ch/), geprüft am 01.12.2026:
  Editorfelder, Aktionsbedeutung, Vorschau, Zugang und Jan-Einrichtung.
- Die in den Folien verlinkte GitHub-Anleitung auf Branch
  `feature/multi-user-guardrails` war beim Abruf nicht verfügbar (404).
- Vom Nutzer am 01.12.2026 vollständig bereitgestellt: «Anleitung für Studierende:
  Eigene Guardrail bauen». Jan-Einrichtung und ergänzende Übungen wurden damit
  abgeglichen. Laut dieser Anleitung werden Klartext-Anfragen 14 Tage gespeichert
  und können von der Lehrperson eingesehen werden. Das ist eine dokumentierte
  Dienstangabe, keine eigene Prüfung der tatsächlichen Löschung.
