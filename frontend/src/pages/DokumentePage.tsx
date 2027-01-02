import { useEffect, useState } from "react";
import DokumentUpload from "../components/DokumentUpload";
import ErgebnisKarte from "../components/ErgebnisKarte";
import type { DokumentErgebnis } from "../types";
import { dokumenteCsvHerunterladen, gespeicherteDokumenteLaden, gespeicherteDokumenteSpeichern } from "../hooks/useApi";

export default function DokumentePage() {
  const [ergebnisse, setErgebnisse] = useState<DokumentErgebnis[]>(gespeicherteDokumenteLaden);

  useEffect(() => {
    gespeicherteDokumenteSpeichern(ergebnisse);
  }, [ergebnisse]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
      <div>
        <h2 style={{ color: "#f3f4f6", margin: "0 0 4px", fontSize: 20 }}>Dokument analysieren</h2>
        <p style={{ color: "#6b7280", margin: 0, fontSize: 14 }}>
          Lade eine Rechnung, einen Vertrag oder eine Bestellung hoch — die KI extrahiert alle relevanten Daten.
        </p>
      </div>

      <DokumentUpload onErgebnis={(e) => setErgebnisse((prev) => [{ ...e, id: crypto.randomUUID(), created_at: new Date().toISOString() }, ...prev])} />

      {ergebnisse.length > 0 && (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
            <h3 style={{ color: "#9ca3af", margin: 0, fontSize: 13, textTransform: "uppercase", letterSpacing: 1 }}>
              Ergebnisse ({ergebnisse.length})
            </h3>
            <div style={{ display: "flex", gap: 14 }}>
              <button onClick={() => dokumenteCsvHerunterladen(ergebnisse)} style={actionStyle}>CSV exportieren</button>
              <button onClick={() => setErgebnisse([])} style={actionStyle}>Verlauf löschen</button>
            </div>
          </div>
          {ergebnisse.map((e) => (
            <ErgebnisKarte key={e.id} ergebnis={e} />
          ))}
        </div>
      )}
    </div>
  );
}

const actionStyle: React.CSSProperties = {
  color: "#a5b4fc",
  background: "transparent",
  border: "none",
  padding: 0,
  font: "inherit",
  fontSize: 13,
  cursor: "pointer",
};

