import { useState } from "react";
import type { DokumentErgebnis, BpmnErgebnis } from "../types";

interface ViteImportMetaEnv {
  readonly VITE_API_URL?: string;
}

interface ViteImportMeta extends ImportMeta {
  readonly env: ViteImportMetaEnv;
}

const BASE = ((import.meta as ViteImportMeta).env.VITE_API_URL || "/api").replace(/\/$/, "");

export function dokumenteExportUrl() {
  return `${BASE}/dokumente/export.csv`;
}

export async function dokumenteLaden(): Promise<DokumentErgebnis[]> {
  const res = await fetch(`${BASE}/dokumente/`);
  if (!res.ok) throw new Error("Dokumentenverlauf konnte nicht geladen werden.");
  return res.json();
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

