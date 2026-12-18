export type MoodKey = "asleep" | "stressed" | "sad" | "tired" | "happy" | "curious" | "calm";

export type Status =
  | "awake"
  | "practising"
  | "thinking"
  | "learning"
  | "consolidating"
  | "pruning"
  | "sleeping"
  | "understanding"
  | "digesting"
  | "growing";

export interface Birth {
  target_age: number;
  progress: number;
  seconds: number;
  phase: string;
  loss: number | null;
  started_at: number;
}

export interface Identity {
  name?: string;
  gender?: string;
  birthplace?: string;
  father?: string;
  mother?: string;
  target_age?: number;
}

export interface EmberState {
  fingerprint: string;
  generation: number;
  name: string | null;
  age_years: number;
  age: { years: number; days: number; total_days: number };
  days_lived: number;
  day_phase: number;
  is_night: boolean;
  time_speed: number;
  time_pressure: number;
  prime_age: number;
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
  birth: Birth | null;
  identity: Identity | null;
  genome_hues: number[];
  mind: { available: boolean; error: string | null };
  seconds_per_day: number;
}
