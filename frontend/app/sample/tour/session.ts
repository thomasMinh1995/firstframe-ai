import type { SampleLine } from "../../sampleProject";

export const sessionKey = "firstframe:sample-tour:v1";
export type SampleSession = {
  step: number;
  idea: boolean;
  keep: boolean;
  outlined: boolean;
  reviewed: boolean;
  started: boolean;
  editing: boolean;
  line: SampleLine;
  saved: SampleLine[];
};
export const initialSample: SampleSession = {
  step:0, idea:false, keep:false, outlined:false, reviewed:false, started:false, editing:false,
  line:"before", saved:[],
};

function isLine(value:unknown): value is SampleLine {
  return value === "before" || value === "after";
}

export function readSample(raw: string | null): SampleSession {
  if (!raw) return initialSample;
  try {
    const {step,idea,keep,outlined,reviewed,started,editing,line,saved} = JSON.parse(raw);
    if (!Number.isInteger(step) || step < 0 || step > 5
      || ![idea,keep,outlined,reviewed,started,editing].every(v => typeof v === "boolean")
      || !isLine(line) || !Array.isArray(saved) || saved.length > 2
      || !saved.every(isLine) || new Set(saved).size !== saved.length
      || (!idea && (step > 0 || keep || outlined || saved.length > 0 || line !== "before"))
      || (reviewed && !outlined) || (step >= 4 && !reviewed)
      || (started && !outlined) || (editing && !started)
      || (step === 5 && (!editing || !saved.includes(line)))) return initialSample;
    return {step,idea,keep,outlined,reviewed,started,editing,line,saved};
  } catch { return initialSample; }
}
