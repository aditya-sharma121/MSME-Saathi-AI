export type LanguageCode = 'en' | 'hi' | 'hinglish';

export interface User {
  id: number;
  name: string;
  email?: string | null;
  preferred_language: LanguageCode;
  is_demo: boolean;
  created_at: string;
}

export interface MissingField {
  field_key: string;
  label: string;
  category: string;
  is_mandatory: boolean;
  condition_note?: string | null;
  why_needed: string;
  question_en?: string | null;
  question_hi?: string | null;
  question_hinglish?: string | null;
  source_code?: string | null;
}

export interface BusinessProfile {
  id: number;
  user_id: number;
  business_name?: string | null;
  owner_name?: string | null;
  business_type?: string | null;
  entity_constitution?: string | null;
  state?: string | null;
  district?: string | null;
  pin_code?: string | null;
  business_activity?: string | null;
  nic_category_hint?: string | null;
  investment_lakhs?: number | null;
  turnover_lakhs?: number | null;
  employee_count?: number | null;
  msme_classification?: string | null;
  has_aadhaar?: boolean | null;
  has_pan?: boolean | null;
  has_gstin?: boolean | null;
  is_gst_mandatory?: boolean | null;
  has_bank_account?: boolean | null;
  aadhaar_last4?: string | null;
  pan_masked_or_draft?: string | null;
  gstin_draft?: string | null;
  bank_ifsc?: string | null;
  bank_account_last4?: string | null;
  commencement_date?: string | null;
  social_category?: string | null;
  registration_requirement?: string | null;
  detected_journey_code?: string | null;
  journey_confidence?: number | null;
  journey_reason?: string | null;
  unresolved_questions: string[];
  missing_fields: MissingField[];
  available_fields: string[];
  out_of_scope_requests: string[];
  escalation_needed: boolean;
  escalation_reason?: string | null;
  updated_at: string;
}

export interface JourneySummary {
  code?: string;
  title?: string;
  description?: string;
  authority?: string;
  official_portal_url?: string;
  status?: string;
  is_supported?: boolean;
  fee_info?: string;
  applicable_conditions?: string[];
  next_steps?: string[];
  escalation_guidance?: string | null;
  source_code?: string | null;
  confidence?: number | null;
  reason?: string | null;
  msme_classification?: string | null;
  unresolved_questions?: string[];
  escalation_needed?: boolean;
  escalation_reason?: string | null;
}

export interface WorkflowProgress {
  current_step: number;
  completion_percent: number;
  step_statuses: Record<string, string>;
  next_recommended_action?: string | null;
}

export interface Citation {
  source_code: string;
  title: string;
  authority: string;
  official_url: string;
  chunk_id: string;
  section: string;
  excerpt: string;
  score: number;
}

export interface ConversationMessage {
  id: number;
  conversation_id: number;
  role: 'user' | 'assistant' | 'system';
  content: string;
  language: LanguageCode;
  input_mode: 'text' | 'voice';
  provider_mode?: string | null;
  extracted_fields: Record<string, unknown>;
  missing_fields_snapshot: MissingField[];
  citations: Citation[];
  next_question_field?: string | null;
  uncertainty_flag: boolean;
  latency_ms?: number | null;
  estimated_tokens?: number | null;
  estimated_cost_usd?: number | null;
  created_at: string;
}

export interface SourceDocument {
  id: number;
  source_code: string;
  title: string;
  authority: string;
  official_url: string;
  document_type: string;
  published_date?: string | null;
  verification_status: string;
  summary: string;
  tags: string[];
  chunks: { chunk_id: string; section: string; text: string }[];
}

export interface ChecklistItem {
  id: number;
  business_id: number;
  item_key: string;
  document_name: string;
  why_needed: string;
  requirement_status: 'mandatory' | 'conditional' | 'recommended';
  condition_note?: string | null;
  verification_status: string;
  is_available: boolean;
  user_notes?: string | null;
  source_title?: string | null;
  source_url?: string | null;
  source_code?: string | null;
}

export interface MockApplication {
  id: number;
  business_id: number;
  reference_code: string;
  journey_code: string;
  submission_status: string;
  form_data: Record<string, any>;
  missing_required_fields: { field_key: string; label: string }[];
  validation_errors: { field: string; message: string }[];
  is_valid: boolean;
  pdf_generated_at?: string | null;
  updated_at: string;
}

export interface EvaluationRun {
  id: number;
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  avg_latency_ms: number;
  source_retrieval_rate: number;
  unsupported_answer_rate: number;
  total_estimated_cost_usd: number;
  provider_mode: string;
  results: {
    id: string;
    category: string;
    language: string;
    input: string;
    passed: boolean;
    latency_ms: number;
    citations_found: number;
    notes: string;
  }[];
  created_at: string;
}
