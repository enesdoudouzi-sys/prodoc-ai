from typing import Optional

from pydantic import BaseModel, Field


class ProzessBeschreibung(BaseModel):
    beschreibung: str = Field(max_length=10_000)
    name: Optional[str] = Field(default=None, max_length=200)


class BpmnErgebnis(BaseModel):
    name: str = Field(max_length=200)
    bpmn_xml: str = Field(max_length=1_000_000)
    beschreibung: str = Field(max_length=10_000)
    schritte: list[str] = Field(max_length=100)
