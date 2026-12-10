import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  Bell,
  BookOpen,
  Briefcase,
  Calendar,
  FileUp,
  FolderLock,
  HelpingHand,
  PhoneCall,
  Sparkles,
  UserCheck,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { DOMAIN_LABELS, DomainIcon, LegalSafetyBanner } from '../components/DesignSystem';
import { useAuth } from '../context/AuthContext';

export const ClientDashboardPage: React.FC = () => {
  const { user, systemHealth } = useAuth();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    apiRequest('/cases/dashboard/client')
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="py-12 text-center text-sm font-semibold text-charcoal-muted">Loading your personal assistance centre...</div>;
  }

  return (
    <div className="space-y-6">
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-xs font-semibold text-red-800 flex items-center gap-2">
          <AlertCircle className="h-4 w-4" /> {error}
        </div>
      )}

      {/* Personalised Supportive Welcome & Prominent Get Legal Help CTA */}
      <div className="saksham-card overflow-hidden">
        <div className="bg-gradient-to-r from-indigoDeep to-indigoDeep-700 px-6 py-6 sm:px-8 text-white">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-5">
            <div className="space-y-1.5 max-w-2xl">
              <div className="text-xs font-bold uppercase tracking-wider text-goldWarm-100">
                Personal Legal Assistance Centre · {data?.district || 'Karnataka'}
              </div>
              <h1 className="text-2xl font-extrabold">
                Welcome, {data?.welcome_name || user?.full_name}
              </h1>
              <p className="text-sm text-indigoDeep-100 leading-relaxed">
                Take things one step at a time. Describe a new concern in plain words, review documents requested by
                your lawyer, or check your property and family rights.
              </p>
            </div>
            <div className="flex flex-wrap gap-3 shrink-0">
              <Link
                to="/get-help"
                className="inline-flex items-center gap-2 rounded-xl bg-goldWarm px-5 py-3 text-sm font-extrabold text-white shadow-sm hover:bg-goldWarm-600 transition-colors"
              >
                <Sparkles className="h-4 w-4" />
                <span>Get Legal Help</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/client/documents"
                className="inline-flex items-center gap-2 rounded-xl bg-white/10 border border-white/20 px-4 py-3 text-sm font-bold text-white hover:bg-white/20 transition-colors"
              >
                <FolderLock className="h-4 w-4" />
                <span>My Documents ({data?.stats?.documents_in_vault ?? 0})</span>
              </Link>
            </div>
          </div>
        </div>

        {/* Summary Bar */}
        <div className="grid grid-cols-2 sm:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-indigoDeep-100/70 bg-surfaceWarm">
          <div className="px-5 py-3.5">
            <div className="text-xs font-semibold text-charcoal-muted">Active Matters</div>
            <div className="mt-0.5 text-xl font-extrabold text-indigoDeep">{data?.stats?.active_cases ?? 0}</div>
          </div>
          <div className="px-5 py-3.5">
            <div className="text-xs font-semibold text-charcoal-muted">Pending Document Requests</div>
            <div className="mt-0.5 text-xl font-extrabold text-goldWarm-600">
              {data?.stats?.pending_document_requests ?? 0}
            </div>
          </div>
          <div className="px-5 py-3.5">
            <div className="text-xs font-semibold text-charcoal-muted">Upcoming Appointments</div>
            <div className="mt-0.5 text-xl font-extrabold text-tealMuted-700">
              {data?.stats?.upcoming_appointments ?? 0}
            </div>
          </div>
          <div className="px-5 py-3.5">
            <div className="text-xs font-semibold text-charcoal-muted">Private Vault Files</div>
            <div className="mt-0.5 text-xl font-extrabold text-indigoDeep">{data?.stats?.documents_in_vault ?? 0}</div>
          </div>
        </div>
      </div>

      {/* Pending Document Requests Alert (if any) */}
      {data?.pending_document_requests?.length > 0 && (
        <div className="saksham-card p-5 border-l-4 border-l-goldWarm">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
              <FileUp className="h-4 w-4 text-goldWarm-600" />
              Documents Requested by Your Lawyer
            </h2>
            <Link to="/client/documents" className="text-xs font-bold text-tealMuted-700 hover:underline">
              Upload in My Documents →
            </Link>
          </div>
          <div className="space-y-3">
            {data.pending_document_requests.map((req: any) => (
              <div
                key={req.id}
                className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-lg border border-goldWarm-100 bg-goldWarm-50/70 p-3.5"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-bold text-indigoDeep">{req.title}</span>
                    <span className="rounded bg-white px-2 py-0.5 text-[10px] font-bold text-charcoal-muted border border-goldWarm-100">
                      {req.case_number}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-charcoal-muted">{req.relevance_explanation}</p>
                </div>
                <Link
                  to={`/client/documents?caseId=${req.case_id}&category=${req.evidence_category}`}
                  className="saksham-btn-primary text-xs py-2 px-3.5 shrink-0"
                >
                  Upload Requested File
                </Link>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Main Two-Column Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left: Active Matters & Recommended Educational Resources */}
        <div className="lg:col-span-7 space-y-6">
          <div className="saksham-card p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-extrabold text-indigoDeep flex items-center gap-2">
                <Briefcase className="h-4 w-4 text-tealMuted" /> Your Active Matters
              </h2>
              <Link to="/client/cases" className="text-xs font-bold text-tealMuted-700 hover:underline">
                View All Cases →
              </Link>
            </div>

            {data?.active_matters?.length === 0 ? (
              <div className="rounded-xl border border-dashed border-indigoDeep-100 bg-canvasWarm p-6 text-center space-y-3">
                <p className="text-sm font-semibold text-indigoDeep">You have not saved a personal matter yet.</p>
                <p className="text-xs text-charcoal-muted max-w-md mx-auto">
                  Start with our gentle step-by-step intake to understand what laws apply and organise your situation
                  privately.
                </p>
                <Link to="/get-help" className="saksham-btn-teal text-xs">
                  <Sparkles className="h-3.5 w-3.5" /> Start Guided Legal Help
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {data?.active_matters?.map((m: any) => (
                  <Link
                    key={m.id}
                    to={`/client/cases?caseId=${m.id}`}
                    className="block rounded-xl border border-indigoDeep-100/80 bg-canvasWarm/50 p-4 hover:border-tealMuted hover:bg-white transition-all"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-bold text-tealMuted-700">{m.case_number}</span>
                      <span className="rounded-full bg-indigoDeep-50 px-2.5 py-0.5 text-[11px] font-bold text-indigoDeep">
                        {m.status.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <h3 className="mt-1 text-sm font-bold text-indigoDeep">{m.title}</h3>
                    <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-charcoal-muted">
                      <span>{DOMAIN_LABELS[m.domain_category] || m.domain_category}</span>
                      <span>·</span>
                      <span>District: {m.district || 'Karnataka'}</span>
                      {m.assigned_lawyer_name && (
                        <>
                          <span>·</span>
                          <span className="font-semibold text-indigoDeep flex items-center gap-1">
                            <UserCheck className="h-3.5 w-3.5 text-tealMuted" /> {m.assigned_lawyer_name}
                          </span>
                        </>
                      )}
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>

          {/* Recommended Educational Guides */}
          <div className="saksham-card p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-extrabold text-indigoDeep flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-tealMuted" /> Recommended Rights Guides
              </h2>
              <Link to="/rights" className="text-xs font-bold text-tealMuted-700 hover:underline">
                Open Full Library →
              </Link>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {(data?.recommended_domains || []).map((dom: any) => (
                <Link
                  key={dom.id}
                  to={`/rights?domain=${dom.id}`}
                  className="rounded-xl border border-indigoDeep-100/70 p-3.5 hover:border-tealMuted hover:bg-canvasWarm transition-colors"
                >
                  <div className="flex items-center gap-2 text-indigoDeep font-bold text-xs">
                    <DomainIcon domainId={dom.id} className="h-4 w-4 text-tealMuted shrink-0" />
                    <span>{dom.title}</span>
                  </div>
                  <p className="mt-1.5 text-xs text-charcoal-muted line-clamp-2">{dom.short_description}</p>
                </Link>
              ))}
            </div>
          </div>
        </div>

        {/* Right: Appointments, Recent Activity & Free Legal Aid */}
        <div className="lg:col-span-5 space-y-6">
          {/* Upcoming Appointments */}
          <div className="saksham-card p-5">
            <h2 className="text-base font-extrabold text-indigoDeep flex items-center gap-2 mb-3">
              <Calendar className="h-4 w-4 text-tealMuted" /> Upcoming Appointments
            </h2>
            {data?.upcoming_appointments?.length === 0 ? (
              <p className="text-xs text-charcoal-muted">No scheduled consultations right now.</p>
            ) : (
              <div className="space-y-3">
                {data?.upcoming_appointments?.map((appt: any) => (
                  <div key={appt.id} className="rounded-lg border border-indigoDeep-100 bg-canvasWarm p-3.5 text-xs">
                    <div className="font-bold text-indigoDeep text-sm">{appt.title}</div>
                    <div className="mt-1 text-charcoal-muted">With: {appt.lawyer_name}</div>
                    <div className="mt-1 font-semibold text-tealMuted-700">
                      {appt.scheduled_at ? new Date(appt.scheduled_at).toLocaleString() : 'Scheduled'} · {appt.mode}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Recent Activity */}
          <div className="saksham-card p-5">
            <h2 className="text-base font-extrabold text-indigoDeep flex items-center gap-2 mb-3">
              <Bell className="h-4 w-4 text-tealMuted" /> Recent Activity
            </h2>
            {data?.recent_activity?.length === 0 ? (
              <p className="text-xs text-charcoal-muted">Updates from your matters will appear here.</p>
            ) : (
              <div className="space-y-2.5">
                {data?.recent_activity?.map((act: any) => (
                  <div key={act.id} className="border-b border-indigoDeep-100/60 pb-2.5 last:border-b-0 last:pb-0">
                    <div className="text-xs font-bold text-indigoDeep">{act.title}</div>
                    <p className="text-xs text-charcoal-muted mt-0.5">{act.body}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Free Legal Aid Access Card */}
          <div className="saksham-card p-5 bg-tealMuted-50/70 border-tealMuted-100">
            <div className="flex items-center gap-2 text-xs font-extrabold uppercase tracking-wider text-tealMuted-700">
              <HelpingHand className="h-4 w-4" /> Free Legal Aid (Section 12(c))
            </div>
            <p className="mt-2 text-xs text-charcoal leading-relaxed">
              Every woman in India is eligible to apply for free legal services via <strong>KSLSA</strong>, District
              Legal Services Authorities (DLSAs), or NALSA regardless of income.
            </p>
            <div className="mt-3 flex flex-wrap items-center gap-2">
              <Link to="/legal-aid" className="saksham-btn-teal text-xs py-2 px-3">
                Find Nearest Legal Aid Office
              </Link>
              <span className="inline-flex items-center gap-1 text-xs font-bold text-tealMuted-700 px-2">
                <PhoneCall className="h-3.5 w-3.5" /> Helpline 15100
              </span>
            </div>
          </div>
        </div>
      </div>

      <LegalSafetyBanner isDemoAi={systemHealth?.ai_is_demo_mode ?? true} compact />
    </div>
  );
};
