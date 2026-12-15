import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  AlertCircle,
  BookOpen,
  Calendar,
  Clock,
  Download,
  FileUp,
  Lock,
  MessageSquare,
  Send,
  ShieldAlert,
  ShieldCheck,
  Unlock,
  UserCheck,
} from 'lucide-react';
import { apiRequest, downloadPrivateDocument } from '../api/client';
import { DOMAIN_LABELS, EpistemicBadge, formatStatusLabel } from '../components/DesignSystem';

export const ClientCasesPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const selectedId = searchParams.get('caseId') || '';

  const [cases, setCases] = useState<any[]>([]);
  const [workspace, setWorkspace] = useState<any>(null);
  const [allMyDocs, setAllMyDocs] = useState<any[]>([]);
  const [messageText, setMessageText] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [actionNotice, setActionNotice] = useState('');

  const loadCases = async () => {
    setLoading(true);
    try {
      const [casesRes, docsRes] = await Promise.all([apiRequest('/cases'), apiRequest('/documents')]);
      const list = casesRes.cases || [];
      setCases(list);
      setAllMyDocs(docsRes.documents || []);
      const activeCaseId = selectedId || list[0]?.id;
      if (activeCaseId) {
        const ws = await apiRequest(`/cases/${activeCaseId}`);
        setWorkspace(ws);
      } else {
        setWorkspace(null);
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCases();
  }, [selectedId]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspace || !messageText.trim()) return;
    try {
      await apiRequest(`/cases/${workspace.case.id}/messages`, {
        method: 'POST',
        body: JSON.stringify({ content: messageText }),
      });
      setMessageText('');
      await loadCases();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleToggleDocSharing = async (docId: string, currentlyShared: boolean) => {
    if (!workspace?.case?.assigned_lawyer_user_id) return;
    setActionNotice('');
    try {
      await apiRequest('/lawyers/permissions/document-toggle', {
        method: 'POST',
        body: JSON.stringify({
          case_id: workspace.case.id,
          lawyer_user_id: workspace.case.assigned_lawyer_user_id,
          document_id: docId,
          grant_access: !currentlyShared,
        }),
      });
      setActionNotice(
        !currentlyShared
          ? 'Document access granted to your assigned lawyer.'
          : 'Document access revoked immediately. Your lawyer can no longer view or download that file.'
      );
      await loadCases();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleRevokeLawyerAccess = async () => {
    if (!workspace?.case?.assigned_lawyer_user_id) return;
    setActionNotice('');
    try {
      await apiRequest(`/lawyers/permissions/cases/${workspace.case.id}/revoke`, {
        method: 'POST',
        body: JSON.stringify({
          lawyer_user_id: workspace.case.assigned_lawyer_user_id,
          reason: 'Revoked by client from My Cases consent control panel',
        }),
      });
      setActionNotice('All case and document permissions for the lawyer have been revoked immediately.');
      await loadCases();
    } catch (err: any) {
      setError(err.message);
    }
  };

  if (loading) {
    return <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading your matters...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <span className="saksham-eyebrow">Personal Case & Consent Manager</span>
          <h1 className="saksham-page-title">My Cases</h1>
          <p className="saksham-page-subtitle">
            Track timelines, plain-language legal explanations, lawyer requests, and control exactly which files your
            lawyer can see.
          </p>
        </div>
        <Link to="/get-help" className="saksham-btn-primary text-xs sm:text-sm shrink-0">
          + Start New Guided Case
        </Link>
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800 flex items-center gap-2.5">
          <AlertCircle className="h-4 w-4 shrink-0" /> {error}
        </div>
      )}
      {actionNotice && (
        <div role="status" className="rounded-xl border border-tealMuted-100 bg-tealMuted-50 p-3.5 text-sm font-medium text-tealMuted-700 flex items-center gap-2.5">
          <ShieldCheck className="h-4 w-4 shrink-0" /> {actionNotice}
        </div>
      )}

      {cases.length === 0 ? (
        <div className="saksham-card p-8 text-center space-y-3">
          <p className="text-base font-bold text-indigoDeep">You have no saved cases yet.</p>
          <p className="text-xs text-charcoal-muted">
            Use Guided Legal Help to describe your situation and save it as a structured case.
          </p>
          <Link to="/get-help" className="saksham-btn-teal text-xs">
            Go to Get Legal Help
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Case Selector Column */}
          <div className="lg:col-span-4 space-y-3">
            {cases.map((c) => {
              const active = workspace?.case?.id === c.id;
              return (
                <button
                  key={c.id}
                  onClick={() => setSearchParams({ caseId: c.id })}
                  className={`w-full text-left rounded-xl border p-4 transition-all ${
                    active
                      ? 'border-indigoDeep bg-indigoDeep text-white shadow-elevated'
                      : 'border-indigoDeep-100 bg-white text-charcoal hover:border-tealMuted'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 text-xs font-bold">
                    <span className={active ? 'text-goldWarm-100' : 'text-tealMuted-700'}>{c.case_number}</span>
                    <span className={`rounded px-2 py-0.5 text-[11px] ${active ? 'bg-white/15' : 'bg-indigoDeep-50 text-indigoDeep'}`}>
                      {formatStatusLabel(c.status)}
                    </span>
                  </div>
                  <div className="mt-1.5 text-[15px] font-extrabold leading-snug">{c.title}</div>
                  <div className={`mt-2 text-xs ${active ? 'text-indigoDeep-100' : 'text-charcoal-muted'}`}>
                    {DOMAIN_LABELS[c.domain_category] || c.domain_category} · {c.district}
                  </div>
                </button>
              );
            })}
          </div>

          {/* Active Case Workspace */}
          {workspace && (
            <div className="lg:col-span-8 space-y-6">
              {/* Overview Card */}
              <div className="saksham-card p-6 space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-3 border-b border-indigoDeep-100 pb-4">
                  <div>
                    <div className="text-xs font-bold text-tealMuted-700">
                      {workspace.case.case_number} · {workspace.case.district}, {workspace.case.state_jurisdiction}
                    </div>
                    <h2 className="text-xl font-extrabold text-indigoDeep mt-0.5">{workspace.case.title}</h2>
                  </div>
                  {!workspace.case.assigned_lawyer_user_id && (
                    <Link
                      to={`/find-lawyer?caseId=${workspace.case.id}`}
                      className="saksham-btn-teal text-xs py-2 px-3.5"
                    >
                      Find & Consult a Lawyer
                    </Link>
                  )}
                </div>

                <p className="text-sm text-charcoal leading-relaxed">{workspace.case.summary}</p>

                {/* Plain-Language Dual Explanation (Client View) */}
                {workspace.dual_explanation?.client_explanation && (
                  <div className="rounded-xl border border-lavenderSoft-300 bg-lavenderSoft-100/70 p-5 space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-extrabold uppercase tracking-wider text-indigoDeep">
                        What the Law Means for Your Situation (Plain-Language View)
                      </span>
                      <EpistemicBadge sourceType="PRELIMINARY_AI_INTERPRETATION" />
                    </div>
                    <p className="text-sm text-charcoal leading-relaxed">
                      {workspace.dual_explanation.client_explanation.plain_meaning}
                    </p>
                    {workspace.dual_explanation.client_explanation.possible_next_steps?.length > 0 && (
                      <div className="pt-1">
                        <div className="text-xs font-bold text-indigoDeep mb-1.5">Suggested Practical Steps:</div>
                        <ul className="space-y-1.5 text-[13px] sm:text-sm text-charcoal leading-relaxed">
                          {workspace.dual_explanation.client_explanation.possible_next_steps.map(
                            (st: string, i: number) => (
                              <li key={i}>• {st}</li>
                            )
                          )}
                        </ul>
                      </div>
                    )}
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {(workspace.dual_explanation.client_explanation.sources || []).map((s: any, i: number) => (
                        <span
                          key={i}
                          className="inline-flex items-center gap-1 rounded bg-white px-2.5 py-1 text-xs font-bold text-tealMuted-700 border border-indigoDeep-100"
                        >
                          <BookOpen className="h-3.5 w-3.5 shrink-0" /> {s.citation}
                        </span>
                      ))}
                    </div>
                    <p className="text-xs text-charcoal-muted italic leading-relaxed">
                      {workspace.dual_explanation.client_explanation.uncertainty_indicator}
                    </p>
                  </div>
                )}
              </div>

              {/* Assigned Lawyer & Granular Revocable Document Consent Panel */}
              <div className="saksham-card p-6 space-y-4 border-l-4 border-l-indigoDeep">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-base font-extrabold text-indigoDeep flex items-center gap-2">
                      <UserCheck className="h-4 w-4 text-tealMuted" /> Assigned Lawyer & Document Access Controls
                    </h3>
                    <p className="text-xs text-charcoal-muted">
                      {workspace.case.assigned_lawyer_name
                        ? `Currently authorised counsel: ${workspace.case.assigned_lawyer_name}`
                        : 'No lawyer currently has access to this case.'}
                    </p>
                  </div>
                  {workspace.case.assigned_lawyer_user_id && (
                    <button
                      type="button"
                      onClick={handleRevokeLawyerAccess}
                      className="rounded-lg border border-red-200 bg-red-50 px-3 py-1.5 text-xs font-bold text-red-700 hover:bg-red-100"
                    >
                      Revoke All Lawyer Access
                    </button>
                  )}
                </div>

                {/* Documents on this case with explicit per-file sharing switch */}
                <div className="space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-charcoal-muted uppercase tracking-wider">
                      Case Documents ({workspace.documents.length})
                    </span>
                    <Link
                      to={`/client/documents?caseId=${workspace.case.id}`}
                      className="text-xs font-bold text-tealMuted-700 hover:underline flex items-center gap-1"
                    >
                      <FileUp className="h-3.5 w-3.5" /> Upload New Document
                    </Link>
                  </div>

                  {workspace.documents.length === 0 ? (
                    <p className="text-xs text-charcoal-muted">No documents linked to this case yet.</p>
                  ) : (
                    workspace.documents.map((doc: any) => {
                      const sharedWithAssigned =
                        workspace.case.assigned_lawyer_user_id &&
                        (doc.shared_with_lawyer_ids || []).includes(workspace.case.assigned_lawyer_user_id);
                      return (
                        <div
                          key={doc.id}
                          className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-indigoDeep-100 bg-canvasWarm p-4 text-sm"
                        >
                          <div className="min-w-0">
                            <div className="font-bold text-indigoDeep break-all">{doc.original_filename}</div>
                            <div className="text-xs sm:text-[13px] text-charcoal-muted mt-0.5 leading-relaxed">
                              {doc.description || doc.metadata?.extraction_summary}
                            </div>
                          </div>
                          <div className="flex flex-wrap items-center gap-2 shrink-0">
                            {workspace.case.assigned_lawyer_user_id && (
                              <button
                                type="button"
                                onClick={() => handleToggleDocSharing(doc.id, Boolean(sharedWithAssigned))}
                                className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-bold border transition-colors ${
                                  sharedWithAssigned
                                    ? 'border-tealMuted bg-tealMuted-50 text-tealMuted-700 hover:bg-tealMuted-100/60'
                                    : 'border-indigoDeep-100 bg-white text-charcoal-muted hover:bg-indigoDeep-50'
                                }`}
                              >
                                {sharedWithAssigned ? (
                                  <>
                                    <Unlock className="h-3.5 w-3.5 shrink-0" /> Shared with Lawyer (Click to Revoke)
                                  </>
                                ) : (
                                  <>
                                    <Lock className="h-3.5 w-3.5 shrink-0" /> Private Only (Click to Share)
                                  </>
                                )}
                              </button>
                            )}
                            <button
                              type="button"
                              onClick={() =>
                                downloadPrivateDocument(doc.id, doc.original_filename).catch((err: any) =>
                                  setError(err.message || 'Unable to download document.')
                                )
                              }
                              className="saksham-btn-secondary py-2 px-3 text-xs"
                              title="Download file"
                              aria-label={`Download ${doc.original_filename}`}
                            >
                              <Download className="h-3.5 w-3.5" />
                            </button>
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>

              {/* Pending Requests & Chronological Timeline */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="saksham-card p-5 space-y-3">
                  <h3 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
                    <ShieldAlert className="h-4 w-4 text-goldWarm-600" /> Pending Requests & Missing Items
                  </h3>
                  {workspace.evidence_items.filter((e: any) => e.status === 'REQUESTED_FROM_CLIENT').length === 0 &&
                  workspace.case.missing_info_items.length === 0 ? (
                    <p className="text-xs text-charcoal-muted">No pending requests right now.</p>
                  ) : (
                    <div className="space-y-2.5 text-xs">
                      {workspace.evidence_items
                        .filter((e: any) => e.status === 'REQUESTED_FROM_CLIENT')
                        .map((ev: any) => (
                          <div key={ev.id} className="rounded-lg border border-goldWarm-100 bg-goldWarm-50 p-3">
                            <div className="font-bold text-indigoDeep">Lawyer Request: {ev.title}</div>
                            <p className="text-charcoal-muted mt-0.5">{ev.relevance_explanation}</p>
                            <Link
                              to={`/client/documents?caseId=${workspace.case.id}&category=${ev.evidence_category}`}
                              className="mt-2 inline-block font-bold text-tealMuted-700 underline"
                            >
                              Upload this document →
                            </Link>
                          </div>
                        ))}
                      {workspace.case.missing_info_items.map((gap: string, idx: number) => (
                        <div key={idx} className="rounded-lg bg-canvasWarm p-2.5 border border-indigoDeep-100/60 text-charcoal-muted">
                          • {gap}
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                <div className="saksham-card p-5 space-y-3">
                  <h3 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
                    <Clock className="h-4 w-4 text-tealMuted" /> Chronological Timeline
                  </h3>
                  <div className="space-y-3">
                    {workspace.timeline.map((ev: any) => (
                      <div key={ev.id} className="relative pl-4 border-l-2 border-tealMuted-100 text-xs">
                        <div className="font-bold text-tealMuted-700">{ev.event_date_display}</div>
                        <div className="font-bold text-indigoDeep">{ev.title}</div>
                        <div className="text-charcoal-muted mt-0.5">{ev.description}</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Communication History & Appointments */}
              <div className="saksham-card p-5 space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
                    <MessageSquare className="h-4 w-4 text-tealMuted" /> Case Communication & Updates
                  </h3>
                  {workspace.appointments.length > 0 && (
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-tealMuted-700">
                      <Calendar className="h-3.5 w-3.5" /> Next Call:{' '}
                      {new Date(workspace.appointments[0].scheduled_at).toLocaleDateString()}
                    </span>
                  )}
                </div>

                <div className="max-h-72 overflow-y-auto space-y-2.5 rounded-xl bg-canvasWarm p-4 border border-indigoDeep-100/70">
                  {workspace.messages.length === 0 ? (
                    <p className="text-sm text-charcoal-muted">No messages exchanged on this case yet.</p>
                  ) : (
                    workspace.messages.map((m: any) => (
                      <div key={m.id} className="rounded-lg bg-white p-3.5 shadow-sm border border-indigoDeep-100/70 text-sm">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="font-bold text-indigoDeep">{m.sender_name}</span>
                          <span className="text-xs font-semibold text-tealMuted-700">
                            {formatStatusLabel(m.message_type)}
                          </span>
                        </div>
                        <p className="mt-1.5 text-charcoal leading-relaxed">{m.content}</p>
                      </div>
                    ))
                  )}
                </div>

                <form onSubmit={handleSendMessage} className="flex gap-2">
                  <input
                    type="text"
                    value={messageText}
                    onChange={(e) => setMessageText(e.target.value)}
                    placeholder="Write a message or update for your case record / assigned lawyer..."
                    className="saksham-input"
                  />
                  <button type="submit" className="saksham-btn-primary shrink-0">
                    <Send className="h-4 w-4" /> Send
                  </button>
                </form>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
