import React from 'react';
import { CheckCircle2, Clock, Circle, ExternalLink } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { StatusBadge } from '../components/Badges';

const STEP_META = [
  { key: 'understand_business', title: '1. Business Understanding', desc: 'Extract structured profile from voice/text without inventing values.' },
  { key: 'journey_detection', title: '2. Smart Journey Detection', desc: 'Apply transparent MSME rules (S.O. 1364(E)) & official evidence.' },
  { key: 'collect_missing_info', title: '3. Missing Information Check', desc: 'Ask targeted follow-up questions only for remaining gaps.' },
  { key: 'document_checklist', title: '4. Document Checklist', desc: 'Verify mandatory vs conditional items (Udyam is paperless).' },
  { key: 'mock_application', title: '5. Mock Application Draft', desc: 'Auto-fill, validate, edit & export watermarked PDF draft.' },
  { key: 'official_referral', title: '6. Official Portal / Escalation', desc: 'Route to official .gov.in portal, DIC, or CHAMPIONS.' },
];

export const JourneyProgressPage: React.FC = () => {
  const { journey, progress, business } = useApp();
  const statuses = progress?.step_statuses || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Journey Detection & Progress</h1>
          <p className="text-sm text-slate-600">
            Transparent decision rationale backed by official Ministry of MSME notifications.
          </p>
        </div>
        <StatusBadge variant={journey?.status === 'verified' ? 'verified' : 'provisional'}>
          {journey?.status?.toUpperCase() || 'PROVISIONAL'}
        </StatusBadge>
      </div>

      {/* Decision Summary Card */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="text-xs font-semibold uppercase tracking-wider text-blue-600">Selected Journey</div>
            <h2 className="text-xl font-bold text-navy-900 mt-0.5">{journey?.title || 'Pending'}</h2>
            <p className="text-sm text-slate-600 mt-1">{journey?.description}</p>
          </div>
          <div className="text-right">
            <div className="text-xs text-slate-500">Official Fee</div>
            <div className="text-sm font-bold text-emerald-700">{journey?.fee_info}</div>
            {journey?.confidence != null && (
              <div className="text-xs text-slate-500 mt-1">
                Match confidence: {(journey.confidence * 100).toFixed(0)}%
              </div>
            )}
          </div>
        </div>

        <div className="rounded-xl bg-blue-50 border border-blue-100 p-4 text-sm text-navy-900">
          <strong>Reason for Selection:</strong> {journey?.reason}
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
              Applicable Conditions
            </h3>
            <ul className="space-y-1.5 text-sm text-slate-700 list-disc pl-5">
              {(journey?.applicable_conditions || []).map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          </div>
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
              Unresolved Questions / Flags
            </h3>
            {business?.unresolved_questions && business.unresolved_questions.length > 0 ? (
              <ul className="space-y-1.5 text-sm text-amber-800 list-disc pl-5">
                {business.unresolved_questions.map((u, i) => (
                  <li key={i}>{u}</li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-emerald-700 font-medium">No unresolved questions detected.</p>
            )}
          </div>
        </div>

        {journey?.official_portal_url && (
          <a
            href={journey.official_portal_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-sm font-semibold text-blue-700 hover:underline"
          >
            Official Authority Portal: {journey.official_portal_url} <ExternalLink className="h-3.5 w-3.5" />
          </a>
        )}
      </div>

      {/* Stepper */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-bold text-navy-900">End-to-End Workflow Steps</h2>
          <span className="text-sm font-bold text-blue-700">{progress?.completion_percent ?? 0}% Complete</span>
        </div>
        <div className="space-y-3">
          {STEP_META.map((s) => {
            const st = statuses[s.key] || 'pending';
            return (
              <div
                key={s.key}
                className={`rounded-xl border p-4 flex items-center justify-between gap-4 ${
                  st === 'done'
                    ? 'border-emerald-200 bg-emerald-50/50'
                    : st === 'in_progress'
                    ? 'border-blue-200 bg-blue-50/50'
                    : 'border-slate-200 bg-slate-50/40'
                }`}
              >
                <div className="flex items-start gap-3">
                  {st === 'done' ? (
                    <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0 mt-0.5" />
                  ) : st === 'in_progress' ? (
                    <Clock className="h-5 w-5 text-blue-600 shrink-0 mt-0.5" />
                  ) : (
                    <Circle className="h-5 w-5 text-slate-300 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <div className="font-semibold text-sm text-navy-900">{s.title}</div>
                    <div className="text-xs text-slate-600">{s.desc}</div>
                  </div>
                </div>
                <StatusBadge variant={st === 'done' ? 'verified' : st === 'in_progress' ? 'conditional' : 'missing'}>
                  {st.replace('_', ' ').toUpperCase()}
                </StatusBadge>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
