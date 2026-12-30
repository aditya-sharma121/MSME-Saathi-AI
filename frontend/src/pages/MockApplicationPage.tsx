import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  RefreshCw,
  Save,
  ShieldAlert,
} from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import type { MockApplication } from '../types';
import { StatusBadge } from '../components/Badges';

export const MockApplicationPage: React.FC = () => {
  const { businessId, refreshOverview } = useApp();
  const [app, setApp] = useState<MockApplication | null>(null);
  const [form, setForm] = useState<Record<string, any>>({});
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const load = async () => {
    if (!businessId) return;
    const data = await api.getMockApplication(businessId);
    setApp(data);
    setForm(data.form_data || {});
  };

  useEffect(() => {
    load();
  }, [businessId]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!app) return;
    setSaving(true);
    setNotice(null);
    try {
      const updated = await api.updateMockApplication(app.id, form);
      setApp(updated);
      setForm(updated.form_data || {});
      if (businessId) await refreshOverview(businessId);
      setNotice(
        updated.is_valid
          ? 'Draft validated! Download the PDF worksheet below (MOCK — NOT SUBMITTED).'
          : 'Draft saved with validation warnings. Fix highlighted items before downloading.'
      );
    } catch (ex: any) {
      setNotice(`Error: ${ex?.message || 'Save failed'}`);
    } finally {
      setSaving(false);
    }
  };

  const handleSync = async () => {
    if (!businessId) return;
    const synced = await api.syncMockApplication(businessId);
    setApp(synced);
    setForm(synced.form_data || {});
    setNotice('Re-synced fields from latest Business Profile.');
  };

  if (!app) {
    return <div className="text-sm text-slate-500">Loading mock application worksheet...</div>;
  }

  return (
    <div className="space-y-6">
      {/* Unmistakable Mock Label */}
      <div className="rounded-2xl border-2 border-rose-300 bg-rose-50 p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-start gap-3">
          <ShieldAlert className="h-6 w-6 text-rose-700 shrink-0 mt-0.5" />
          <div>
            <div className="font-extrabold text-rose-900 text-sm tracking-wide">
              MOCK APPLICATION / DRAFT ONLY — NOT OFFICIALLY SUBMITTED
            </div>
            <p className="text-xs text-rose-800 mt-0.5">
              This worksheet helps you prepare your details before applying directly on{' '}
              <a href="https://udyamregistration.gov.in" target="_blank" rel="noreferrer" className="underline font-semibold">
                https://udyamregistration.gov.in
              </a>{' '}
              (FREE). MSME Saathi AI never claims official submission or approval.
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-lg bg-white border border-rose-200 px-3 py-1 font-mono text-xs font-bold text-rose-800">
            {app.reference_code}
          </span>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <StatusBadge variant={app.is_valid ? 'verified' : 'warning'}>
            {app.is_valid ? 'All Required Fields Valid' : `${app.missing_required_fields.length} Missing / ${app.validation_errors.length} Errors`}
          </StatusBadge>
          <StatusBadge variant="mock">{app.submission_status}</StatusBadge>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={handleSync}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 px-3.5 py-2 text-xs font-semibold text-slate-700"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Sync from Profile
          </button>
          <button
            type="button"
            onClick={async () => {
              try {
                await api.downloadMockPdf(app.id, app.reference_code);
                setNotice('Downloaded MOCK PDF draft (NOT OFFICIALLY SUBMITTED).');
              } catch (ex: any) {
                setNotice(`Error: ${ex?.message || 'PDF download failed'}`);
              }
            }}
            className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 px-4 py-2 text-xs font-semibold text-white shadow"
          >
            <Download className="h-3.5 w-3.5" /> Download Mock PDF Draft
          </button>
        </div>
      </div>

      {notice && (
        <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-2.5 text-sm text-blue-900">
          {notice}
        </div>
      )}

      {(app.missing_required_fields.length > 0 || app.validation_errors.length > 0) && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 space-y-2 text-xs text-amber-900">
          <div className="font-bold flex items-center gap-1.5">
            <AlertTriangle className="h-4 w-4" /> Review Required Before Exporting Final Worksheet
          </div>
          <ul className="list-disc pl-5 space-y-1">
            {app.missing_required_fields.map((m) => (
              <li key={m.field_key}>Missing required field: <strong>{m.label}</strong></li>
            ))}
            {app.validation_errors.map((err, i) => (
              <li key={i}><strong>{err.field}:</strong> {err.message}</li>
            ))}
          </ul>
        </div>
      )}

      <form onSubmit={handleSave} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft space-y-5">
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            ['business_name', 'Enterprise / Business Name *', 'text', 'e.g., Taj Step Footwear'],
            ['owner_name', 'Owner / Authorized Signatory *', 'text', 'e.g., Rajesh Kumar'],
            ['state', 'State / UT *', 'text', 'e.g., Uttar Pradesh'],
            ['district', 'District *', 'text', 'e.g., Agra'],
            ['pin_code', 'PIN Code (6 digits) *', 'text', 'e.g., 282001'],
            ['business_activity', 'Main Business Activity *', 'text', 'e.g., Leather footwear manufacturing'],
            ['investment_lakhs', 'Investment in Plant & Machinery (₹ Lakh) *', 'number', 'e.g., 45'],
            ['turnover_lakhs', 'Annual Turnover excl. Exports (₹ Lakh) *', 'number', 'e.g., 180'],
            ['employee_count', 'Number of Employees *', 'number', 'e.g., 12'],
            ['aadhaar_last4', 'Aadhaar Last 4 Digits ONLY (Privacy Safe)', 'text', 'e.g., 1234'],
            ['pan_masked_or_draft', 'PAN (Draft or Masked)', 'text', 'e.g., ABCDE1234F or XXXX1234F'],
            ['gstin_draft', 'GSTIN (Only if applicable)', 'text', '15-char GSTIN or leave blank'],
            ['bank_ifsc', 'Bank IFSC Code', 'text', 'e.g., SBIN0001234'],
            ['bank_account_last4', 'Bank Account (Last 4 Digits)', 'text', 'e.g., 5678'],
            ['commencement_date', 'Commencement Date', 'date', ''],
          ].map(([key, label, type, ph]) => (
            <div key={key}>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{label}</label>
              <input
                type={type}
                step="any"
                placeholder={ph}
                value={form[key] ?? ''}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
              />
            </div>
          ))}

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Business Type *</label>
            <select
              value={form.business_type || ''}
              onChange={(e) => setForm({ ...form, business_type: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="">Select</option>
              <option value="manufacturing">Manufacturing</option>
              <option value="services">Services</option>
              <option value="trading">Trading</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Organisation Type *</label>
            <select
              value={form.entity_constitution || ''}
              onChange={(e) => setForm({ ...form, entity_constitution: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="">Select</option>
              <option value="proprietorship">Proprietorship</option>
              <option value="partnership">Partnership</option>
              <option value="llp">LLP</option>
              <option value="pvt_ltd">Private Limited / Company</option>
              <option value="huf">HUF</option>
              <option value="cooperative">Cooperative / Society / Trust</option>
            </select>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
          <div className="text-xs text-slate-500 flex items-center gap-1.5">
            {app.is_valid && <CheckCircle2 className="h-4 w-4 text-emerald-600" />}
            Never stores full Aadhaar numbers. Validate & download PDF draft for portal entry.
          </div>
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-xl bg-navy-900 hover:bg-navy-800 px-5 py-2.5 text-sm font-semibold text-white transition"
          >
            <Save className="h-4 w-4" /> {saving ? 'Validating...' : 'Save & Validate Draft'}
          </button>
        </div>
      </form>
    </div>
  );
};
