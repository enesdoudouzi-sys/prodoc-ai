# ProDoc AI

**Ein Lern- und Pilotprototyp für Dokumentenextraktion und Prozessdarstellung in kleinen Logistikteams.**

Dokument hochladen → zentrale Angaben als Vorschlag extrahieren → einen beschriebenen Ablauf als BPMN darstellen.

## Was der Prototyp kann

- PDF-, TXT- und Markdown-Dateien bis 10 MB annehmen.
- Dokumenttyp, Absender, Empfänger, Datum, Betrag und Referenz mit Google Gemini extrahieren.
- Aus einer Prozessbeschreibung BPMN-XML erzeugen und im Frontend darstellen.
- Dokumente im Verlauf des laufenden Backend-Prozesses anzeigen.

## Demo: Transportrechnung

Unter [`examples/logistics-invoice/`](examples/logistics-invoice/) liegt eine fiktive Transportrechnung mit Vergleichswerten und einer BPMN-Anfrage. Die Demo umfasst manuelle Prüfung und Klärung fehlender Angaben. Die KI genehmigt keine Rechnung und löst keine Zahlung aus. Modellantworten können von den Vergleichswerten abweichen.

## Daten und Grenzen

- Dokumenttext wird für die Extraktion an Google Gemini übermittelt.
- Der Verlauf liegt nur im Arbeitsspeicher eines Backend-Prozesses und verschwindet beim Neustart.
- Die aktuelle API hat keine Anmeldung oder Nutzertrennung. Das Backend nur lokal betreiben, solange diese Schutzmaßnahmen fehlen.
- Extrahierte Werte sind Vorschläge und müssen fachlich geprüft werden.
- Keine echten Geschäftsbelege für die öffentliche oder ungeschützte Demo verwenden.

## Lokal starten

Voraussetzungen: Python 3.11+, Node.js und ein Google Gemini API-Key.

```bash
git clone https://github.com/enesdoudouzi-sys/prodoc-ai.git
cd prodoc-ai
cp .env.example .env
# GOOGLE_API_KEY in .env eintragen
```

Backend in einem Terminal starten:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
set -a && source ../.env && set +a
uvicorn app.main:app --reload
```

Frontend in einem zweiten Terminal starten:

```bash
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173` · API-Dokumentation: `http://localhost:8000/docs`.

## API

| Methode | Route | Funktion |
|---|---|---|
| `GET` | `/health` | Status prüfen |
| `POST` | `/dokumente/` | Dokument hochladen und analysieren |
| `GET` | `/dokumente/` | Laufenden In-Memory-Verlauf abrufen |
| `DELETE` | `/dokumente/` | Verlauf im laufenden Prozess leeren |
| `POST` | `/prozesse/bpmn` | Prozessbeschreibung in BPMN umwandeln |

## Einstiegsangebot

Der erste Prozesscheck ist als Testangebot mit **249 € Festpreis** angesetzt: ein 45-minütiges Gespräch, eine BPMN-Skizze und eine Demo mit fiktiven Daten. Umfang und Grenzen stehen im [Pilotangebot](docs/pilotangebot-logistik.md). Das Angebot ist ein Prozesscheck, keine produktionsreife Rechnungssoftware.

## Technik

Python · FastAPI · Pydantic · Google Gemini · React · TypeScript · Vite · bpmn.js

## Team

**Enes Doudouzi** — AI Engineering und Softwareentwicklung  
**Ahmet** — Process Optimization und Business Analysis