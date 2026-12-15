import React, { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { AlertCircle, CheckCircle2, KeyRound, Lock, Scale, ShieldCheck, User } from 'lucide-react';
import { apiRequest } from '../api/client';
import { PublicHeader } from '../components/AppShell';
import { DOMAIN_LABELS } from '../components/DesignSystem';
import { useAuth, UserBundle } from '../context/AuthContext';

const KARNATAKA_DISTRICTS = [
  'Bengaluru Urban',
  'Bengaluru Rural',
  'Mysuru',
  'Dharwad',
  'Dakshina Kannada (Mangaluru)',
  'Belagavi',
  'Kalaburagi',
  'Mandya',
  'Tumakuru',
  'Shivamogga',
  'Udupi',
  'Hassan',
  'Ballari',
  'Other District',
];

export const AuthPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialMode = (searchParams.get('mode') as 'login' | 'register' | 'recover') || 'login';
  const initialRole = (searchParams.get('role') as 'CLIENT' | 'LAWYER') || 'CLIENT';
  const redirectPath = searchParams.get('next') || '';

  const [mode, setMode] = useState<'login' | 'register' | 'recover'>(initialMode);
  const [role, setRole] = useState<'CLIENT' | 'LAWYER'>(initialRole);
  const [error, setError] = useState<string>('');
  const [recoveryNotice, setRecoveryNotice] = useState<string>('');
  const [submitting, setSubmitting] = useState<boolean>(false);

  // Form states
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [phone, setPhone] = useState('');
  const [district, setDistrict] = useState('Bengaluru Urban');

  // Lawyer registration fields
  const [barNumber, setBarNumber] = useState('');
  const [stateBar, setStateBar] = useState('Karnataka State Bar Council');
  const [yearsExp, setYearsExp] = useState(5);
  const [officeCity, setOfficeCity] = useState('Bengaluru');
  const [selectedSpecs, setSelectedSpecs] = useState<string[]>(['inheritance_succession']);
  const [acceptsLegalAid, setAcceptsLegalAid] = useState(true);

  const { loginWithToken } = useAuth();
  const navigate = useNavigate();

  const finishAuth = (res: { access_token: string; user: UserBundle }) => {
    loginWithToken(res.access_token, res.user);
    if (redirectPath) {
      navigate(redirectPath);
      return;
    }
    navigate(res.user.role === 'LAWYER' ? '/lawyer/dashboard' : '/client/dashboard');
  };

  const quickDemoLogin = async (demoEmail: string) => {
    setError('');
    setSubmitting(true);
    try {
      const res = await apiRequest<{ access_token: string; user: UserBundle }>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: demoEmail, password: 'SakshamDemo@123' }),
      });
      finishAuth(res);
    } catch (err: any) {
      setError(err.message || 'Demo login failed.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setRecoveryNotice('');
    setSubmitting(true);
    try {
      if (mode === 'login') {
        const res = await apiRequest<{ access_token: string; user: UserBundle }>('/auth/login', {
          method: 'POST',
          body: JSON.stringify({ email, password }),
        });
        finishAuth(res);
      } else if (mode === 'recover') {
        const res = await apiRequest<{ message: string }>('/auth/password-recovery', {
          method: 'POST',
          body: JSON.stringify({ email }),
        });
        setRecoveryNotice(res.message);
      } else if (role === 'CLIENT') {
        const res = await apiRequest<{ access_token: string; user: UserBundle }>('/auth/register/client', {
          method: 'POST',
          body: JSON.stringify({
            full_name: fullName,
            email,
            password,
            phone: phone || undefined,
            district,
          }),
        });
        finishAuth(res);
      } else {
        const res = await apiRequest<{ access_token: string; user: UserBundle }>('/auth/register/lawyer', {
          method: 'POST',
          body: JSON.stringify({
            full_name: fullName,
            email,
            password,
            phone: phone || undefined,
            bar_council_number: barNumber,
            state_bar_council: stateBar,
            years_experience: Number(yearsExp),
            office_city: officeCity,
            practice_districts: [officeCity, district],
            specialisations: selectedSpecs,
            accepts_legal_aid_referrals: acceptsLegalAid,
          }),
        });
        finishAuth(res);
      }
    } catch (err: any) {
      setError(err.message || 'Authentication failed.');
    } finally {
      setSubmitting(false);
    }
  };

  const toggleSpec = (id: string) => {
    setSelectedSpecs((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  return (
    <div className="min-h-screen flex flex-col bg-canvasWarm">
      <PublicHeader />
      <div className="mx-auto flex-1 w-full max-w-5xl px-4 py-10 sm:px-6">
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          {/* Left Form Column */}
          <div className="lg:col-span-7 saksham-card p-6 sm:p-8">
            <div className="mb-5">
              <h1 className="text-xl sm:text-2xl font-extrabold text-indigoDeep">
                {mode === 'login'
                  ? 'Sign In to SAKSHAM'
                  : mode === 'recover'
                  ? 'Recover Your Password'
                  : role === 'LAWYER'
                  ? 'Create an Advocate Account'
                  : 'Create Your Private Account'}
              </h1>
              <p className="mt-1 text-sm text-charcoal-muted">
                {mode === 'login'
                  ? 'Access your saved cases, private documents, or advocate workspace.'
                  : mode === 'recover'
                  ? 'Enter your registered email address to receive recovery instructions.'
                  : 'Your account keeps your cases and uploaded files private under your control.'}
              </p>
            </div>

            <div
              role="tablist"
              aria-label="Account actions"
              className="grid grid-cols-3 gap-1.5 rounded-xl bg-indigoDeep-50/70 p-1 mb-6"
            >
              <button
                type="button"
                role="tab"
                aria-selected={mode === 'login'}
                onClick={() => {
                  setMode('login');
                  setError('');
                }}
                className={`rounded-lg px-2.5 py-2 text-xs sm:text-sm font-bold transition-colors ${
                  mode === 'login' ? 'bg-indigoDeep text-white shadow-sm' : 'text-charcoal-muted hover:text-indigoDeep'
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={mode === 'register'}
                onClick={() => {
                  setMode('register');
                  setError('');
                }}
                className={`rounded-lg px-2.5 py-2 text-xs sm:text-sm font-bold transition-colors ${
                  mode === 'register' ? 'bg-indigoDeep text-white shadow-sm' : 'text-charcoal-muted hover:text-indigoDeep'
                }`}
              >
                Create Account
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={mode === 'recover'}
                onClick={() => {
                  setMode('recover');
                  setError('');
                }}
                className={`rounded-lg px-2.5 py-2 text-xs sm:text-sm font-bold transition-colors ${
                  mode === 'recover' ? 'bg-indigoDeep text-white shadow-sm' : 'text-charcoal-muted hover:text-indigoDeep'
                }`}
              >
                Recover Password
              </button>
            </div>

            {mode === 'register' && (
              <div className="mb-5 grid grid-cols-1 sm:grid-cols-2 gap-3">
                <button
                  type="button"
                  onClick={() => setRole('CLIENT')}
                  className={`flex items-center gap-3 rounded-xl border p-3.5 text-left transition-colors ${
                    role === 'CLIENT'
                      ? 'border-tealMuted bg-tealMuted-50 text-indigoDeep ring-1 ring-tealMuted'
                      : 'border-indigoDeep-100 bg-white text-charcoal-muted hover:bg-canvasWarm'
                  }`}
                >
                  <User className="h-5 w-5 text-tealMuted shrink-0" />
                  <div>
                    <div className="text-sm font-extrabold">Woman / Client</div>
                    <div className="text-xs text-charcoal-muted">Seeking rights & case help</div>
                  </div>
                </button>
                <button
                  type="button"
                  onClick={() => setRole('LAWYER')}
                  className={`flex items-center gap-3 rounded-xl border p-3.5 text-left transition-colors ${
                    role === 'LAWYER'
                      ? 'border-indigoDeep bg-indigoDeep-50 text-indigoDeep ring-1 ring-indigoDeep'
                      : 'border-indigoDeep-100 bg-white text-charcoal-muted hover:bg-canvasWarm'
                  }`}
                >
                  <Scale className="h-5 w-5 text-indigoDeep shrink-0" />
                  <div>
                    <div className="text-sm font-extrabold">Advocate / Lawyer</div>
                    <div className="text-xs text-charcoal-muted">Bar-enrolled practitioner</div>
                  </div>
                </button>
              </div>
            )}

            {error && (
              <div role="alert" className="mb-4 flex items-start gap-2.5 rounded-lg border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800">
                <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
                <span>{error}</span>
              </div>
            )}

            {recoveryNotice && (
              <div role="status" className="mb-4 flex items-start gap-2.5 rounded-lg border border-tealMuted-100 bg-tealMuted-50 p-3.5 text-sm font-medium text-tealMuted-700">
                <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" />
                <span>{recoveryNotice}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'register' && (
                <div>
                  <label className="saksham-label">
                    Full Name <span className="text-red-600">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder={role === 'LAWYER' ? 'Adv. Full Name' : 'Your Name'}
                    className="saksham-input"
                  />
                </div>
              )}

              <div>
                <label className="saksham-label">
                  Email Address <span className="text-red-600">*</span>
                </label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@example.com"
                  className="saksham-input"
                />
              </div>

              {mode !== 'recover' && (
                <div>
                  <label className="saksham-label">
                    Password <span className="text-red-600">*</span>{' '}
                    {mode === 'register' && <span className="font-normal text-charcoal-muted">(minimum 8 characters)</span>}
                  </label>
                  <input
                    type="password"
                    required
                    minLength={8}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                    className="saksham-input"
                  />
                </div>
              )}

              {mode === 'register' && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="saksham-label">Phone (Optional)</label>
                    <input
                      type="tel"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                      placeholder="+91-XXXXXXXXXX"
                      className="saksham-input"
                    />
                  </div>
                  <div>
                    <label className="saksham-label">District (Karnataka)</label>
                    <select
                      value={district}
                      onChange={(e) => setDistrict(e.target.value)}
                      className="saksham-input"
                    >
                      {KARNATAKA_DISTRICTS.map((d) => (
                        <option key={d} value={d}>
                          {d}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              )}

              {mode === 'register' && role === 'LAWYER' && (
                <div className="space-y-4 rounded-xl border border-indigoDeep-100 bg-canvasWarm p-4">
                  <div className="text-xs font-bold text-indigoDeep">
                    Professional Enrolment Details (Submitted for Bar Verification)
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="saksham-label">Bar Enrolment Number</label>
                      <input
                        type="text"
                        required
                        value={barNumber}
                        onChange={(e) => setBarNumber(e.target.value)}
                        placeholder="KAR/XXXX/20XX"
                        className="saksham-input"
                      />
                    </div>
                    <div>
                      <label className="saksham-label">State Bar Council</label>
                      <input
                        type="text"
                        required
                        value={stateBar}
                        onChange={(e) => setStateBar(e.target.value)}
                        className="saksham-input"
                      />
                    </div>
                    <div>
                      <label className="saksham-label">Primary Practice City</label>
                      <input
                        type="text"
                        required
                        value={officeCity}
                        onChange={(e) => setOfficeCity(e.target.value)}
                        className="saksham-input"
                      />
                    </div>
                    <div>
                      <label className="saksham-label">Years of Practice</label>
                      <input
                        type="number"
                        min={0}
                        max={65}
                        value={yearsExp}
                        onChange={(e) => setYearsExp(Number(e.target.value))}
                        className="saksham-input"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="saksham-label">Areas of Specialisation</label>
                    <div className="flex flex-wrap gap-1.5 mt-1">
                      {Object.entries(DOMAIN_LABELS).map(([id, label]) => (
                        <button
                          type="button"
                          key={id}
                          onClick={() => toggleSpec(id)}
                          className={`rounded-md px-2.5 py-1 text-xs font-semibold border ${
                            selectedSpecs.includes(id)
                              ? 'bg-indigoDeep text-white border-indigoDeep'
                              : 'bg-white text-charcoal-muted border-indigoDeep-100'
                          }`}
                        >
                          {label}
                        </button>
                      ))}
                    </div>
                  </div>

                  <label className="flex items-center gap-2 text-xs font-semibold text-charcoal">
                    <input
                      type="checkbox"
                      checked={acceptsLegalAid}
                      onChange={(e) => setAcceptsLegalAid(e.target.checked)}
                    />
                    <span>I accept pro-bono / Legal Aid panel referrals for eligible women</span>
                  </label>
                  <p className="text-[11px] text-charcoal-muted">
                    Note: Newly registered lawyer profiles appear as <strong>Pending Verification</strong> until Bar
                    Council enrolment credentials are verified.
                  </p>
                </div>
              )}

              <button type="submit" disabled={submitting} className="w-full saksham-btn-primary py-3">
                {submitting
                  ? 'Please wait...'
                  : mode === 'login'
                  ? 'Sign In Securely'
                  : mode === 'recover'
                  ? 'Send Password Recovery Instructions'
                  : role === 'LAWYER'
                  ? 'Register Advocate Account (Pending Verification)'
                  : 'Create My Private Account'}
              </button>
            </form>
          </div>

          {/* Right Info & Labelled Demo Credentials Column */}
          <div className="lg:col-span-5 space-y-5">
            <div className="saksham-card p-6 space-y-3.5 border-l-4 border-l-tealMuted">
              <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-tealMuted-700">
                <KeyRound className="h-4 w-4" /> Instant Demonstration Accounts
              </div>
              <p className="text-sm text-charcoal-muted leading-relaxed">
                Explore both interconnected layers of SAKSHAM immediately using clearly labelled{' '}
                <strong>[DEMO]</strong> accounts pre-loaded with a Mysuru inheritance & mutation matter:
              </p>

              <div className="space-y-3 pt-1">
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => quickDemoLogin('ananya.demo@saksham.example')}
                  className="w-full rounded-xl border border-indigoDeep-100 bg-canvasWarm p-3.5 text-left hover:border-tealMuted hover:bg-white transition-colors"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-extrabold text-indigoDeep">1. Demo Client Experience</span>
                    <span className="rounded bg-tealMuted-50 px-2.5 py-0.5 text-xs font-bold text-tealMuted-700 shrink-0">
                      One-Click Sign In
                    </span>
                  </div>
                  <div className="mt-1.5 text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
                    <strong>Ananya Rao (Demo Client)</strong> · View supportive dashboard, private vs shared documents,
                    and lawyer requests.
                  </div>
                </button>

                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => quickDemoLogin('meera.kulkarni.demo@saksham.example')}
                  className="w-full rounded-xl border border-indigoDeep-100 bg-canvasWarm p-3.5 text-left hover:border-indigoDeep hover:bg-white transition-colors"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-extrabold text-indigoDeep">2. Demo Lawyer Workspace</span>
                    <span className="rounded bg-indigoDeep-50 px-2.5 py-0.5 text-xs font-bold text-indigoDeep shrink-0">
                      One-Click Sign In
                    </span>
                  </div>
                  <div className="mt-1.5 text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
                    <strong>Adv. Meera Kulkarni [DEMO PROFILE]</strong> · Inspect structured facts, consented evidence,
                    statutory research & drafting studio.
                  </div>
                </button>
              </div>
            </div>

            <div className="saksham-card p-6 space-y-3">
              <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigoDeep">
                <Lock className="h-4 w-4 text-tealMuted" /> Privacy Guarantees
              </div>
              <p className="text-sm text-charcoal-muted leading-relaxed">
                • <strong>No Aadhaar required:</strong> Create an account using only an email address and password.
              </p>
              <p className="text-sm text-charcoal-muted leading-relaxed">
                • <strong>Explore without signing in:</strong> You can still browse{' '}
                <Link to="/rights" className="text-tealMuted-700 font-bold underline">
                  Understand My Rights
                </Link>{' '}
                and{' '}
                <Link to="/legal-aid" className="text-tealMuted-700 font-bold underline">
                  Free Legal Aid
                </Link>{' '}
                freely without an account.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
