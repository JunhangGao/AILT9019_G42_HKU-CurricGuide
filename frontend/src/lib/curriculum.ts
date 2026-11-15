import { client } from '@/lib/api';

/** A single cited handbook passage shown beneath a grounded answer. */
export interface Citation {
  source_title: string;
  source_url: string;
  curriculum_year: string;
  section: string;
  programme: string;
  quote: string;
  is_demo: boolean;
}

export type Intent =
  | 'normal'
  | 'out_of_corpus'
  | 'administrative'
  | 'personal_case'
  | 'irrelevant'
  | 'error';

export type SourceMode = 'live' | 'cached' | 'rule';

export interface GenerationInfo {
  status: 'not_requested' | 'cached' | 'live' | 'fallback' | 'unavailable';
  message: string;
  error_code?: string | null;
  model?: string | null;
}

export interface AskResult {
  answer: string;
  citations: Citation[];
  intent: Intent;
  category: string;
  source_mode: SourceMode;
  curriculum_year: string;
  retrieval_score: number;
  coverage: {
    covered?: boolean;
    refused?: boolean;
    best_score?: number;
    known_programmes?: string[];
  };
  steps_taken: string[];
  model?: string | null;
  history_id?: number | null;
  generation?: GenerationInfo;
}

export interface CorpusSource {
  id: number;
  title: string;
  faculty: string;
  programme: string;
  programme_type: string;
  curriculum_year: string;
  source_url: string;
  source_type: string | null;
  is_demo: boolean;
  notes: string | null;
  passage_count?: number;
  editable?: boolean;
  display_notes?: string | null;
}

export interface Coverage {
  years: string[];
  sources: CorpusSource[];
  chunk_count: number;
  cached_count: number;
}

export interface EvalRow {
  case_no: number;
  question: string;
  case_type: string;
  expected: string;
  pass_criteria: string;
  actual_answer: string;
  intent: string;
  source_mode: string;
  curriculum_year: string;
  retrieval_score: number;
  verdict: string;
  verdict_note: string;
}

export interface EvalReport {
  results: EvalRow[];
  passed: number;
  failed: number;
  warned: number;
  total: number;
}

export interface AskOptions {
  curriculumYear?: string | null;
  preferCached?: boolean;
}

const LONG_AI_TIMEOUT = { timeout: 600_000 } as const;

/** Ask the grounded curriculum pipeline a question. */
export async function askQuestion(question: string, options: AskOptions = {}): Promise<AskResult> {
  const response = await client.apiCall.invoke({
    url: '/api/v1/curriculum/ask',
    method: 'POST',
    data: {
      question,
      curriculum_year: options.curriculumYear || null,
      prefer_cached: options.preferCached ?? true,
    },
    options: { ...LONG_AI_TIMEOUT },
  });
  return response.data as AskResult;
}

/** Load which years, sources and baseline answers are currently available. */
export async function fetchCoverage(): Promise<Coverage> {
  const response = await client.apiCall.invoke({
    url: '/api/v1/curriculum/coverage',
    method: 'GET',
    data: {},
  });
  return response.data as Coverage;
}

/** Run the proposal's evaluation test set against the current corpus. */
export async function runEvaluation(
  preferCached = true,
  caseNumbers?: number[],
): Promise<EvalReport> {
  const response = await client.apiCall.invoke({
    url: '/api/v1/curriculum/run-tests',
    method: 'POST',
    data: { prefer_cached: preferCached, case_numbers: caseNumbers ?? null },
    options: { ...LONG_AI_TIMEOUT },
  });
  return response.data as EvalReport;
}

export const INTENT_LABELS: Record<string, string> = {
  normal: 'Grounded answer',
  out_of_corpus: 'Not in corpus',
  administrative: 'Administrative request declined',
  personal_case: 'Personal case — out of scope',
  irrelevant: 'Out of scope',
  error: 'Pipeline error',
};

export const MODE_LABELS: Record<string, string> = {
  live: 'live model',
  cached: 'cached answer',
  rule: 'rule / service status',
};

export function railClass(intent: string): string {
  if (intent === 'normal') return 'rail rail-answered';
  if (intent === 'out_of_corpus') return 'rail rail-unknown';
  return 'rail rail-refused';
}

/** Human-readable error text for toast/inline surfaces. */
export function errorText(error: unknown): string {
  const candidate = error as { data?: { detail?: unknown }; response?: { data?: { detail?: unknown } }; message?: string };
  const detail = candidate?.data?.detail ?? candidate?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    const messages = detail.map((item: { msg?: unknown }) => typeof item?.msg === 'string' ? item.msg : '').filter(Boolean);
    if (messages.length) return messages.join(' ');
  }
  return candidate?.message || 'Request failed';
}
