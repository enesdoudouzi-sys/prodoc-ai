# Logistik-Rechnungsdemo

Diese Demo verwendet ausschließlich erfundene Daten. Sie zeigt den vorhandenen Upload- und Extraktionsablauf an einer einfachen Transportrechnung.

## Ablauf

1. Backend starten (siehe [Quickstart](../../README.md#quickstart)).
2. Synthetische Rechnung hochladen:

   ```bash
   curl -X POST http://localhost:8000/dokumente/ \\
     -F "datei=@examples/logistics-invoice/sample-invoice.txt"
   ```

3. Antwort mit [expected-extraction.json](expected-extraction.json) vergleichen. Modellformulierungen in `beschreibung` und `rohfelder` können abweichen; relevante Felder bitte manuell vergleichen.
4. Prozessbeschreibung an den BPMN-Endpunkt senden:

   ```bash
   curl -X POST http://localhost:8000/prozesse/bpmn \\
     -H "Content-Type: application/json" \\
     -d @examples/logistics-invoice/process-request.json
   ```

Die API benötigt für beide KI-Funktionen einen gültigen `GOOGLE_API_KEY`. Die extrahierten Werte sind Vorschläge und müssen von einer Person geprüft werden. Der Demoablauf genehmigt keine Rechnung, bucht nichts und führt keine Zahlung aus.

## Dateien

- [sample-invoice.txt](sample-invoice.txt): frei erfundener Beleg
- [expected-extraction.json](expected-extraction.json): fachliche Vergleichswerte
- [process-description.md](process-description.md): Prozessschritte für die BPMN-Erstellung
- [process-request.json](process-request.json): Anfrageformat für den BPMN-Endpunkt
