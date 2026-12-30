import type {
  BusinessProfile,
  ChecklistItem,
  ConversationMessage,
  EvaluationRun,
  JourneySummary,
  LanguageCode,
  MockApplication,
  SourceDocument,
  User,
  WorkflowProgress,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';
const STORAGE_TOKEN = 'msme_saathi_token';

export function getAuthToken(): string | null {
  try {
    return localStorage.getItem(STORAGE_TOKEN);
  } catch {
    return null;
  }
}

export function setAuthToken(token: string | null): void {
  try {
    if (token) localStorage.setItem(STORAGE_TOKEN, token);
    else localStorage.removeItem(STORAGE_TOKEN);
  } catch {
    // ignore storage errors
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });
  if (!res.ok) {
    let errText = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data?.detail) errText = String(data.detail);
    } catch {
      // ignore parse failure
    }
    throw new Error(errText);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () =>
    request<{
      status: string;
      database_backend: string;
      provider_mode: string;
      is_simulated_ai: boolean;
      rag: { backend: string; total_chunks: number; unique_sources: number };
    }>('/health'),

  demoLogin: (payload: { name: string; email?: string; preferred_language: LanguageCode }) =>
    request<{
      access_token: string;
      token_type: string;
      is_demo_session: boolean;
      user: User;
      default_business_id: number;
      mode: string;
      note: string;
    }>('/auth/demo-login', { method: 'POST', body: JSON.stringify(payload) }),

  listUserBusinesses: (userId: number) =>
    request<BusinessProfile[]>(`/businesses/user/${userId}`),

  createBusiness: (payload: { user_id: number; business_name?: string; owner_name?: string }) =>
    request<BusinessProfile>('/businesses', { method: 'POST', body: JSON.stringify(payload) }),

  getBusinessOverview: (businessId: number) =>
    request<{
      business: BusinessProfile;
      journey: JourneySummary;
      progress: WorkflowProgress;
      document_readiness: { ready: number; total: number };
      missing_mandatory_count: number;
      latest_interaction: { role: string; content: string; language: string; provider_mode?: string; created_at: string } | null;
    }>(`/businesses/${businessId}`),

  updateBusiness: (businessId: number, payload: Partial<BusinessProfile>) =>
    request<{ business: BusinessProfile; journey: JourneySummary; progress: WorkflowProgress }>(
      `/businesses/${businessId}`,
      { method: 'PATCH', body: JSON.stringify(payload) }
    ),

  getReferral: (businessId: number) =>
    request<{
      journey_code: string;
      journey_title: string;
      escalation_needed: boolean;
      escalation_reason: string | null;
      unresolved_requirements: string[];
      out_of_scope_requests: string[];
      official_portals: { name: string; url: string; authority: string; purpose: string }[];
      local_help_channel: { authority: string; note: string };
      next_steps: string[];
      disclaimer: string;
    }>(`/businesses/${businessId}/referral`),

  listConversations: (businessId: number) =>
    request<{ id: number; business_id: number; language: string; title: string; message_count: number; updated_at: string }[]>(
      `/assistant/conversations/${businessId}`
    ),

  getMessages: (conversationId: number) =>
    request<ConversationMessage[]>(`/assistant/conversations/${conversationId}/messages`),

  chat: (payload: {
    business_id: number;
    conversation_id?: number | null;
    message: string;
    language: LanguageCode;
    input_mode: 'text' | 'voice';
  }) =>
    request<{
      conversation_id: number;
      user_message: ConversationMessage;
      assistant_message: ConversationMessage;
      business_profile: BusinessProfile;
      journey_summary: JourneySummary;
      workflow_progress: WorkflowProgress;
      provider_mode: string;
      is_simulated_ai: boolean;
    }>('/assistant/chat', { method: 'POST', body: JSON.stringify(payload) }),

  listSources: () => request<SourceDocument[]>('/knowledge/sources'),

  searchKnowledge: (payload: { query: string; top_k?: number; business_id?: number }) =>
    request<{ query: string; count: number; backend: string; results: any[]; evidence_note: string }>(
      '/knowledge/search',
      { method: 'POST', body: JSON.stringify(payload) }
    ),

  getChecklist: (businessId: number) =>
    request<{
      business_id: number;
      journey_code: string;
      is_paperless_note: string;
      ready_count: number;
      total_count: number;
      items: ChecklistItem[];
    }>(`/checklist/${businessId}`),

  toggleChecklistItem: (itemId: number, payload: { is_available: boolean; user_notes?: string }) =>
    request<ChecklistItem>(`/checklist/${itemId}`, { method: 'PATCH', body: JSON.stringify(payload) }),

  getMockApplication: (businessId: number) =>
    request<MockApplication>(`/applications/business/${businessId}`),

  syncMockApplication: (businessId: number) =>
    request<MockApplication>(`/applications/business/${businessId}/sync`, { method: 'POST' }),

  updateMockApplication: (applicationId: number, formData: Record<string, any>) =>
    request<MockApplication>(`/applications/${applicationId}`, {
      method: 'PUT',
      body: JSON.stringify({ form_data: formData }),
    }),

  pdfDownloadUrl: (applicationId: number) => `${API_BASE}/applications/${applicationId}/pdf`,

  downloadMockPdf: async (applicationId: number, referenceCode: string) => {
    const token = getAuthToken();
    const res = await fetch(`${API_BASE}/applications/${applicationId}/pdf`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) {
      let msg = `PDF download failed (${res.status})`;
      try {
        const d = await res.json();
        if (d?.detail) msg = String(d.detail);
      } catch {
        // ignore
      }
      throw new Error(msg);
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${referenceCode}_MOCK_DRAFT.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  },

  getEvaluationScenarios: () => request<{ total: number; scenarios: any[] }>('/evaluation/scenarios'),

  runEvaluation: () => request<EvaluationRun>('/evaluation/run', { method: 'POST' }),

  listEvaluationRuns: () => request<EvaluationRun[]>('/evaluation/runs'),

  getTelemetry: () =>
    request<{
      assistant_turns: number;
      avg_latency_ms: number;
      total_estimated_tokens: number;
      total_estimated_cost_usd: number;
      uncertainty_warnings_issued: number;
    }>('/evaluation/telemetry'),
};
