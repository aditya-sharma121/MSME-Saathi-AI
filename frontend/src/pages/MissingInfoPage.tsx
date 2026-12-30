import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, MessageSquare, Send } from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import { StatusBadge } from '../components/Badges';

export const MissingInfoPage: React.FC = () => {
  const { business, businessId, language, refreshOverview } = useApp();
  const navigate = useNavigate();
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const missing = business?.missing_fields || [];
  const mandatory = missing.filter((m) => m.is_mandatory);
  const conditional = missing.filter((m) => !m.is_mandatory);

  const submitAnswer = async (fieldKey: string, text: string) => {
    if (!businessId || !text.trim()) return;
    setSubmitting(fieldKey);
    setMsg(null);
    try {
      await api.chat({
        business_id: businessId,
        message: text.trim(),
        language,
        input_mode: 'text',
      });
      setAnswers((prev) => ({ ...prev, [fieldKey]: '' }));
      await refreshOverview(businessId);
      setMsg('Answer saved and workflow state updated.');
    } catch (e: any) {
      setMsg(`Error: ${e?.message || 'Could not update'}`);
    } finally {
      setSubmitting(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Missing Information Checker</h1>
          <p className="text-sm text-slate-600">
            Targeted questions generated strictly for uncollected required fields — answered items are never re-asked.
          </p>
        </div>
        <button
          onClick={() => navigate('/assistant')}
          className="inline-flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 px-4 py-2 text-xs font-semibold text-white transition"
        >
          <MessageSquare className="h-3.5 w-3.5" /> Answer via Voice Assistant
        </button>
      </div>

      {msg && <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-sm text-emerald-800">{msg}</div>}

      {missing.length === 0 ? (
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-8 text-center">
          <CheckCircle2 className="h-10 w-10 text-emerald-600 mx-auto mb-2" />
          <h2 className="text-lg font-bold text-emerald-900">No Missing Information!</h2>
          <p className="text-sm text-emerald-800 mt-1">
            All required details for this journey have been captured. Proceed to your Document Checklist or Mock Application Preview.
          </p>
          <div className="mt-4 flex justify-center gap-3">
            <button
              onClick={() => navigate('/checklist')}
              className="rounded-xl bg-emerald-700 hover:bg-emerald-600 px-4 py-2 text-xs font-semibold text-white"
            >
              Open Document Checklist
            </button>
            <button
              onClick={() => navigate('/mock-application')}
              className="rounded-xl border border-emerald-700 text-emerald-800 px-4 py-2 text-xs font-semibold"
            >
              Mock Application Preview
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {mandatory.length > 0 && (
            <div className="space-y-3">
              <h2 className="text-sm font-bold uppercase tracking-wider text-amber-700 flex items-center gap-1.5">
                <AlertCircle className="h-4 w-4" /> Mandatory Missing Fields ({mandatory.length})
              </h2>
              {mandatory.map((m) => {
                const qText =
                  language === 'hi'
                    ? m.question_hi || m.question_en
                    : language === 'hinglish'
                    ? m.question_hinglish || m.question_en
                    : m.question_en;
                return (
                  <div key={m.field_key} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="font-bold text-navy-900">{m.label}</div>
                      <StatusBadge variant="warning">Mandatory • {m.source_code || 'Verified'}</StatusBadge>
                    </div>
                    <p className="text-xs text-slate-600"><strong>Why needed:</strong> {m.why_needed}</p>
                    <p className="text-sm font-medium text-blue-900 bg-blue-50 rounded-xl px-3 py-2">{qText}</p>
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        submitAnswer(m.field_key, answers[m.field_key] || '');
                      }}
                      className="flex gap-2"
                    >
                      <input
                        type="text"
                        value={answers[m.field_key] || ''}
                        onChange={(e) => setAnswers({ ...answers, [m.field_key]: e.target.value })}
                        placeholder="Type your answer..."
                        className="flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
                      />
                      <button
                        type="submit"
                        disabled={submitting === m.field_key}
                        className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 hover:bg-navy-800 px-4 py-2 text-xs font-semibold text-white"
                      >
                        <Send className="h-3.5 w-3.5" /> Submit
                      </button>
                    </form>
                  </div>
                );
              })}
            </div>
          )}

          {conditional.length > 0 && (
            <div className="space-y-3 pt-2">
              <h2 className="text-sm font-bold uppercase tracking-wider text-indigo-700">
                Conditional Fields ({conditional.length})
              </h2>
              {conditional.map((m) => (
                <div key={m.field_key} className="rounded-2xl border border-indigo-100 bg-indigo-50/40 p-5 space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="font-bold text-navy-900">{m.label}</div>
                    <StatusBadge variant="conditional">Conditional</StatusBadge>
                  </div>
                  <p className="text-xs text-slate-600">{m.condition_note || m.why_needed}</p>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      submitAnswer(m.field_key, answers[m.field_key] || '');
                    }}
                    className="flex gap-2 pt-1"
                  >
                    <input
                      type="text"
                      value={answers[m.field_key] || ''}
                      onChange={(e) => setAnswers({ ...answers, [m.field_key]: e.target.value })}
                      placeholder="e.g., GST exempt / Yes I have GSTIN..."
                      className="flex-1 rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
                    />
                    <button
                      type="submit"
                      className="rounded-xl bg-indigo-700 hover:bg-indigo-600 px-4 py-2 text-xs font-semibold text-white"
                    >
                      Save
                    </button>
                  </form>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
