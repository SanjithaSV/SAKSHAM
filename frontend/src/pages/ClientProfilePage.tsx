import React, { useEffect, useState } from 'react';
import { CheckCircle2, Lock, Save, Shield } from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { SupportedLanguage } from '../i18n/translations';

export const ClientProfilePage: React.FC = () => {
  const { user, refreshUser, setLanguage } = useAuth();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [prefLang, setPrefLang] = useState<SupportedLanguage>(user?.preferred_language || 'en');
  const [district, setDistrict] = useState(user?.client_profile?.district || 'Bengaluru Urban');
  const [taluk, setTaluk] = useState(user?.client_profile?.taluk_or_city || '');
  const [maritalStatus, setMaritalStatus] = useState(user?.client_profile?.marital_status || '');
  const [quickExit, setQuickExit] = useState(Boolean(user?.client_profile?.safety_quick_exit_enabled));

  const [privacyData, setPrivacyData] = useState<any>(null);
  const [savedMsg, setSavedMsg] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    apiRequest('/auth/me/privacy-and-consents')
      .then(setPrivacyData)
      .catch(() => null);
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg('');
    try {
      await apiRequest('/auth/me/client-profile', {
        method: 'PUT',
        body: JSON.stringify({
          full_name: fullName,
          phone,
          preferred_language: prefLang,
          district,
          taluk_or_city: taluk,
          marital_status: maritalStatus,
          safety_quick_exit_enabled: quickExit,
        }),
      });
      setLanguage(prefLang);
      await refreshUser();
      setSavedMsg('Profile & privacy preferences saved.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-5xl space-y-6">
      <div>
        <span className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
          Personal Preferences, Safety & Consent Audit
        </span>
        <h1 className="text-2xl font-extrabold text-indigoDeep">Profile & Settings</h1>
      </div>

      {savedMsg && (
        <div className="rounded-xl border border-tealMuted-100 bg-tealMuted-50 p-3.5 text-xs font-semibold text-tealMuted-700 flex items-center gap-2">
          <CheckCircle2 className="h-4 w-4" /> {savedMsg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <form onSubmit={handleSave} className="lg:col-span-7 saksham-card p-6 space-y-4">
          <h2 className="text-base font-extrabold text-indigoDeep">Basic Details & Safety Options</h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="saksham-label">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="saksham-input"
              />
            </div>
            <div>
              <label className="saksham-label">Phone (Optional)</label>
              <input
                type="tel"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                className="saksham-input"
              />
            </div>
            <div>
              <label className="saksham-label">District (Karnataka)</label>
              <input
                type="text"
                value={district}
                onChange={(e) => setDistrict(e.target.value)}
                className="saksham-input"
              />
            </div>
            <div>
              <label className="saksham-label">Town / Taluk (Optional)</label>
              <input
                type="text"
                value={taluk}
                onChange={(e) => setTaluk(e.target.value)}
                className="saksham-input"
              />
            </div>
            <div>
              <label className="saksham-label">Marital Status (Optional)</label>
              <input
                type="text"
                value={maritalStatus}
                onChange={(e) => setMaritalStatus(e.target.value)}
                placeholder="e.g., Married / Widowed / Single"
                className="saksham-input"
              />
            </div>
            <div>
              <label className="saksham-label">Interface Language</label>
              <select
                value={prefLang}
                onChange={(e) => setPrefLang(e.target.value as SupportedLanguage)}
                className="saksham-input"
              >
                <option value="en">English</option>
                <option value="kn">ಕನ್ನಡ (UI Preview)</option>
                <option value="hi">हिन्दी (UI Preview)</option>
              </select>
            </div>
          </div>

          <label className="flex items-start gap-2.5 rounded-xl border border-indigoDeep-100 bg-canvasWarm p-3.5 text-xs cursor-pointer">
            <input
              type="checkbox"
              checked={quickExit}
              onChange={(e) => setQuickExit(e.target.checked)}
              className="mt-0.5"
            />
            <div>
              <div className="font-bold text-indigoDeep flex items-center gap-1">
                <Shield className="h-3.5 w-3.5 text-red-600" /> Enable "Quick Exit" Safety Button in Top Bar
              </div>
              <div className="text-charcoal-muted mt-0.5">
                Displays a one-click red button at the top of your screen to immediately leave SAKSHAM if someone enters
                the room on a shared device.
              </div>
            </div>
          </label>

          <button type="submit" disabled={saving} className="saksham-btn-primary">
            <Save className="h-4 w-4" /> {saving ? 'Saving...' : 'Save Preferences'}
          </button>
        </form>

        {/* Consent & Privacy Audit Log */}
        <div className="lg:col-span-5 space-y-5">
          <div className="saksham-card p-5 space-y-3">
            <h2 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
              <Lock className="h-4 w-4 text-tealMuted" /> Your Active Consent Records
            </h2>
            <p className="text-xs text-charcoal-muted">
              Active lawyer/document permissions currently granted:{' '}
              <strong>{privacyData?.active_permissions_count ?? 0}</strong>
            </p>
            <div className="space-y-2 max-h-56 overflow-y-auto">
              {(privacyData?.consents || []).map((c: any) => (
                <div key={c.id} className="rounded-lg border border-indigoDeep-100 bg-canvasWarm p-3 text-xs">
                  <div className="flex items-center justify-between font-bold">
                    <span className="text-indigoDeep">{c.grantee_name}</span>
                    <span className={c.is_active ? 'text-tealMuted-700' : 'text-red-700'}>
                      {c.is_active ? 'ACTIVE' : 'REVOKED'}
                    </span>
                  </div>
                  <p className="text-charcoal-muted mt-1">{c.purpose_statement}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="saksham-card p-5 space-y-2.5">
            <h3 className="text-sm font-extrabold text-indigoDeep">Recent Account Security Audit Trail</h3>
            <div className="space-y-1.5 max-h-48 overflow-y-auto text-xs">
              {(privacyData?.recent_audit_events || []).map((a: any) => (
                <div key={a.id} className="flex items-center justify-between border-b border-indigoDeep-100/60 pb-1.5">
                  <span className="font-semibold text-charcoal">{a.action.replace(/_/g, ' ')}</span>
                  <span className="text-charcoal-muted">{a.outcome}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
