import logging

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.models.dokument import DokumentErgebnis
from app.services.extraktor import extrahiere_dokument, text_aus_pdf

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Dokumente"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
_verlauf: list[DokumentErgebnis] = []


@router.post("/", response_model=DokumentErgebnis)
async def dokument_hochladen(datei: UploadFile = File(...)):
    dateiname = datei.filename or ""
    erlaubt = {".pdf", ".txt", ".md"}
    suffix = "." + dateiname.rsplit(".", 1)[-1].lower()
    if suffix not in erlaubt:
        raise HTTPException(400, f"Nur {', '.join(sorted(erlaubt))} erlaubt.")

    # Nur bis zur Grenze plus ein Byte lesen, damit sehr große Uploads
    # nicht vollständig in den Arbeitsspeicher geladen werden.
    inhalt = await datei.read(MAX_UPLOAD_BYTES + 1)
    if len(inhalt) > MAX_UPLOAD_BYTES:
        raise HTTPException(400, "Datei zu groß (max. 10 MB).")

    try:
        text = text_aus_pdf(inhalt) if suffix == ".pdf" else inhalt.decode("utf-8", errors="ignore")
        daten = extrahiere_dokument(text)
        ergebnis = DokumentErgebnis(
            dateiname=dateiname,
            status="erfolgreich",
            typ=daten.typ,
            daten=daten,
        )
    except Exception:
        logger.exception("Dokumentverarbeitung fehlgeschlagen")
        ergebnis = DokumentErgebnis(
            dateiname=dateiname,
            status="fehler",
            fehler="Dokumentverarbeitung fehlgeschlagen. Bitte später erneut versuchen.",
        )

    _verlauf.append(ergebnis)
    return ergebnis


@router.get("/", response_model=list[DokumentErgebnis])
def alle_dokumente():
    return _verlauf


@router.delete("/")
def verlauf_loeschen():
    _verlauf.clear()
    return {"status": "geleert"}
