export type MoodKey = "asleep" | "stressed" | "sad" | "tired" | "happy" | "curious" | "calm";

export type Status =
  | "awake"
  | "practising"
  | "exploring"
  | "orienting"
  | "startled"
  | "thinking"
  | "learning"
  | "consolidating"
  | "pruning"
  | "sleeping"
  | "understanding"
  | "digesting"
  | "feeding"
  | "listening";

export type Language = "tr" | "en" | "de";
export type Gender = "girl" | "boy";

export interface EmberState {
  fingerprint: string;
  generation: number;
  name: string | null;
  age_years: number;
  age: { years: number; days: number; total_days: number };
  days_lived: number;
  day_phase: number;
  is_night: boolean;
  stage: string;
  bpm: number;
  stress: number;
  sleep_pressure: number;
  circadian: number;
  thresholds: [number, number];
  capacity: number;
  asleep: boolean;
  status: Status;
  status_label: string;
  activity_detail: string;
  learn_progress: number | null;
  lessons_pending: number;
  memories: number;
  mood: { key: MoodKey; label: string; valence: number; arousal: number; sadness: number };
  last_answer: string;
  last_thought: string;
  last_question: string;
  last_question_answer: string;     // what the parent answered to the question it asked itself
  last_prompt: string;              // the last thing the user wrote that it answered
  // who it is: chosen by the user. awaiting = just born, waiting for this before it starts living
  setup: { done: boolean; awaiting: boolean; language: Language | null; gender: Gender | null };
  listening: boolean;
  chemicals: { key: "dopamine" | "octopamine" | "unease"; label: string; level: number }[];
  surprise: number | null;
  genome_hues: number[];
  mind: { available: boolean; error: string | null };
  seconds_per_day: number;
  hunger?: number;
  brain_version?: number | null;
  thermal?: { celsius: number | null; preferred: number; tolerance: number; warm: number; cool: number };
  antenna?: { scent: number; strange: number; familiar: number; loud: number };
  eye?: { facets: number[]; looming: number; drift: number };
  avoid?: { text: string; level: number; count: number; lasting: boolean }[];
  explore?: number;
  reading?: boolean;
  tutor?: { loading: boolean; error: string | null; parents?: Parent[] } | null;
  meals?: Meal[];
  cost?: { today: number; total: number; calls: number };     // dollars the parent has used
}

export interface Parent {
  name: string;
  remote: boolean;
  loading: boolean;
  error: string | null;
  asked: number | null;
  limit: number | null;
  full: boolean;
}

/** One question Ember asked by itself, its parent's answer, and its surprise before and after. */
export interface Meal {
  id: number;
  question: string;
  answer: string;
  before: number;
  after: number | null;
  rewarded: boolean;
}

/** What the parent used: tokens, and dollars from list prices (unpriced = tokens without a known price). */
export interface UsageRow { calls: number; questions: number; input: number; output: number; usd: number; unpriced: number }

/** /api/admin/report: everything needed to judge how Ember is doing. */
export interface AdminReport {
  at: number;
  who: { name: string | null; language: Language | null; gender: Gender | null; fingerprint: string;
    generation: number; born_at: number; age: { years: number; days: number; total_days: number }; stage: string };
  now: { status: Status; status_label: string; asleep: boolean; paused: boolean };
  findings: { level: "critical" | "warning" | "info" | "good"; code: string; tr: string; en: string }[];
  parents: Parent[];
  usage: { today: UsageRow; total: UsageRow; models: Record<string, UsageRow>;
    days: ({ day: string } & UsageRow)[]; since: string | null };
  brain: { available: boolean; version: number | null; layers: number; neurons: number; pruned: number; birth_neurons: number };
  learning: {
    last_day: Record<string, number>;
    practice_loss: { t: number; value: number; n: number }[];
    exams: { age: number; score: number; passed: boolean; at: number }[];
    last_exam: { at: number; age: number; score: number;
      rows: { kind: string; question: string; expected: string; answer: string; score: number }[] } | null;
  };
}

export interface LogEvent { t: number; kind: string; line: string | null }
