import logging

from fastapi import APIRouter, HTTPException, UploadFile, File
from starlette.concurrency import run_in_threadpool

from app.models.dokument import DokumentErgebnis
from app.services.extraktor import extrahiere_dokument, text_aus_pdf

router = APIRouter(tags=["Dokumente"])
logger = logging.getLogger(__name__)

MAX_DATEI_BYTES = 10 * 1024 * 1024
CHUNK_BYTES = 64 * 1024


class LeeresDokumentError(ValueError):
    """Das Dokument enthält keinen auslesbaren Text."""


def _analysiere(suffix: str, inhalt: bytes):
    if suffix == ".pdf":
        text = text_aus_pdf(inhalt)
    else:
        text = inhalt.decode("utf-8")
    if not text.strip():
        raise LeeresDokumentError("Das Dokument enthält keinen auslesbaren Text.")
    return extrahiere_dokument(text)


@router.post("/", response_model=DokumentErgebnis)
async def dokument_hochladen(datei: UploadFile = File(...)):
    dateiname = (datei.filename or "upload").replace("\\", "/").rsplit("/", 1)[-1][:255]
    suffix = "." + dateiname.rsplit(".", 1)[-1].lower() if "." in dateiname else ""
    erlaubt = {".pdf", ".txt", ".md"}
    if suffix not in erlaubt:
        raise HTTPException(400, f"Nur {', '.join(sorted(erlaubt))} erlaubt.")

    inhalt = bytearray()
    while True:
        block = await datei.read(CHUNK_BYTES)
        if not block:
            break
        if len(inhalt) + len(block) > MAX_DATEI_BYTES:
            raise HTTPException(413, "Datei zu groß (max. 10 MB).")
        inhalt.extend(block)

    if not inhalt:
        raise HTTPException(400, "Die Datei ist leer.")

    try:
        daten = await run_in_threadpool(_analysiere, suffix, bytes(inhalt))
        return DokumentErgebnis(
            dateiname=dateiname,
            status="erfolgreich",
            typ=daten.typ,
            daten=daten,
        )
    except UnicodeDecodeError as exc:
        raise HTTPException(400, "Textdateien müssen UTF-8-kodiert sein.") from exc
    except LeeresDokumentError as exc:
        raise HTTPException(422, str(exc)) from exc
    except Exception:
        logger.exception("Dokument konnte nicht analysiert werden")
        return DokumentErgebnis(
            dateiname=dateiname,
            status="fehler",
            fehler="Das Dokument konnte nicht analysiert werden. Bitte prüfe die Datei und versuche es erneut.",
        )


@router.get("/", response_model=list[DokumentErgebnis])
def alle_dokumente():
    # Es gibt bewusst keinen globalen Verlauf: Dokumentdaten sind sensibel und
    # dürfen ohne Anmeldung nicht zwischen Nutzern geteilt werden.
    return []


@router.delete("/")
def verlauf_loeschen():
    # Kompatibilitätsroute. Serverseitig werden keine Dokumente gespeichert.
    return {"status": "kein_serververlauf"}
