import csv
import io

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import Response

from app.models.dokument import DokumentErgebnis
from app.services.extraktor import extrahiere_dokument, text_aus_pdf
from app.services.speicher import delete_documents, list_documents, save_document

router = APIRouter(tags=["Dokumente"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


def _csv_value(value: object) -> str:
    """Neutralize spreadsheet formulas in downloaded CSV cells."""
    result = "" if value is None else str(value)
    if result.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + result
    return result


@router.post("/", response_model=DokumentErgebnis)
async def dokument_hochladen(datei: UploadFile = File(...)):
    erlaubt = {".pdf", ".txt", ".md"}
    filename = datei.filename or "upload"
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if suffix not in erlaubt:
        raise HTTPException(400, f"Nur {', '.join(erlaubt)} erlaubt.")

    inhalt = await datei.read()
    if len(inhalt) > MAX_UPLOAD_BYTES:
        raise HTTPException(400, "Datei zu groß (max. 10 MB).")
    if not inhalt:
        raise HTTPException(400, "Die Datei ist leer.")

    try:
        text = text_aus_pdf(inhalt) if suffix == ".pdf" else inhalt.decode("utf-8-sig", errors="strict")
        if not text.strip():
            raise HTTPException(400, "Im Dokument wurde kein lesbarer Text gefunden.")
        daten = extrahiere_dokument(text)
        ergebnis = DokumentErgebnis(
            dateiname=filename,
            status="erfolgreich",
            typ=daten.typ,
            daten=daten,
        )
    except HTTPException:
        raise
    except Exception:
        ergebnis = DokumentErgebnis(dateiname=filename, status="fehler", fehler="Analyse fehlgeschlagen. Prüfe den API-Schlüssel und versuche es erneut.")

    save_document(ergebnis)
    return ergebnis


@router.get("/", response_model=list[DokumentErgebnis])
def alle_dokumente():
    return list_documents()


@router.get("/export.csv", include_in_schema=True)
def dokumente_exportieren():
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["ID", "Erstellt am", "Dateiname", "Status", "Typ", "Absender", "Empfänger", "Datum", "Betrag", "Referenz", "Beschreibung"])
    for document in list_documents():
        data = document.daten
        values = (
            document.id, document.created_at, document.dateiname, document.status,
            document.typ.value if document.typ else "", data.absender if data else "",
            data.empfaenger if data else "", data.datum if data else "",
            data.betrag if data else "", data.referenz if data else "",
            data.beschreibung if data else "",
        )
        writer.writerow([_csv_value(value) for value in values])
    return Response(content="\ufeff" + output.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": 'attachment; filename="prodoc-dokumente.csv"'})


@router.delete("/")
def verlauf_loeschen():
    delete_documents()
    return {"status": "geleert"}

