import React, { useEffect, useState } from 'react';
import { AlertTriangle, Building2, Compass, ExternalLink, ShieldAlert } from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import { StatusBadge } from '../components/Badges';

export const ReferralPage: React.FC = () => {
  const { businessId } = useApp();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (!businessId) return;
    api.getReferral(businessId).then(setData).catch(() => {});
  }, [businessId]);

  if (!data) return <div className="text-sm text-slate-500">Loading official referral channels...</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Referral & Escalation Guidance</h1>
          <p className="text-sm text-slate-600">
            Verified official Government of India portals and escalation pathways. Zero invented contact details.
          </p>
        </div>
        <StatusBadge variant={data.escalation_needed ? 'warning' : 'verified'}>
          {data.escalation_needed ? 'ESCALATION RECOMMENDED' : 'STANDARD ONLINE PORTAL'}
        </StatusBadge>
      </div>

      {data.escalation_needed && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-5 text-sm text-amber-950 flex gap-3">
          <AlertTriangle className="h-5 w-5 text-amber-700 shrink-0 mt-0.5" />
          <div>
            <div className="font-bold">Why Escalation / Verification Is Flagged</div>
            <p className="mt-1">{data.escalation_reason}</p>
          </div>
        </div>
      )}

      <div className="grid md:grid-cols-2 gap-4">
        {data.official_portals.map((p: any, idx: number) => (
          <div key={idx} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft flex flex-col">
            <div className="flex items-center gap-2 text-blue-700 text-xs font-semibold mb-1">
              <Compass className="h-4 w-4" /> {p.authority}
            </div>
            <h2 className="font-bold text-navy-900">{p.name}</h2>
            <p className="text-sm text-slate-600 mt-1.5 flex-1">{p.purpose}</p>
            <a
              href={p.url}
              target="_blank"
              rel="noreferrer"
              className="mt-3 inline-flex items-center gap-1.5 text-sm font-semibold text-blue-700 hover:underline"
            >
              {p.url} <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
          <h2 className="text-base font-bold text-navy-900 flex items-center gap-2 mb-3">
            <Building2 className="h-4 w-4 text-purple-600" /> Local Handholding Authority
          </h2>
          <div className="font-semibold text-sm text-navy-900">{data.local_help_channel.authority}</div>
          <p className="text-sm text-slate-600 mt-2 leading-relaxed">{data.local_help_channel.note}</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
          <h2 className="text-base font-bold text-navy-900 mb-3">Source-Backed Next Steps</h2>
          <ol className="list-decimal pl-5 space-y-1.5 text-sm text-slate-700">
            {(data.next_steps || []).map((st: string, i: number) => (
              <li key={i}>{st}</li>
            ))}
          </ol>
        </div>
      </div>

      <div className="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-xs text-rose-900 flex items-center gap-2.5">
        <ShieldAlert className="h-4 w-4 shrink-0" />
        <span>{data.disclaimer}</span>
      </div>
    </div>
  );
};
