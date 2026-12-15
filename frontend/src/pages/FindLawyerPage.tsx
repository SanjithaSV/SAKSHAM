import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import {
  AlertCircle,
  Award,
  CheckCircle2,
  Filter,
  Globe,
  HelpingHand,
  Lock,
  MapPin,
  Search,
  Send,
  ShieldCheck,
  X,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { DOMAIN_LABELS, VerificationBadge } from '../components/DesignSystem';
import { useAuth } from '../context/AuthContext';

export const FindLawyerPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const preselectCaseId = searchParams.get('caseId') || '';

  const [lawyers, setLawyers] = useState<any[]>([]);
  const [directoryNotice, setDirectoryNotice] = useState('');
  const [q, setQ] = useState('');
  const [district, setDistrict] = useState('');
  const [specialisation, setSpecialisation] = useState('');
  const [legalAidOnly, setLegalAidOnly] = useState(false);
  const [loading, setLoading] = useState(true);

  // Consultation Modal state
  const [modalLawyer, setModalLawyer] = useState<any>(null);
  const [myCases, setMyCases] = useState<any[]>([]);
  const [myDocs, setMyDocs] = useState<any[]>([]);
  const [selectedCaseId, setSelectedCaseId] = useState(preselectCaseId);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [preferredMode, setPreferredMode] = useState('VIDEO');
  const [clientMessage, setClientMessage] = useState('');
  const [consentChecked, setConsentChecked] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');

  const loadDirectory = async () => {
    setLoading(true);
    try {
      const qs = new URLSearchParams();
      if (q.trim()) qs.set('q', q.trim());
      if (district) qs.set('district', district);
      if (specialisation) qs.set('specialisation', specialisation);
      if (legalAidOnly) qs.set('legal_aid_only', 'true');
      const res = await apiRequest(`/lawyers/directory?${qs.toString()}`);
      setLawyers(res.lawyers || []);
      setDirectoryNotice(res.directory_notice || '');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDirectory();
  }, [district, specialisation, legalAidOnly]);

  const openConsultModal = async (lawyer: any) => {
    if (!user) {
      navigate('/auth?mode=login&next=/find-lawyer');
      return;
    }
    if (user.role !== 'CLIENT') {
      setError('Only Client accounts can send consultation requests.');
      return;
    }
    setError('');
    setFeedback('');
    setModalLawyer(lawyer);
    const [casesRes, docsRes] = await Promise.all([apiRequest('/cases'), apiRequest('/documents')]);
    const cList = casesRes.cases || [];
    setMyCases(cList);
    setMyDocs(docsRes.documents || []);
    setSelectedCaseId(preselectCaseId || cList[0]?.id || '');
    setSelectedDocIds([]);
    setConsentChecked(false);
    setClientMessage('');
  };

  const toggleDocSelect = (id: string) => {
    setSelectedDocIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const submitConsultation = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCaseId) {
      setError('Please create or select a case first (via Get Legal Help).');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      await apiRequest('/lawyers/consultations', {
        method: 'POST',
        body: JSON.stringify({
          case_id: selectedCaseId,
          lawyer_user_id: modalLawyer.user_id,
          client_message: clientMessage,
          preferred_mode: preferredMode,
          shared_document_ids: selectedDocIds,
          explicit_consent_confirmed: consentChecked,
        }),
      });
      setModalLawyer(null);
      setFeedback(
        `Consultation request sent to ${modalLawyer.full_name} with revocable consent (${selectedDocIds.length} document(s) shared).`
      );
    } catch (err: any) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div>
        <span className="saksham-eyebrow">Verified & Transparent Counsel Discovery</span>
        <h1 className="saksham-page-title">Find a Lawyer</h1>
        <p className="saksham-page-subtitle">
          Filter advocates by Karnataka district, area of law, languages spoken, and Legal Aid referral acceptance.
        </p>
      </div>

      {directoryNotice && (
        <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-xs sm:text-[13px] font-medium text-amber-900 flex items-start gap-2.5 leading-relaxed">
          <ShieldCheck className="h-4 w-4 shrink-0 mt-0.5 text-amber-800" />
          <span>{directoryNotice}</span>
        </div>
      )}

      {feedback && (
        <div role="status" className="rounded-xl border border-tealMuted-100 bg-tealMuted-50 p-3.5 text-sm font-medium text-tealMuted-700 flex items-center gap-2.5">
          <CheckCircle2 className="h-4 w-4 shrink-0" /> {feedback}
        </div>
      )}
      {error && !modalLawyer && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800 flex items-center gap-2.5">
          <AlertCircle className="h-4 w-4 shrink-0" /> {error}
        </div>
      )}

      {/* Search & Filters */}
      <div className="saksham-card p-4 sm:p-5 space-y-3">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-center">
          <div className="md:col-span-5 relative">
            <Search className="absolute left-3.5 top-3.5 h-4 w-4 text-charcoal-muted" />
            <input
              type="text"
              aria-label="Search advocates by name, language, or court"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && loadDirectory()}
              placeholder="Search by name, language, or court..."
              className="saksham-input pl-10"
            />
          </div>
          <div className="md:col-span-3">
            <select
              aria-label="Filter by Karnataka district"
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              className="saksham-input"
            >
              <option value="">All Karnataka Districts</option>
              <option value="Bengaluru">Bengaluru Urban / Rural</option>
              <option value="Mysuru">Mysuru & Mandya</option>
              <option value="Dharwad">Dharwad & Belagavi</option>
              <option value="Mangaluru">Mangaluru / Dakshina Kannada</option>
            </select>
          </div>
          <div className="md:col-span-4">
            <select
              aria-label="Filter by legal specialisation"
              value={specialisation}
              onChange={(e) => setSpecialisation(e.target.value)}
              className="saksham-input"
            >
              <option value="">All Legal Specialisations</option>
              {Object.entries(DOMAIN_LABELS).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          <label className="inline-flex items-center gap-2 text-sm font-semibold text-indigoDeep cursor-pointer">
            <input
              type="checkbox"
              checked={legalAidOnly}
              onChange={(e) => setLegalAidOnly(e.target.checked)}
              className="h-4 w-4 rounded border-indigoDeep-100"
            />
            <span>Show only advocates accepting Legal Aid / pro-bono referrals</span>
          </label>
          <button onClick={loadDirectory} className="saksham-btn-secondary py-2 px-4 text-xs sm:text-sm">
            <Filter className="h-4 w-4" /> Apply Filters
          </button>
        </div>
      </div>

      {/* Lawyer Cards */}
      {loading ? (
        <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading lawyer profiles...</div>
      ) : lawyers.length === 0 ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">
          No lawyer profiles match these filters. Try clearing filters or checking the{' '}
          <Link to="/legal-aid" className="text-tealMuted-700 font-bold underline">
            Official Legal Aid Directory
          </Link>
          .
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {lawyers.map((lw) => (
            <div key={lw.user_id} className="saksham-card p-6 flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <h2 className="text-lg font-extrabold text-indigoDeep">{lw.full_name}</h2>
                    <div className="mt-1 flex flex-wrap items-center gap-3 text-xs text-charcoal-muted">
                      <span className="inline-flex items-center gap-1 font-semibold">
                        <MapPin className="h-3.5 w-3.5 text-tealMuted" /> {lw.office_city}
                      </span>
                      <span className="inline-flex items-center gap-1">
                        <Award className="h-3.5 w-3.5 text-goldWarm" /> {lw.years_experience} yrs experience
                      </span>
                    </div>
                  </div>
                  <VerificationBadge status={lw.verification_status} isDemo={lw.is_demo} />
                </div>

                {lw.demo_disclaimer && (
                  <div className="rounded-lg bg-amber-50 border border-amber-200 px-3 py-2 text-xs font-medium text-amber-900 leading-relaxed">
                    {lw.demo_disclaimer}
                  </div>
                )}

                {lw.bio && <p className="text-sm text-charcoal leading-relaxed">{lw.bio}</p>}

                <div className="flex flex-wrap gap-1.5">
                  {(lw.specialisations || []).map((sp: string) => (
                    <span
                      key={sp}
                      className="rounded-md bg-indigoDeep-50 px-2.5 py-1 text-xs font-semibold text-indigoDeep"
                    >
                      {DOMAIN_LABELS[sp] || sp}
                    </span>
                  ))}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-[13px] text-charcoal-muted border-t border-indigoDeep-100/70 pt-3.5">
                  <div className="flex items-center gap-1.5">
                    <Globe className="h-3.5 w-3.5 text-tealMuted shrink-0" />
                    <span>Languages: {(lw.languages || []).join(', ') || 'English'}</span>
                  </div>
                  <div>
                    <strong>Mode:</strong> {lw.consultation_mode}
                  </div>
                  <div className="sm:col-span-2">
                    <strong>Bar Ref:</strong> {lw.bar_council_number} ({lw.state_bar_council})
                  </div>
                  <div className="sm:col-span-2 flex items-center justify-between">
                    <span>
                      <strong>Fee Note:</strong> {lw.fee_structure_note}
                    </span>
                    {lw.accepts_legal_aid_referrals && (
                      <span className="inline-flex items-center gap-1 rounded bg-tealMuted-50 px-2 py-0.5 text-[11px] font-bold text-tealMuted-700">
                        <HelpingHand className="h-3 w-3" /> Legal Aid Friendly
                      </span>
                    )}
                  </div>
                </div>
              </div>

              <div className="pt-2 border-t border-indigoDeep-100/70 flex justify-end">
                <button
                  type="button"
                  onClick={() => openConsultModal(lw)}
                  className="saksham-btn-primary text-xs sm:text-sm"
                >
                  Request Consultation (Controlled Sharing)
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Granular Consent Consultation Request Modal */}
      {modalLawyer && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Request Consultation with ${modalLawyer.full_name}`}
          className="fixed inset-0 z-50 flex items-center justify-center bg-indigoDeep/50 p-4"
        >
          <div className="saksham-card max-w-xl w-full max-h-[90vh] overflow-y-auto p-6 space-y-5">
            <div className="flex items-start justify-between gap-3 border-b border-indigoDeep-100 pb-3.5">
              <div>
                <h3 className="text-lg font-extrabold text-indigoDeep">
                  Request Consultation with {modalLawyer.full_name}
                </h3>
                <p className="text-xs sm:text-[13px] text-charcoal-muted mt-0.5">
                  Only the case summary and specific documents you tick below will be shared.
                </p>
              </div>
              <button
                type="button"
                aria-label="Close consultation modal"
                onClick={() => setModalLawyer(null)}
                className="rounded-lg p-1.5 text-charcoal-muted hover:bg-indigoDeep-50 shrink-0"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {error && (
              <div role="alert" className="rounded-lg bg-red-50 border border-red-200 p-3 text-sm font-medium text-red-800">
                {error}
              </div>
            )}

            {myCases.length === 0 ? (
              <div className="rounded-xl bg-canvasWarm p-5 text-sm space-y-2.5">
                <p className="font-bold text-indigoDeep">Please organise a case summary first.</p>
                <p className="text-charcoal-muted leading-relaxed">
                  Create a structured case in <strong>Get Legal Help</strong> so the lawyer receives clear facts without
                  you repeating your story.
                </p>
                <Link to="/get-help" className="saksham-btn-teal text-sm mt-2">
                  Start Guided Intake
                </Link>
              </div>
            ) : (
              <form onSubmit={submitConsultation} className="space-y-4 text-sm">
                <div>
                  <label className="saksham-label">1. Select Case to Share Summary</label>
                  <select
                    value={selectedCaseId}
                    onChange={(e) => setSelectedCaseId(e.target.value)}
                    className="saksham-input"
                  >
                    {myCases.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.case_number} — {c.title}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="saksham-label">2. Preferred Consultation Mode</label>
                  <select
                    value={preferredMode}
                    onChange={(e) => setPreferredMode(e.target.value)}
                    className="saksham-input"
                  >
                    <option value="VIDEO">Secure Video Consultation</option>
                    <option value="PHONE">Telephone Call</option>
                    <option value="IN_PERSON">In-Person Office Meeting</option>
                  </select>
                </div>

                <div>
                  <label className="saksham-label">
                    3. Choose Specific Documents to Share (Unchecked files stay 100% private)
                  </label>
                  {myDocs.length === 0 ? (
                    <p className="text-charcoal-muted italic">No uploaded documents in your vault yet.</p>
                  ) : (
                    <div className="space-y-1.5 max-h-36 overflow-y-auto rounded-lg border border-indigoDeep-100 p-2.5 bg-canvasWarm">
                      {myDocs.map((d) => (
                        <label key={d.id} className="flex items-center gap-2 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={selectedDocIds.includes(d.id)}
                            onChange={() => toggleDocSelect(d.id)}
                          />
                          <span className="font-semibold text-indigoDeep">{d.original_filename}</span>
                          <span className="text-charcoal-muted">({d.category})</span>
                        </label>
                      ))}
                    </div>
                  )}
                </div>

                <div>
                  <label className="saksham-label">4. Brief Note for the Advocate</label>
                  <textarea
                    rows={3}
                    required
                    value={clientMessage}
                    onChange={(e) => setClientMessage(e.target.value)}
                    placeholder="State what guidance you are looking for in your first consultation..."
                    className="saksham-input"
                  />
                </div>

                <label className="flex items-start gap-2.5 rounded-xl border border-tealMuted-100 bg-tealMuted-50/70 p-3 cursor-pointer">
                  <input
                    type="checkbox"
                    required
                    checked={consentChecked}
                    onChange={(e) => setConsentChecked(e.target.checked)}
                    className="mt-0.5"
                  />
                  <span className="text-charcoal leading-relaxed">
                    <strong className="text-indigoDeep flex items-center gap-1">
                      <Lock className="h-3.5 w-3.5 text-tealMuted" /> Explicit & Revocable Consent:
                    </strong>{' '}
                    I authorise {modalLawyer.full_name} to view the selected case summary and ONLY the{' '}
                    {selectedDocIds.length} document(s) selected above. I understand I can revoke access at any time from
                    My Cases.
                  </span>
                </label>

                <div className="flex justify-end gap-2 pt-2">
                  <button type="button" onClick={() => setModalLawyer(null)} className="saksham-btn-secondary">
                    Cancel
                  </button>
                  <button type="submit" disabled={submitting || !consentChecked} className="saksham-btn-primary">
                    <Send className="h-3.5 w-3.5" />
                    <span>{submitting ? 'Sending...' : 'Send Consultation Request'}</span>
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
