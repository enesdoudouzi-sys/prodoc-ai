import logging

from fastapi import APIRouter, HTTPException

from app.models.prozess import ProzessBeschreibung, BpmnErgebnis
from app.services.bpmn_generator import generiere_bpmn

router = APIRouter(tags=["Prozesse"])
logger = logging.getLogger(__name__)


@router.post("/bpmn", response_model=BpmnErgebnis)
def prozess_zu_bpmn(body: ProzessBeschreibung):
    if not body.beschreibung.strip():
        raise HTTPException(400, "Prozessbeschreibung darf nicht leer sein.")
    if len(body.beschreibung) < 20:
        raise HTTPException(400, "Beschreibung zu kurz — mindestens 20 Zeichen.")
    try:
        return generiere_bpmn(body.beschreibung, body.name or "Prozess")
    except ValueError as exc:
        raise HTTPException(502, "Die BPMN-Antwort der KI war ungültig. Bitte versuche es erneut.") from exc
    except Exception:
        logger.exception("BPMN konnte nicht generiert werden")
        raise HTTPException(502, "BPMN konnte gerade nicht generiert werden. Bitte versuche es erneut.")
