"use client";
import { createContext, useContext, useState } from "react";
import type { components } from "../../../packages/contracts/schema";
type Receipt = components["schemas"]["UploadReceipt"];
type Analysis = components["schemas"]["Analysis"];
type Inspection = {
  evidence: Receipt | null;
  analysis: Analysis | null;
  setEvidence: React.Dispatch<React.SetStateAction<Receipt | null>>;
  setAnalysis: React.Dispatch<React.SetStateAction<Analysis | null>>;
};
const Context = createContext<Inspection | null>(null);
export function InspectionProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [evidence, setEvidence] = useState<Receipt | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  return (
    <Context.Provider value={{ evidence, analysis, setEvidence, setAnalysis }}>
      {children}
    </Context.Provider>
  );
}
export function useInspection() {
  const value = useContext(Context);
  if (!value) throw new Error("Inspection provider is required");
  return value;
}
