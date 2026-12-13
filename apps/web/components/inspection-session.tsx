"use client";
import { createContext, useContext, useEffect, useRef, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
type Receipt = components["schemas"]["UploadReceipt"];
type Analysis = components["schemas"]["Analysis"];
type UploadIntent = {
  file: File;
  token: string;
  uploadKey: string;
  analysisKey: string;
};
type Inspection = {
  evidence: Receipt | null;
  analysis: Analysis | null;
  setEvidence: React.Dispatch<React.SetStateAction<Receipt | null>>;
  setAnalysis: React.Dispatch<React.SetStateAction<Analysis | null>>;
  file: File | null;
  setFile: React.Dispatch<React.SetStateAction<File | null>>;
  deep: boolean;
  setDeep: React.Dispatch<React.SetStateAction<boolean>>;
  busy: boolean;
  setBusy: React.Dispatch<React.SetStateAction<boolean>>;
  intent: React.RefObject<UploadIntent | null>;
  analysisKey: React.RefObject<string>;
};
const Context = createContext<Inspection | null>(null);
export function InspectionProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [evidence, setEvidence] = useState<Receipt | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [deep, setDeep] = useState(false);
  const [busy, setBusy] = useState(false);
  const intent = useRef<UploadIntent | null>(null);
  const analysisKey = useRef("");
  useEffect(() => {
    function clear() {
      setEvidence(null);
      setAnalysis(null);
      setFile(null);
      setDeep(false);
      setBusy(false);
      intent.current = null;
      analysisKey.current = "";
    }
    window.addEventListener("workspace-ended", clear);
    return () => window.removeEventListener("workspace-ended", clear);
  }, []);
  return (
    <Context.Provider
      value={{
        evidence,
        analysis,
        setEvidence,
        setAnalysis,
        file,
        setFile,
        deep,
        setDeep,
        busy,
        setBusy,
        intent,
        analysisKey,
      }}
    >
      {children}
    </Context.Provider>
  );
}
export function useInspection() {
  const value = useContext(Context);
  if (!value) throw new Error("Inspection provider is required");
  return value;
}
