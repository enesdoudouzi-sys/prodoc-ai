import logging

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.models.dokument import DokumentErgebnis
from app.services.extraktor import extrahiere_dokument, text_aus_pdf

router = APIRouter(tags=["Dokumente"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=DokumentErgebnis)
async def dokument_hochladen(datei: UploadFile = File(...)):
    erlaubt = {".pdf", ".txt", ".md"}
    suffix = "." + datei.filename.rsplit(".", 1)[-1].lower()
    if suffix not in erlaubt:
        raise HTTPException(400, f"Nur {', '.join(erlaubt)} erlaubt.")

    inhalt = await datei.read(10 * 1024 * 1024 + 1)
    if len(inhalt) > 10 * 1024 * 1024:
        raise HTTPException(400, "Datei zu groß (max. 10 MB).")

    try:
        text = text_aus_pdf(inhalt) if suffix == ".pdf" else inhalt.decode("utf-8", errors="ignore")
        daten = extrahiere_dokument(text)
        ergebnis = DokumentErgebnis(
            dateiname=datei.filename,
            status="erfolgreich",
            typ=daten.typ,
            daten=daten,
        )
    except Exception:
        logger.exception("Dokumentverarbeitung fehlgeschlagen")
        ergebnis = DokumentErgebnis(
            dateiname=datei.filename,
            status="fehler",
            fehler="Das Dokument konnte nicht verarbeitet werden. Bitte erneut versuchen.",
        )

    return ergebnis
