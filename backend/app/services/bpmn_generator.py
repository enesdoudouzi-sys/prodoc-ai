"""BPMN-Generierung via Gemini — Prozessbeschreibung → BPMN 2.0 XML."""
from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET

from google import genai
from google.genai import types

from app.models.prozess import BpmnErgebnis

MODEL = "gemini-2.0-flash"
BPMN_NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"
MAX_BPMN_XML_BYTES = 1_000_000

SYSTEM_PROMPT = """Du bist ein BPMN 2.0 Experte.

Erstelle aus der gegebenen Prozessbeschreibung ein valides BPMN 2.0 XML.

Regeln:
- Verwende eindeutige IDs (z.B. sid-1, sid-2, ...)
- Jeder Prozess beginnt mit einem StartEvent und endet mit einem EndEvent
- Verwende Tasks für Aktivitäten, ExclusiveGateways für Entscheidungen
- Halte das XML minimal und valide

Antworte mit einem JSON:
{
  "name": "Prozessname",
  "schritte": ["Schritt 1", "Schritt 2", ...],
  "bpmn_xml": "<?xml version=..."
}"""


def _parse_json(text: str) -> dict:
    text = text.strip()
    match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if match:
        text = match.group(1)
    daten = json.loads(text)
    if not isinstance(daten, dict):
        raise ValueError("Gemini-Antwort ist kein JSON-Objekt.")
    return daten


def _validiere_bpmn(xml: str) -> None:
    if not isinstance(xml, str) or not xml.strip():
        raise ValueError("BPMN-XML fehlt.")
    if len(xml.encode("utf-8")) > MAX_BPMN_XML_BYTES:
        raise ValueError("BPMN-XML ist zu groß.")
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise ValueError("BPMN-XML ist nicht wohlgeformt.") from exc
    if root.tag != f"{{{BPMN_NS}}}definitions":
        raise ValueError("BPMN-XML hat kein BPMN-2.0-definitions-Element.")
    if root.find(f"{{{BPMN_NS}}}process") is None:
        raise ValueError("BPMN-XML enthält keinen Prozess.")


def generiere_bpmn(beschreibung: str, name: str = "Prozess") -> BpmnErgebnis:
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

    antwort = client.models.generate_content(
        model=MODEL,
        contents=f"Erstelle BPMN für diesen Prozess:\n\nName: {name}\n\n{beschreibung}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.1,
        ),
    )

    daten = _parse_json(antwort.text or "")
    bpmn_xml = daten.get("bpmn_xml", "")
    _validiere_bpmn(bpmn_xml)

    return BpmnErgebnis(
        name=str(daten.get("name") or name)[:200],
        bpmn_xml=bpmn_xml,
        beschreibung=beschreibung,
        schritte=daten.get("schritte", []),
    )
