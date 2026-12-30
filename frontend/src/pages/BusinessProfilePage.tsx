import React, { useEffect, useState } from 'react';
import { Save } from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import { StatusBadge } from '../components/Badges';

export const BusinessProfilePage: React.FC = () => {
  const { business, businessId, refreshOverview } = useApp();
  const [form, setForm] = useState<any>({});
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    if (business) setForm({ ...business });
  }, [business]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!businessId) return;
    setSaving(true);
    setNotice(null);
    try {
      await api.updateBusiness(businessId, {
        business_name: form.business_name || null,
        owner_name: form.owner_name || null,
        business_type: form.business_type || null,
        entity_constitution: form.entity_constitution || null,
        state: form.state || null,
        district: form.district || null,
        pin_code: form.pin_code || null,
        business_activity: form.business_activity || null,
        investment_lakhs: form.investment_lakhs !== '' && form.investment_lakhs != null ? Number(form.investment_lakhs) : null,
        turnover_lakhs: form.turnover_lakhs !== '' && form.turnover_lakhs != null ? Number(form.turnover_lakhs) : null,
        employee_count: form.employee_count !== '' && form.employee_count != null ? Number(form.employee_count) : null,
        has_aadhaar: form.has_aadhaar,
        has_pan: form.has_pan,
        has_gstin: form.has_gstin,
        has_bank_account: form.has_bank_account,
      });
      await refreshOverview(businessId);
      setNotice('Profile saved and MSME classification / checklist re-evaluated.');
    } catch (ex: any) {
      setNotice(`Error: ${ex?.message || 'Save failed'}`);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Structured Business Profile</h1>
          <p className="text-sm text-slate-600">
            Extracted from conversation or edited directly. No unstated details are invented.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <StatusBadge variant="verified">
            Tier: {business?.msme_classification || 'Pending'}
          </StatusBadge>
        </div>
      </div>

      {notice && (
        <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-2.5 text-sm text-blue-800">
          {notice}
        </div>
      )}

      <form onSubmit={handleSave} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft space-y-5">
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            ['business_name', 'Business / Enterprise Name', 'text'],
            ['owner_name', 'Owner / Authorized Signatory', 'text'],
            ['state', 'State / UT', 'text'],
            ['district', 'District', 'text'],
            ['pin_code', 'PIN Code', 'text'],
            ['business_activity', 'Main Activity (NIC description)', 'text'],
            ['investment_lakhs', 'Investment in Plant & Machinery (₹ Lakh)', 'number'],
            ['turnover_lakhs', 'Annual Turnover excl. Exports (₹ Lakh)', 'number'],
            ['employee_count', 'Number of Employees', 'number'],
          ].map(([key, label, type]) => (
            <div key={key}>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{label}</label>
              <input
                type={type}
                step="any"
                value={form[key] ?? ''}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
              />
            </div>
          ))}

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Business Type</label>
            <select
              value={form.business_type || ''}
              onChange={(e) => setForm({ ...form, business_type: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="">Not specified</option>
              <option value="manufacturing">Manufacturing</option>
              <option value="services">Services</option>
              <option value="trading">Trading (verify eligibility)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Organisation Type</label>
            <select
              value={form.entity_constitution || ''}
              onChange={(e) => setForm({ ...form, entity_constitution: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            >
              <option value="">Not specified</option>
              <option value="proprietorship">Proprietorship</option>
              <option value="partnership">Partnership</option>
              <option value="llp">LLP</option>
              <option value="pvt_ltd">Private Limited / Company</option>
              <option value="huf">HUF</option>
              <option value="cooperative">Cooperative / Society / Trust</option>
            </select>
          </div>
        </div>

        <div className="pt-2 border-t border-slate-100 grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {[
            ['has_aadhaar', 'Aadhaar (OTP-linked) Ready'],
            ['has_pan', 'PAN Card Available'],
            ['has_gstin', 'Has GSTIN Registered'],
            ['has_bank_account', 'Bank Account & IFSC Ready'],
          ].map(([key, label]) => (
            <label key={key} className="flex items-center gap-2 rounded-xl border border-slate-200 p-3 text-xs font-medium text-slate-700 cursor-pointer hover:bg-slate-50">
              <input
                type="checkbox"
                checked={Boolean(form[key])}
                onChange={(e) => setForm({ ...form, [key]: e.target.checked })}
                className="h-4 w-4 rounded text-blue-600"
              />
              {label}
            </label>
          ))}
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-xl bg-navy-900 hover:bg-navy-800 px-5 py-2.5 text-sm font-semibold text-white transition disabled:opacity-60"
          >
            <Save className="h-4 w-4" /> {saving ? 'Saving...' : 'Save & Re-evaluate Journey'}
          </button>
        </div>
      </form>
    </div>
  );
};
