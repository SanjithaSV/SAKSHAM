import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  Briefcase,
  Calendar,
  CheckCircle2,
  CheckSquare,
  FileSearch,
  FolderLock,
  PenTool,
  UserCheck,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { DOMAIN_LABELS, VerificationBadge } from '../components/DesignSystem';

export const LawyerDashboardPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    apiRequest('/cases/dashboard/lawyer')
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const toggleTask = async (id: string) => {
    await apiRequest(`/cases/workspace/tasks/${id}/toggle`, { method: 'POST' });
    load();
  };

  if (loading) {
    return <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading advocate workspace...</div>;
  }

  return (
    <div className="space-y-6">
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-xs font-semibold text-red-800 flex items-center gap-2">
          <AlertCircle className="h-4 w-4" /> {error}
        </div>
      )}

      {/* High-Density Professional Header */}
      <div className="saksham-card p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-extrabold text-indigoDeep">{data?.lawyer_name}</h1>
            <VerificationBadge status={data?.verification_status || 'REGISTERED'} isDemo={data?.is_demo} />
          </div>
          <p className="mt-1 text-xs text-charcoal-muted">
            Consented Case Management, Structured Evidence Analysis & Grounded Statutory Research Workspace
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link to="/lawyer/research" className="saksham-btn-secondary text-xs">
            <FileSearch className="h-4 w-4 text-tealMuted" /> Statutory Research
          </Link>
          <Link to="/lawyer/drafting" className="saksham-btn-primary text-xs">
            <PenTool className="h-4 w-4" /> Drafting Assistant
          </Link>
        </div>
      </div>

      {/* KPI Metrics Row */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3.5">
        {[
          { label: 'Assigned Cases', val: data?.stats?.assigned_cases ?? 0, to: '/lawyer/cases' },
          { label: 'New Requests', val: data?.stats?.pending_consultations ?? 0, to: '/lawyer/consultations' },
          { label: 'Consented Docs', val: data?.stats?.consented_documents_to_review ?? 0, to: '/lawyer/evidence' },
          { label: 'Open Tasks', val: data?.stats?.open_tasks ?? 0, to: '/lawyer/tasks' },
          { label: 'Appointments', val: data?.stats?.upcoming_appointments ?? 0, to: '/lawyer/appointments' },
        ].map((m) => (
          <Link
            key={m.label}
            to={m.to}
            className="saksham-card p-4 hover:border-tealMuted transition-colors"
          >
            <div className="text-xs font-semibold text-charcoal-muted">{m.label}</div>
            <div className="mt-1 text-2xl font-extrabold text-indigoDeep">{m.val}</div>
          </Link>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Assigned Cases & Incoming Consultation Requests */}
        <div className="lg:col-span-7 space-y-6">
          <div className="saksham-card p-5 space-y-3.5">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                <Briefcase className="h-4 w-4 text-tealMuted" /> Consented Active Cases
              </h2>
              <Link to="/lawyer/cases" className="text-xs font-bold text-tealMuted-700 hover:underline">
                Open Case Workspace →
              </Link>
            </div>

            {data?.assigned_cases?.length === 0 ? (
              <p className="text-xs text-charcoal-muted">No client-consented cases currently assigned.</p>
            ) : (
              <div className="divide-y divide-indigoDeep-100/70">
                {data?.assigned_cases?.map((c: any) => (
                  <Link
                    key={c.id}
                    to={`/lawyer/cases?caseId=${c.id}`}
                    className="block py-3.5 first:pt-1 last:pb-1 hover:bg-canvasWarm/70 rounded-lg px-2 transition-colors"
                  >
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-extrabold text-tealMuted-700">{c.case_number}</span>
                      <span className="rounded bg-indigoDeep-50 px-2 py-0.5 text-[11px] font-bold text-indigoDeep">
                        {c.urgency} · {c.status.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <div className="mt-1 text-sm font-bold text-indigoDeep">{c.title}</div>
                    <div className="mt-1 text-xs text-charcoal-muted">
                      Client: <strong>{c.client_name}</strong> · {DOMAIN_LABELS[c.domain_category] || c.domain_category} ·{' '}
                      {c.district}
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>

          <div className="saksham-card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                <UserCheck className="h-4 w-4 text-goldWarm-600" /> Incoming Consultation Requests
              </h2>
              <Link to="/lawyer/consultations" className="text-xs font-bold text-tealMuted-700 hover:underline">
                Review All →
              </Link>
            </div>
            {data?.new_consultation_requests?.length === 0 ? (
              <p className="text-xs text-charcoal-muted">No pending consultation requests awaiting response.</p>
            ) : (
              data?.new_consultation_requests?.map((r: any) => (
                <div key={r.id} className="rounded-xl border border-goldWarm-100 bg-goldWarm-50/60 p-3.5 text-xs space-y-1.5">
                  <div className="flex items-center justify-between font-bold text-indigoDeep">
                    <span>{r.client_name}</span>
                    <span>{r.preferred_mode} · {r.shared_document_count} shared doc(s)</span>
                  </div>
                  <p className="text-charcoal-muted">{r.client_message}</p>
                  <Link to="/lawyer/consultations" className="inline-block font-bold text-tealMuted-700 underline">
                    Review & Accept / Decline →
                  </Link>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right: Tasks, Deadlines & Appointments */}
        <div className="lg:col-span-5 space-y-6">
          <div className="saksham-card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                <CheckSquare className="h-4 w-4 text-tealMuted" /> Outstanding Tasks & Deadlines
              </h2>
              <Link to="/lawyer/tasks" className="text-xs font-bold text-tealMuted-700 hover:underline">
                Manage →
              </Link>
            </div>
            {data?.tasks?.length === 0 ? (
              <p className="text-xs text-charcoal-muted">No pending tasks.</p>
            ) : (
              <div className="space-y-2">
                {data.tasks.slice(0, 5).map((tk: any) => (
                  <div
                    key={tk.id}
                    className="flex items-start gap-2.5 rounded-lg border border-indigoDeep-100 bg-canvasWarm p-3 text-xs"
                  >
                    <input
                      type="checkbox"
                      checked={tk.status === 'COMPLETED'}
                      onChange={() => toggleTask(tk.id)}
                      className="mt-0.5 cursor-pointer"
                    />
                    <div className="flex-1">
                      <div className={`font-bold ${tk.status === 'COMPLETED' ? 'line-through text-charcoal-muted' : 'text-indigoDeep'}`}>
                        {tk.title}
                      </div>
                      {tk.due_date_display && (
                        <div className="text-[11px] text-tealMuted-700 font-semibold mt-0.5">
                          Due: {tk.due_date_display} · {tk.priority}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="saksham-card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                <Calendar className="h-4 w-4 text-tealMuted" /> Upcoming Consultations
              </h2>
              <Link to="/lawyer/appointments" className="text-xs font-bold text-tealMuted-700 hover:underline">
                Schedule →
              </Link>
            </div>
            {data?.upcoming_appointments?.length === 0 ? (
              <p className="text-xs text-charcoal-muted">No upcoming consultations scheduled.</p>
            ) : (
              data?.upcoming_appointments?.map((a: any) => (
                <div key={a.id} className="rounded-lg border border-indigoDeep-100 bg-canvasWarm p-3 text-xs space-y-1">
                  <div className="font-bold text-indigoDeep">{a.title}</div>
                  <div className="text-charcoal-muted">Client: {a.client_name}</div>
                  <div className="font-semibold text-tealMuted-700">
                    {a.scheduled_at ? new Date(a.scheduled_at).toLocaleString() : ''} · {a.mode}
                  </div>
                </div>
              ))
            )}
          </div>

          <div className="saksham-card p-4 bg-indigoDeep-50/70 text-xs text-charcoal-muted flex items-start gap-2.5">
            <FolderLock className="h-4 w-4 shrink-0 text-indigoDeep mt-0.5" />
            <div>
              <strong className="text-indigoDeep">Client Consent Enforcement: </strong>
              Only cases and individual files explicitly shared by the client appear in your workspace. If a client
              revokes permission, access terminates immediately.
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
