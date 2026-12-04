<div align="center">

# ProDoc AI

**Dokumente strukturiert auslesen und Geschäftsprozesse als BPMN sichtbar machen.**

Ein KI-gestützter Prototyp für Dokumentenverarbeitung: PDF-, TXT- und Markdown-Dateien analysieren, wichtige Geschäftsdaten extrahieren und Prozessbeschreibungen in BPMN-Diagramme umwandeln.

[![CI](https://github.com/enesdoudouzi-sys/prodoc-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/enesdoudouzi-sys/prodoc-ai/actions/workflows/ci.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)

</div>

---

## Überblick

ProDoc AI verbindet zwei typische Aufgaben in einem kleinen Full-Stack-Projekt:

1. Ein Dokument hochladen und mit Gemini strukturierte Felder wie Dokumenttyp, Absender, Empfänger, Datum, Betrag und Referenz extrahieren.
2. Einen Geschäftsprozess in natürlicher Sprache beschreiben und daraus BPMN-XML mit Prozessschritten erzeugen. Das Diagramm wird im Browser mit `bpmn-js` dargestellt.

Das Repository eignet sich als Beispiel für Python-/FastAPI-Entwicklung, LLM-Integration mit strukturierten Ergebnissen und ein React-/TypeScript-Frontend.

> **Projektstatus:** lokaler Prototyp. Es gibt derzeit keine öffentliche Live-Demo und keine dauerhafte Datenbank.

## Funktionen

| Bereich | Aktueller Umfang |
|---|---|
| Dokumente | PDF, TXT und Markdown hochladen; maximal 10 MB |
| Extraktion | Typ (Rechnung, Vertrag, Bestellung oder unbekannt), Absender, Empfänger, Datum, Betrag, Referenz und Kurzbeschreibung |
| Prozesse | Prozessbeschreibung an Gemini senden und BPMN-XML sowie eine Liste der Schritte erhalten |
| Visualisierung | BPMN-XML im Frontend mit `bpmn-js` anzeigen |
| API | FastAPI-Endpunkte mit Pydantic-Modellen und Swagger-Dokumentation |
| Qualität | API-Tests mit gemockten Gemini-Aufrufen; GitHub Actions führt Backend-Tests aus |

## Architektur

```mermaid
flowchart LR
    U[React + TypeScript UI] -->|HTTP via Vite Proxy| A[FastAPI]
    A --> D[Dokument-API]
    A --> P[Prozess-API]
    D --> X[PDF/Text Extraktor]
    P --> B[BPMN Generator]
    X --> G[Gemini API]
    B --> G
    P -->|BPMN XML + Schritte| U
```

**Technologien:** Python 3.11, FastAPI, Pydantic, Google GenAI SDK, PyPDF2, React 18, TypeScript, Vite, `bpmn-js`, pytest und GitHub Actions.

## Lokal starten

### Voraussetzungen

- Python 3.11 oder neuer
- Node.js und npm
- Ein Google Gemini API-Schlüssel

### Backend

Vom Repository-Hauptverzeichnis aus:

```bash
git clone https://github.com/enesdoudouzi-sys/prodoc-ai.git
cd prodoc-ai

python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

export GOOGLE_API_KEY="dein-api-schluessel"
cd backend
uvicorn app.main:app --reload
```

Die API-Dokumentation ist anschließend unter [http://localhost:8000/docs](http://localhost:8000/docs) erreichbar.

### Frontend

In einem zweiten Terminal, aus dem Repository-Hauptverzeichnis:

```bash
cd prodoc-ai/frontend
npm install
npm run dev
```

Öffne [http://localhost:5173](http://localhost:5173). Die Vite-Entwicklungskonfiguration leitet `/api` an das lokale Backend unter Port 8000 weiter.

## API

| Methode | Route | Funktion |
|---|---|---|
| `GET` | `/health` | API-Status |
| `POST` | `/dokumente/` | Datei hochladen und analysieren |
| `GET` | `/dokumente/` | Im aktuellen Backend-Prozess gespeicherte Ergebnisse abrufen |
| `DELETE` | `/dokumente/` | Den temporären Verlauf leeren |
| `POST` | `/prozesse/bpmn` | Beschreibung in BPMN-Ergebnis umwandeln |

### Dokument analysieren

```bash
curl -X POST http://localhost:8000/dokumente/ \
  -F "datei=@rechnung.pdf"
```

### BPMN erzeugen

```bash
curl -X POST http://localhost:8000/prozesse/bpmn \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Rechnungsfreigabe",
    "beschreibung": "Die Rechnung geht ein. Die Buchhaltung prüft sie. Bei Beträgen über 1000 Euro genehmigt die Geschäftsführung. Danach wird die Rechnung bezahlt."
  }'
```

Die Antwort enthält den Prozessnamen, die Beschreibung, die erkannten Schritte und das BPMN-XML.

## Tests

```bash
cd backend
pytest tests/ -v
```

Die API-Tests mocken die Gemini-Aufrufe; für sie ist kein API-Schlüssel erforderlich.

## Grenzen und Datenschutz

- Die Dokumenthistorie liegt derzeit nur im Arbeitsspeicher des Backend-Prozesses. Sie geht bei einem Neustart verloren und wird nicht zwischen mehreren Instanzen geteilt.
- Die Dokumentextraktion sendet bis zu 4.000 Zeichen extrahierten Text an die Gemini API. Für vertrauliche oder personenbezogene Dokumente sollte diese Demo nicht ohne passende Datenschutz- und Sicherheitsmaßnahmen eingesetzt werden.
- Generierte BPMN-Ausgaben werden nicht serverseitig gegen ein BPMN-Schema validiert. Bitte Ergebnisse fachlich prüfen.
- Die API hat aktuell keine Benutzeranmeldung. Sie ist als lokaler Prototyp gedacht und sollte nicht ungeschützt öffentlich bereitgestellt werden.

## Projektstruktur

```text
backend/
  app/
    api/          # Dokument- und Prozessrouten
    models/       # Pydantic-Modelle
    services/     # Gemini-Extraktion und BPMN-Generierung
  tests/          # API-Tests
frontend/
  src/
    components/   # Upload, Ergebnis-Karten und BPMN-Viewer
    hooks/        # API-Aufrufe
    pages/        # Dokumente und Prozesse
```

## Nächste sinnvolle Ausbauschritte

- Ergebnisse dauerhaft in SQLite oder PostgreSQL speichern
- Extraktion mit einem regelbasierten Baseline-Verfahren vergleichen und evaluieren
- BPMN-Ausgabe serverseitig validieren
- Authentifizierung, konfigurierbare Limits und produktionsgerechte Bereitstellung ergänzen
