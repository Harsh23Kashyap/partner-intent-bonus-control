// Loads public/data.json, which build/project_data.py writes from validated results only.
export type ArmKey = "none" | "discounted" | "self_plan";
export type Side = "p1" | "p2";

export interface Claim { id: string; text: string; display_values: string[]; label: string }
export interface ArmRecord { steps: number; switches: number; success: boolean }
export interface Pair { i: number; maze: string; start: [number, number]; goal: [number, number]; band: number; oracle: number; seed: number; arms: Record<ArmKey, ArmRecord> }
export interface Walls { v: string[]; h: string[] }
export interface Ratio { ratio: number; ci95: [number, number]; ci90?: [number, number]; text: { ratio: string; ci95: [string, string]; ci90?: [string, string] } }

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  mode: string;
  claims: Claim[];
  result: { pairs_analysed: number; pool_pairs: number; class: string; reading: string; margin: [number, number]; margin_text: [string, string]; C_over_B: Ratio; B_over_A: Ratio; C_over_A: Ratio };
  arms: { key: ArmKey; letter: string; name: string }[];
  bands: string[];
  mazes: Record<string, Record<Side, Walls> & { sha256: string }>;
  pairs: Pair[];
  example: number;
  provenance: { validation: string; validation_sha256: string; episodes: string; episodes_sha256: string; cohort_sha256: string; analysis_sha256: string; upstream_repo: string; upstream_commit: string };
}

function looksValid(d: StudyData): boolean {
  if (d.schema !== 1 || !Array.isArray(d.claims) || !Array.isArray(d.pairs) || !d.result || !d.mazes) return false;
  if (d.pairs.length !== d.result.pairs_analysed || !d.pairs.some((p) => p.i === d.example)) return false;
  return d.pairs.every((p) => d.mazes[p.maze] && p.arms.none && p.arms.discounted && p.arms.self_plan);
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (!looksValid(data)) throw new Error("unexpected data shape");
  return data;
}
