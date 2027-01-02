<div align="center">

# ProDoc AI

**Dokumente strukturiert auslesen und Geschäftsprozesse als BPMN sichtbar machen.**

Ein KI-gestützter Full-Stack-Prototyp: PDF-, TXT- und Markdown-Dateien analysieren, Geschäftsdaten extrahieren und Prozessbeschreibungen in BPMN-Diagramme umwandeln.

[![CI](https://github.com/enesdoudouzi-sys/prodoc-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/enesdoudouzi-sys/prodoc-ai/actions/workflows/ci.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)

</div>

---

## Projektüberblick

ProDoc AI verbindet zwei typische Aufgaben in einem Full-Stack-Projekt:

1. Dokumente hochladen und mit Gemini strukturierte Felder wie Dokumenttyp, Absender, Empfänger, Datum, Betrag und Referenz extrahieren.
2. Einen Geschäftsprozess in natürlicher Sprache beschreiben und daraus BPMN-XML mit Prozessschritten erzeugen.

Das Repository zeigt Python-/FastAPI-Entwicklung, LLM-Integration mit strukturierten Ergebnissen, Eingabeprüfung sowie ein React-/TypeScript-Frontend.

> **Status:** lokaler Portfolio-Prototyp. Es gibt derzeit keine öffentliche Live-Demo, keine Benutzerkonten und keine dauerhafte Datenbank.

## Funktionen

| Bereich | Aktueller Umfang |
|---|---|
| Dokumente | PDF, TXT und Markdown; Upload-Limit 10 MB |\n| Verlauf und Export | Extraktionsergebnisse lokal im Browser speichern und als CSV exportieren |
| Extraktion | Typ (Rechnung, Vertrag, Bestellung oder unbekannt), Absender, Empfänger, Datum, Betrag, Referenz und Kurzbeschreibung |
| Prozesse | Prozessbeschreibung an Gemini senden und BPMN-XML sowie Prozessschritte erzeugen |
| BPMN | XML-Grundstruktur prüfen und Diagramm im Browser mit `bpmn-js` anzeigen |
| Datenschutz | Ergebnisse bleiben lokal in diesem Browser; es gibt keine geteilte serverseitige Dokumenthistorie |
| Qualität | API-Tests mit gemockten Gemini-Aufrufen; GitHub Actions führt Backend-Tests aus |

## Architektur

```mermaid
flowchart LR
    UI[React + TypeScript UI] -->|HTTP via Vite Proxy| API[FastAPI]
    API --> DOC[Dokument-API]
    API --> PROC[Prozess-API]
    DOC --> PDF[PDF- und Text-Extraktion]
    DOC --> GEM[Gemini API]
    PROC --> GEM
    PROC -->|BPMN-XML + Prozessschritte| UI
```

**Technologien:** Python 3.11, FastAPI, Pydantic, Google GenAI SDK, PyPDF2, React 18, TypeScript, Vite, `bpmn-js`, pytest und GitHub Actions.

## Lokal starten

### Voraussetzungen

- Python 3.11 oder neuer
- Node.js und npm
- Google Gemini API-Schlüssel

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

Die interaktive API-Dokumentation findest du unter [http://localhost:8000/docs](http://localhost:8000/docs).

### Frontend

In einem zweiten Terminal, aus dem Repository-Hauptverzeichnis:

```bash
cd frontend
npm install
npm run dev
```

Öffne [http://localhost:5173](http://localhost:5173). Vite leitet `/api` an das lokale Backend auf Port 8000 weiter.

## API

| Methode | Route | Funktion |
|---|---|---|
| `GET` | `/health` | API-Status |
| `POST` | `/dokumente/` | Dokument hochladen und analysieren |
| `GET` | `/dokumente/` | Kompatibilitätsroute; liefert eine leere Liste |
| `DELETE` | `/dokumente/` | Kompatibilitätsroute; serverseitig gespeicherte Dokumente gibt es nicht |
| `POST` | `/prozesse/bpmn` | Prozessbeschreibung in BPMN-Ergebnis umwandeln |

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

Die API-Tests mocken Gemini-Aufrufe; für sie ist kein API-Schlüssel erforderlich.

## Grenzen und Datenschutz

- Ergebnisse werden lokal im Browser gespeichert (`localStorage`) und bleiben nach einem Neuladen auf diesem Gerät sichtbar. „Verlauf löschen“ entfernt die gespeicherten Ergebnisse. Es gibt keine Benutzerkonten oder geräteübergreifende Synchronisierung.\n- Der CSV-Export wird im Browser erstellt; nur extrahierte Metadaten werden exportiert.
- Dokumenttext und Prozessbeschreibung werden zur Verarbeitung an Google Gemini gesendet. Die Extraktion übermittelt bis zu 4.000 Zeichen aus dem Dokument.
- Lade keine vertraulichen oder personenbezogenen Dokumente in diese Demo.
- Das BPMN-XML wird auf Wohlgeformtheit und einige BPMN-Grundelemente geprüft, aber nicht gegen das vollständige BPMN-Schema validiert. Ergebnisse fachlich prüfen.
- Die API hat keine Benutzeranmeldung und ist als lokaler Prototyp gedacht. Sie sollte nicht ungeschützt öffentlich bereitgestellt werden.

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

## Sinnvolle nächste Schritte

- Ergebnisse dauerhaft in SQLite oder PostgreSQL speichern
- KI-Extraktion mit einer regelbasierten Baseline vergleichen und evaluieren
- Vollständige BPMN-Schema-Validierung ergänzen
- Authentifizierung und produktionsgerechte Bereitstellung hinzufügen
