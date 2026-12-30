import React, { useEffect, useState } from 'react';
import { CheckCircle2, Circle, ExternalLink, Info } from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import type { ChecklistItem } from '../types';
import { StatusBadge } from '../components/Badges';

export const DocumentChecklistPage: React.FC = () => {
  const { businessId, refreshOverview } = useApp();
  const [items, setItems] = useState<ChecklistItem[]>([]);
  const [note, setNote] = useState('');
  const [readyCount, setReadyCount] = useState(0);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    if (!businessId) return;
    setLoading(true);
    try {
      const data = await api.getChecklist(businessId);
      setItems(data.items);
      setNote(data.is_paperless_note);
      setReadyCount(data.ready_count);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [businessId]);

  const toggle = async (item: ChecklistItem) => {
    const updated = await api.toggleChecklistItem(item.id, { is_available: !item.is_available });
    setItems((prev) => prev.map((it) => (it.id === updated.id ? updated : it)));
    setReadyCount((prev) => (updated.is_available ? prev + 1 : Math.max(0, prev - 1)));
    if (businessId) await refreshOverview(businessId);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Personalized Document Checklist</h1>
          <p className="text-sm text-slate-600">
            Every item cites its official Ministry of MSME rule. No mandatory requirement is invented.
          </p>
        </div>
        <div className="rounded-xl bg-white border border-slate-200 px-4 py-2 text-sm font-bold text-navy-900 shadow-soft">
          Ready: <span className="text-emerald-700">{readyCount}</span> / {items.length}
        </div>
      </div>

      {note && (
        <div className="rounded-2xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900 flex gap-2.5">
          <Info className="h-5 w-5 text-blue-600 shrink-0 mt-0.5" />
          <span>{note}</span>
        </div>
      )}

      {loading ? (
        <div className="text-sm text-slate-500">Loading checklist...</div>
      ) : items.length === 0 ? (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-6 text-sm text-amber-900">
          No Udyam checklist generated because this business is currently routed to Referral & Escalation (outside Udyam scope). We never invent mandatory document lists for unsupported licences.
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div
              key={item.id}
              className={`rounded-2xl border p-5 bg-white shadow-soft transition ${
                item.is_available ? 'border-emerald-200' : 'border-slate-200'
              }`}
            >
              <div className="flex items-start justify-between gap-4">
                <button
                  onClick={() => toggle(item)}
                  className="flex items-start gap-3 text-left flex-1"
                >
                  {item.is_available ? (
                    <CheckCircle2 className="h-6 w-6 text-emerald-600 shrink-0 mt-0.5" />
                  ) : (
                    <Circle className="h-6 w-6 text-slate-300 hover:text-blue-500 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <div className={`font-bold text-base ${item.is_available ? 'text-emerald-900' : 'text-navy-900'}`}>
                      {item.document_name}
                    </div>
                    <p className="mt-1 text-sm text-slate-600 leading-relaxed">{item.why_needed}</p>
                    {item.condition_note && (
                      <p className="mt-1.5 text-xs text-indigo-700 bg-indigo-50 rounded-lg px-2.5 py-1 inline-block">
                        Note: {item.condition_note}
                      </p>
                    )}
                    <div className="mt-2.5 flex flex-wrap items-center gap-3 text-xs">
                      {item.source_url && (
                        <a
                          href={item.source_url}
                          target="_blank"
                          rel="noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="text-blue-700 font-semibold hover:underline inline-flex items-center gap-1"
                        >
                          [{item.source_code}] {item.source_title} <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  </div>
                </button>

                <div className="flex flex-col items-end gap-1.5 shrink-0">
                  <StatusBadge variant={item.requirement_status === 'mandatory' ? 'warning' : 'conditional'}>
                    {item.requirement_status.toUpperCase()}
                  </StatusBadge>
                  <StatusBadge variant={item.is_available ? 'verified' : 'missing'}>
                    {item.is_available ? 'AVAILABLE' : 'PENDING'}
                  </StatusBadge>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
