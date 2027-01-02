import { useState } from "react";
import type { DokumentErgebnis, BpmnErgebnis } from "../types";

interface ViteImportMetaEnv {
  readonly VITE_API_URL?: string;
}

interface ViteImportMeta extends ImportMeta {
  readonly env: ViteImportMetaEnv;
}

const BASE = ((import.meta as ViteImportMeta).env.VITE_API_URL || "/api").replace(/\/$/, "");

const HISTORY_KEY = "prodoc.document-history.v1";

export function gespeicherteDokumenteLaden(): DokumentErgebnis[] {
  try {
    const raw = window.localStorage.getItem(HISTORY_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed as DokumentErgebnis[] : [];
  } catch {
    return [];
  }
}

export function gespeicherteDokumenteSpeichern(documents: DokumentErgebnis[]) {
  try {
    window.localStorage.setItem(HISTORY_KEY, JSON.stringify(documents));
  } catch {
    // Keep the current session usable if browser storage is disabled or full.
  }
}

function csvCell(value: unknown): string {
  let text = value == null ? "" : String(value);
  if (/^[\s]*[=+@\-\t\r]/.test(text)) text = `'${text}`;
  return `"${text.replace(/"/g, '""')}"`;
}

export function dokumenteCsvHerunterladen(documents: DokumentErgebnis[]) {
  const rows = [
    ["ID", "Erstellt am", "Dateiname", "Status", "Typ", "Absender", "Empfänger", "Datum", "Betrag", "Referenz", "Beschreibung"],
    ...documents.map((document) => [
      document.id,
      document.created_at,
      document.dateiname,
      document.status,
      document.daten?.typ ?? document.typ,
      document.daten?.absender,
      document.daten?.empfaenger,
      document.daten?.datum,
      document.daten?.betrag,
      document.daten?.referenz,
      document.daten?.beschreibung,
    ]),
  ];
  const csv = `\ufeff${rows.map((row) => row.map(csvCell).join(";")).join("\r\n")}`;
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "prodoc-dokumente.csv";
  link.click();
  URL.revokeObjectURL(url);
}

export function useDokumentUpload() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function upload(file: File): Promise<DokumentErgebnis | null> {
    setLoading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("datei", file);
      const res = await fetch(`${BASE}/dokumente/`, { method: "POST", body: form });
      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || "Upload fehlgeschlagen");
      }
      return await res.json();
    } catch (e) {
      setError((e as Error).message);
      return null;
    } finally {
      setLoading(false);
    }
  }

  return { upload, loading, error };
}

export function useBpmnGenerator() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function generate(beschreibung: string, name?: string): Promise<BpmnErgebnis | null> {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${BASE}/prozesse/bpmn`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ beschreibung, name }),
      });
      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || "Generierung fehlgeschlagen");
      }
      return await res.json();
    } catch (e) {
      setError((e as Error).message);
      return null;
    } finally {
      setLoading(false);
    }
  }

  return { generate, loading, error };
}

