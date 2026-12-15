import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  AlertCircle,
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  Clock,
  Download,
  FilePlus,
  FileText,
  FolderLock,
  MessageSquare,
  PenTool,
  Plus,
  Scale,
  Send,
  Sparkles,
} from 'lucide-react';
import { apiRequest, downloadPrivateDocument } from '../api/client';
import { DOMAIN_LABELS, EpistemicBadge, formatStatusLabel } from '../components/DesignSystem';

type WorkspaceTab =
  | 'overview_facts'
  | 'timeline_evidence'
  | 'research_issues'
  | 'drafting'
  | 'comms_tasks';

const VALID_TABS: WorkspaceTab[] = [
  'overview_facts',
  'timeline_evidence',
  'research_issues',
  'drafting',
  'comms_tasks',
];

export const LawyerCasesWorkspacePage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const selectedId = searchParams.get('caseId') || '';
  const requestedTab = searchParams.get('tab') as WorkspaceTab | null;

  const [cases, setCases] = useState<any[]>([]);
  const [ws, setWs] = useState<any>(null);
  const [tab, setTab] = useState<WorkspaceTab>(
    requestedTab && VALID_TABS.includes(requestedTab) ? requestedTab : 'overview_facts'
  );

  useEffect(() => {
    if (requestedTab && VALID_TABS.includes(requestedTab)) {
      setTab(requestedTab);
    }
  }, [requestedTab]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  // Sub-forms
  const [factLabel, setFactLabel] = useState('');
  const [factValue, setFactValue] = useState('');
  const [tlDate, setTlDate] = useState('');
  const [tlTitle, setTlTitle] = useState('');
  const [tlDesc, setTlDesc] = useState('');
  const [reqTitle, setReqTitle] = useState('');
  const [reqCat, setReqCat] = useState('DEATH_CERTIFICATE');
  const [reqExplain, setReqExplain] = useState('');
  const [refTitle, setRefTitle] = useState('');
  const [refCit, setRefCit] = useState('');
  const [refNote, setRefNote] = useState('');
  const [draftType, setDraftType] = useState('PARTITION_LEGAL_NOTICE');
  const [draftCustom, setDraftCustom] = useState('');
  const [draftOutput, setDraftOutput] = useState<any>(null);
  const [msgText, setMsgText] = useState('');
  const [taskTitle, setTaskTitle] = useState('');
  const [taskDue, setTaskDue] = useState('Within 5 days');

  const loadWorkspace = async () => {
    setLoading(true);
    try {
      const cRes = await apiRequest('/cases');
      const list = cRes.cases || [];
      setCases(list);
      const cid = selectedId || list[0]?.id;
      if (cid) {
        const detail = await apiRequest(`/cases/${cid}`);
        setWs(detail);
      } else {
        setWs(null);
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadWorkspace();
  }, [selectedId]);

  const handleAddFact = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ws) return;
    await apiRequest(`/cases/${ws.case.id}/facts`, {
      method: 'POST',
      body: JSON.stringify({ fact_label: factLabel, fact_value: factValue, fact_category: 'Advocate Investigation' }),
    });
    setFactLabel('');
    setFactValue('');
    setNotice('Advocate structured note added to case record.');
    loadWorkspace();
  };

  const handleToggleVerifyFact = async (factId: string) => {
    if (!ws) return;
    await apiRequest(`/cases/${ws.case.id}/facts/${factId}/verify`, { method: 'POST' });
    loadWorkspace();
  };

  const handleAddTimeline = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ws) return;
    await apiRequest(`/cases/${ws.case.id}/timeline`, {
      method: 'POST',
      body: JSON.stringify({ event_date_display: tlDate, title: tlTitle, description: tlDesc }),
    });
    setTlDate('');
    setTlTitle('');
    setTlDesc('');
    loadWorkspace();
  };

  const handleRequestClientItem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ws) return;
    await apiRequest(`/cases/${ws.case.id}/request-client-item`, {
      method: 'POST',
      body: JSON.stringify({
        request_type: 'DOCUMENT_REQUEST',
        title: reqTitle,
        evidence_category: reqCat,
        explanation_for_client: reqExplain,
      }),
    });
    setReqTitle('');
    setReqExplain('');
    setNotice('Document request dispatched to client dashboard and case messages.');
    loadWorkspace();
  };

  const handleAddReference = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ws) return;
    await apiRequest(`/cases/${ws.case.id}/research-references`, {
      method: 'POST',
      body: JSON.stringify({ title: refTitle, citation: refCit, lawyer_analysis_note: refNote }),
    });
    setRefTitle('');
    setRefCit('');
    setRefNote('');
    loadWorkspace();
  };

  const handleGenerateDraft = async () => {
    if (!ws) return;
    const res = await apiRequest('/cases/workspace/drafting', {
      method: 'POST',
      body: JSON.stringify({
        draft_type: draftType,
        case_id: ws.case.id,
        custom_instructions: draftCustom || undefined,
      }),
    });
    setDraftOutput(res);
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ws || !msgText.trim()) return;
    await apiRequest(`/cases/${ws.case.id}/messages`, {
      method: 'POST',
      body: JSON.stringify({ content: msgText }),
    });
    setMsgText('');
    loadWorkspace();
  };

  const handleAddTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ws || !taskTitle.trim()) return;
    await apiRequest('/cases/workspace/tasks', {
      method: 'POST',
      body: JSON.stringify({ case_id: ws.case.id, title: taskTitle, due_date_display: taskDue, priority: 'HIGH' }),
    });
    setTaskTitle('');
    loadWorkspace();
  };

  if (loading) {
    return <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading case workspace...</div>;
  }

  const lawyerBrief = ws?.dual_explanation?.lawyer_explanation;

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <span className="saksham-eyebrow">Professional Investigation & Case Management</span>
          <h1 className="saksham-page-title">Advocate Case Workspace</h1>
        </div>

        {cases.length > 0 && (
          <div className="sm:w-96">
            <label htmlFor="lawyer-case-selector" className="saksham-label">
              Active Consented Matter
            </label>
            <select
              id="lawyer-case-selector"
              value={ws?.case?.id || ''}
              onChange={(e) => setSearchParams({ caseId: e.target.value })}
              className="saksham-input font-semibold"
            >
              {cases.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.case_number} — {c.title}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800 flex items-center gap-2.5">
          <AlertCircle className="h-4 w-4 shrink-0" /> {error}
        </div>
      )}
      {notice && (
        <div role="status" className="rounded-xl border border-tealMuted-100 bg-tealMuted-50 p-3.5 text-sm font-medium text-tealMuted-700 flex items-center gap-2.5">
          <CheckCircle2 className="h-4 w-4 shrink-0" /> {notice}
        </div>
      )}

      {!ws ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">
          No consented client cases assigned yet. Check Consultation Requests to accept incoming client requests.
        </div>
      ) : (
        <>
          {/* Case Header Banner */}
          <div className="saksham-card p-5 space-y-3 border-l-4 border-l-indigoDeep">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div className="text-xs font-extrabold text-tealMuted-700">
                  {ws.case.case_number} · Client: {ws.case.client_name} · Jurisdiction: {ws.case.district},{' '}
                  {ws.case.state_jurisdiction}
                </div>
                <h2 className="text-lg font-extrabold text-indigoDeep mt-0.5">{ws.case.title}</h2>
              </div>
              <div className="flex items-center gap-2 text-xs font-bold">
                <span className="rounded bg-indigoDeep-50 px-2.5 py-1 text-indigoDeep">
                  {DOMAIN_LABELS[ws.case.domain_category] || ws.case.domain_category}
                </span>
                <span className="rounded bg-tealMuted-50 px-2.5 py-1 text-tealMuted-700">
                  Consented Docs: {ws.case.accessible_documents_count} / {ws.case.total_case_documents_count}
                </span>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-charcoal">{ws.case.summary}</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs bg-canvasWarm rounded-lg p-3 border border-indigoDeep-100/60">
              <div>
                <strong>Personal Law Framework:</strong>{' '}
                {ws.case.personal_law_context || 'Unverified — confirm at conference'}
              </div>
              <div>
                <strong>Property / Asset Classification:</strong>{' '}
                {ws.case.property_type_context || 'Unverified — inspect parent deeds'}
              </div>
            </div>
          </div>

          {/* 11-Section Workspace Organised into 5 Focused High-Density Tabs */}
          <div
            role="tablist"
            aria-label="Case workspace sections"
            className="flex flex-wrap gap-2 border-b border-indigoDeep-100 pb-3"
          >
            {[
              { id: 'overview_facts', label: '1. Overview & Facts' },
              { id: 'timeline_evidence', label: '2. Timeline & Evidence' },
              { id: 'research_issues', label: '3. Authorities & Research' },
              { id: 'drafting', label: '4. Drafting Workspace' },
              { id: 'comms_tasks', label: '5. Communication & Tasks' },
            ].map((tb) => (
              <button
                key={tb.id}
                type="button"
                role="tab"
                aria-selected={tab === tb.id}
                onClick={() => setTab(tb.id as WorkspaceTab)}
                className={`rounded-lg px-3.5 py-2 text-xs sm:text-[13px] font-bold transition-colors ${
                  tab === tb.id
                    ? 'bg-indigoDeep text-white shadow-sm'
                    : 'bg-white border border-indigoDeep-100 text-charcoal-muted hover:text-indigoDeep hover:bg-indigoDeep-50/60'
                }`}
              >
                {tb.label}
              </button>
            ))}
          </div>

          {/* TAB 1: Structured Facts, Missing-Information Indicators & Request Document from Client */}
          {tab === 'overview_facts' && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div className="lg:col-span-7 space-y-5">
                <div className="saksham-card p-5 space-y-3.5">
                  <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep">
                    Structured Case Facts & Provenance Verification
                  </h3>
                  <div className="space-y-3">
                    {ws.facts.map((f: any) => (
                      <div key={f.id} className="rounded-xl border border-indigoDeep-100/80 bg-canvasWarm p-4 text-sm space-y-2">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-2">
                            <EpistemicBadge sourceType={f.source_type} />
                            <span className="font-extrabold text-indigoDeep">{f.fact_label}</span>
                          </div>
                          <button
                            type="button"
                            onClick={() => handleToggleVerifyFact(f.id)}
                            className={`rounded-md px-2.5 py-1 text-xs font-bold border transition-colors ${
                              f.verified_by_lawyer
                                ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
                                : 'bg-white border-indigoDeep-100 text-charcoal-muted hover:text-indigoDeep'
                            }`}
                          >
                            {f.verified_by_lawyer ? '✓ Verified by Counsel' : 'Mark Verified'}
                          </button>
                        </div>
                        <p className="text-[13px] sm:text-sm text-charcoal leading-relaxed">{f.fact_value}</p>
                      </div>
                    ))}
                  </div>

                  <form onSubmit={handleAddFact} className="pt-4 border-t border-indigoDeep-100 space-y-3">
                    <div className="text-xs font-bold uppercase tracking-wide text-indigoDeep">
                      Add Advocate Structured Fact / Investigation Note
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                      <input
                        type="text"
                        required
                        aria-label="Fact heading"
                        value={factLabel}
                        onChange={(e) => setFactLabel(e.target.value)}
                        placeholder="Fact heading *"
                        className="saksham-input"
                      />
                      <input
                        type="text"
                        required
                        aria-label="Structured observation"
                        value={factValue}
                        onChange={(e) => setFactValue(e.target.value)}
                        placeholder="Structured observation *"
                        className="saksham-input sm:col-span-2"
                      />
                    </div>
                    <button type="submit" className="saksham-btn-secondary text-xs sm:text-sm py-2 px-3.5">
                      <Plus className="h-4 w-4" /> Add Advocate Note
                    </button>
                  </form>
                </div>
              </div>

              <div className="lg:col-span-5 space-y-5">
                {/* Missing Information Indicators */}
                <div className="saksham-card p-5 space-y-3 border-l-4 border-l-goldWarm">
                  <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                    <AlertTriangle className="h-4 w-4 text-goldWarm-600" /> Missing-Information & Evidentiary Gaps
                  </h3>
                  <ul className="space-y-1.5 text-xs text-charcoal">
                    {(lawyerBrief?.missing_information_and_evidentiary_gaps || []).map((gap: string, idx: number) => (
                      <li key={idx} className="rounded-lg bg-goldWarm-50/70 p-2.5 border border-goldWarm-100">
                        • {gap}
                      </li>
                    ))}
                  </ul>
                  {ws.case.total_case_documents_count > ws.case.accessible_documents_count && (
                    <div className="rounded-lg bg-indigoDeep-50 p-2.5 text-[11px] text-indigoDeep font-medium">
                      <FolderLock className="inline h-3.5 w-3.5 mr-1" />
                      Client holds {ws.case.total_case_documents_count - ws.case.accessible_documents_count} additional
                      private document(s) in her vault not yet shared with you.
                    </div>
                  )}
                </div>

                {/* Request Document / Information from Client */}
                <form onSubmit={handleRequestClientItem} className="saksham-card p-5 space-y-3">
                  <h3 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
                    <FilePlus className="h-4 w-4 text-tealMuted" /> Request Document or Information from Client
                  </h3>
                  <div>
                    <label className="saksham-label">Requested Document / Fact Title</label>
                    <input
                      type="text"
                      required
                      value={reqTitle}
                      onChange={(e) => setReqTitle(e.target.value)}
                      placeholder="e.g., Certified Encumbrance Certificate (2004–2026)"
                      className="saksham-input text-xs"
                    />
                  </div>
                  <div>
                    <label className="saksham-label">Evidence Category</label>
                    <select value={reqCat} onChange={(e) => setReqCat(e.target.value)} className="saksham-input text-xs">
                      <option value="PROPERTY_DOCUMENT">Property Document (RTC/Khata/EC)</option>
                      <option value="SALE_DEED">Sale / Partition Deed</option>
                      <option value="DEATH_CERTIFICATE">Death Certificate</option>
                      <option value="IDENTITY_FAMILY">Genealogical Tree / Family Proof</option>
                      <option value="WILL">Will</option>
                      <option value="FINANCIAL_RECORD">Financial / Stridhan Proof</option>
                    </select>
                  </div>
                  <div>
                    <label className="saksham-label">Plain-Language Explanation for Client</label>
                    <textarea
                      rows={2}
                      required
                      value={reqExplain}
                      onChange={(e) => setReqExplain(e.target.value)}
                      placeholder="Explain kindly why this document is needed..."
                      className="saksham-input text-xs"
                    />
                  </div>
                  <button type="submit" className="saksham-btn-teal text-xs w-full">
                    Send Request to Client Dashboard
                  </button>
                </form>
              </div>
            </div>
          )}

          {/* TAB 2: Chronological Timeline, Consented Evidence Inventory & Extracted Entities */}
          {tab === 'timeline_evidence' && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div className="lg:col-span-5 saksham-card p-5 space-y-4">
                <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                  <Clock className="h-4 w-4 text-tealMuted" /> Chronological Case Timeline
                </h3>
                <div className="space-y-3">
                  {ws.timeline.map((ev: any) => (
                    <div key={ev.id} className="pl-3.5 border-l-2 border-tealMuted text-xs space-y-0.5">
                      <div className="font-extrabold text-tealMuted-700">{ev.event_date_display}</div>
                      <div className="font-bold text-indigoDeep">{ev.title}</div>
                      <p className="text-charcoal-muted">{ev.description}</p>
                    </div>
                  ))}
                </div>

                <form onSubmit={handleAddTimeline} className="pt-3 border-t border-indigoDeep-100 space-y-2">
                  <div className="text-xs font-bold text-indigoDeep">Add Chronological Event</div>
                  <input
                    type="text"
                    required
                    value={tlDate}
                    onChange={(e) => setTlDate(e.target.value)}
                    placeholder="Date (e.g., 12 Aug 2010)"
                    className="saksham-input text-xs"
                  />
                  <input
                    type="text"
                    required
                    value={tlTitle}
                    onChange={(e) => setTlTitle(e.target.value)}
                    placeholder="Event title"
                    className="saksham-input text-xs"
                  />
                  <input
                    type="text"
                    required
                    value={tlDesc}
                    onChange={(e) => setTlDesc(e.target.value)}
                    placeholder="Legal relevance..."
                    className="saksham-input text-xs"
                  />
                  <button type="submit" className="saksham-btn-secondary text-xs py-1.5 px-3">
                    + Add Event
                  </button>
                </form>
              </div>

              <div className="lg:col-span-7 space-y-5">
                <div className="saksham-card p-5 space-y-4">
                  <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                    <FileText className="h-4 w-4 text-tealMuted" /> Consented Evidence & Extracted Document Intelligence
                  </h3>
                  {ws.documents.length === 0 ? (
                    <p className="text-xs text-charcoal-muted">No documents currently shared with you on this case.</p>
                  ) : (
                    ws.documents.map((doc: any) => (
                      <div key={doc.id} className="rounded-xl border border-indigoDeep-100 bg-canvasWarm p-4 space-y-3 text-xs">
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <div className="font-extrabold text-indigoDeep text-sm">{doc.original_filename}</div>
                            <div className="text-charcoal-muted mt-0.5">{doc.extraction_notice}</div>
                          </div>
                          <button
                            onClick={() =>
                              downloadPrivateDocument(doc.id, doc.original_filename).catch((err: any) =>
                                setError(err.message || 'Unable to download document.')
                              )
                            }
                            className="saksham-btn-teal text-xs py-1.5 px-3 shrink-0"
                          >
                            <Download className="h-3.5 w-3.5" /> Download
                          </button>
                        </div>

                        {doc.extracted_entities?.length > 0 && (
                          <div>
                            <div className="font-bold text-indigoDeep mb-1">
                              Extracted Legal Entities (OpenNyAI-Compatible Schema · Unverified):
                            </div>
                            <div className="flex flex-wrap gap-1.5">
                              {doc.extracted_entities.map((e: any) => (
                                <span
                                  key={e.id}
                                  className="rounded bg-white border border-indigoDeep-100 px-2 py-0.5 text-[11px]"
                                >
                                  <span className="text-tealMuted-700 font-bold">{e.entity_type}:</span> {e.entity_value}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {doc.extracted_text_preview && (
                          <pre className="whitespace-pre-wrap rounded-lg bg-indigoDeep-900 text-indigoDeep-50 p-3 font-mono text-[11px] max-h-40 overflow-y-auto">
                            {doc.extracted_text_preview}
                          </pre>
                        )}
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: Lawyer Dual-Explanation Brief, Potential Issues, Statutory Authorities & Research Notes */}
          {tab === 'research_issues' && (
            <div className="space-y-5">
              <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-2.5 text-xs font-semibold text-amber-900">
                {lawyerBrief?.professional_verification_banner}
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-7 saksham-card p-5 space-y-4">
                  <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                    <Sparkles className="h-4 w-4 text-tealMuted" /> RAG-Retrieved Statutory Provisions & Precedents
                  </h3>

                  <div className="space-y-2">
                    <div className="text-xs font-bold text-charcoal-muted">Identified Potential Legal Issues:</div>
                    {(lawyerBrief?.potential_legal_issues || []).map((iss: string, idx: number) => (
                      <div key={idx} className="rounded-lg bg-lavenderSoft-100 px-3 py-2 text-xs font-semibold text-indigoDeep">
                        • {iss}
                      </div>
                    ))}
                  </div>

                  <div className="space-y-3 pt-2">
                    {(lawyerBrief?.statutory_and_judicial_authorities || []).map((auth: any) => (
                      <div key={auth.provision_id} className="rounded-xl border border-indigoDeep-100 bg-canvasWarm p-4 text-xs space-y-1.5">
                        <div className="flex items-center justify-between">
                          <span className="font-extrabold text-tealMuted-700">{auth.citation}</span>
                          <span className="rounded bg-indigoDeep-50 px-2 py-0.5 text-[10px] font-bold text-indigoDeep">
                            {auth.authority_tier}
                          </span>
                        </div>
                        <div className="font-bold text-indigoDeep text-sm">{auth.heading}</div>
                        <p className="text-charcoal leading-relaxed">{auth.legal_principle}</p>
                        {auth.karnataka_note && (
                          <p className="text-tealMuted-700 font-medium">Karnataka Note: {auth.karnataka_note}</p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>

                <div className="lg:col-span-5 saksham-card p-5 space-y-4">
                  <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                    <BookOpen className="h-4 w-4 text-tealMuted" /> Advocate Verified Research Notes
                  </h3>

                  <div className="space-y-2.5">
                    {ws.research_references.map((rr: any) => (
                      <div key={rr.id} className="rounded-lg border border-indigoDeep-100 bg-canvasWarm p-3 text-xs space-y-1">
                        <div className="font-bold text-indigoDeep">{rr.title}</div>
                        <div className="font-semibold text-tealMuted-700">{rr.citation}</div>
                        <p className="text-charcoal-muted">{rr.lawyer_analysis_note}</p>
                      </div>
                    ))}
                  </div>

                  <form onSubmit={handleAddReference} className="pt-3 border-t border-indigoDeep-100 space-y-2.5">
                    <div className="text-xs font-bold text-indigoDeep">Pin Statutory / Precedent Note to Case</div>
                    <input
                      type="text"
                      required
                      value={refTitle}
                      onChange={(e) => setRefTitle(e.target.value)}
                      placeholder="Authority heading"
                      className="saksham-input text-xs"
                    />
                    <input
                      type="text"
                      required
                      value={refCit}
                      onChange={(e) => setRefCit(e.target.value)}
                      placeholder="Citation (e.g., (2020) 9 SCC 1 / Sec 6 HSA)"
                      className="saksham-input text-xs"
                    />
                    <textarea
                      rows={2}
                      required
                      value={refNote}
                      onChange={(e) => setRefNote(e.target.value)}
                      placeholder="Application to client's facts..."
                      className="saksham-input text-xs"
                    />
                    <button type="submit" className="saksham-btn-primary text-xs">
                      Save Research Reference
                    </button>
                  </form>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: Case-Grounded Drafting Workspace */}
          {tab === 'drafting' && (
            <div className="saksham-card p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 className="text-base font-extrabold text-indigoDeep flex items-center gap-2">
                    <PenTool className="h-4 w-4 text-tealMuted" /> Case-Grounded Legal Drafting Studio
                  </h3>
                  <p className="text-xs text-charcoal-muted">
                    Populates structured case facts into working outlines requiring advocate verification before use.
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
                <div>
                  <label className="saksham-label">Select Pleading / Notice Template</label>
                  <select
                    value={draftType}
                    onChange={(e) => setDraftType(e.target.value)}
                    className="saksham-input text-xs"
                  >
                    <option value="PARTITION_LEGAL_NOTICE">
                      Partition & Separate Possession Legal Notice
                    </option>
                    <option value="REVENUE_MUTATION_OBJECTION">
                      Karnataka Land Revenue Act Sec 129 Mutation Objection
                    </option>
                    <option value="PWDVA_RESIDENCE_STRIDHAN_OUTLINE">
                      PWDVA Sec 12/17/19 Residence & Stridhan Application Outline
                    </option>
                  </select>
                </div>
                <div>
                  <label className="saksham-label">Advocate Custom Clauses (Optional)</label>
                  <input
                    type="text"
                    value={draftCustom}
                    onChange={(e) => setDraftCustom(e.target.value)}
                    placeholder="e.g., Include mesne profits demand from Feb 2025..."
                    className="saksham-input text-xs"
                  />
                </div>
                <button type="button" onClick={handleGenerateDraft} className="saksham-btn-primary text-xs">
                  <Sparkles className="h-4 w-4" /> Generate Working Draft
                </button>
              </div>

              {draftOutput && (
                <div className="space-y-3 pt-2">
                  <div className="rounded-lg border border-amber-300 bg-amber-50 px-3.5 py-2 text-xs font-semibold text-amber-900">
                    {draftOutput.mandatory_warning}
                  </div>
                  <textarea
                    rows={16}
                    value={draftOutput.content}
                    onChange={(e) => setDraftOutput({ ...draftOutput, content: e.target.value })}
                    className="w-full rounded-xl border border-indigoDeep-100 bg-canvasWarm p-4 font-mono text-xs text-charcoal"
                  />
                </div>
              )}
            </div>
          )}

          {/* TAB 5: Client Communication & Case Tasks */}
          {tab === 'comms_tasks' && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div className="lg:col-span-7 saksham-card p-5 space-y-4">
                <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                  <MessageSquare className="h-4 w-4 text-tealMuted" /> Client Communication Thread
                </h3>
                <div className="max-h-72 overflow-y-auto space-y-2.5 rounded-xl bg-canvasWarm p-4 border border-indigoDeep-100/70">
                  {ws.messages.length === 0 ? (
                    <p className="text-sm text-charcoal-muted">No messages exchanged on this case yet.</p>
                  ) : (
                    ws.messages.map((m: any) => (
                      <div key={m.id} className="rounded-lg bg-white p-3.5 border border-indigoDeep-100/70 text-sm">
                        <div className="flex flex-wrap justify-between gap-2 font-bold text-indigoDeep">
                          <span>{m.sender_name}</span>
                          <span className="text-xs font-semibold text-tealMuted-700">{formatStatusLabel(m.message_type)}</span>
                        </div>
                        <p className="mt-1.5 text-charcoal leading-relaxed">{m.content}</p>
                      </div>
                    ))
                  )}
                </div>
                <form onSubmit={handleSendMessage} className="flex gap-2">
                  <input
                    type="text"
                    aria-label="Message to client"
                    value={msgText}
                    onChange={(e) => setMsgText(e.target.value)}
                    placeholder="Send clear, jargon-free update to client..."
                    className="saksham-input"
                  />
                  <button type="submit" className="saksham-btn-primary shrink-0">
                    <Send className="h-4 w-4" /> Send
                  </button>
                </form>
              </div>

              <div className="lg:col-span-5 saksham-card p-5 space-y-4">
                <h3 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep flex items-center gap-2">
                  <Scale className="h-4 w-4 text-tealMuted" /> Case Tasks & Deadlines
                </h3>
                <div className="space-y-2">
                  {ws.tasks.map((tk: any) => (
                    <div key={tk.id} className="rounded-lg border border-indigoDeep-100 bg-canvasWarm p-3 text-xs">
                      <div className="font-bold text-indigoDeep">{tk.title}</div>
                      <div className="text-charcoal-muted mt-0.5">
                        Status: {tk.status} · Due: {tk.due_date_display || 'TBD'}
                      </div>
                    </div>
                  ))}
                </div>
                <form onSubmit={handleAddTask} className="space-y-2 pt-2 border-t border-indigoDeep-100">
                  <input
                    type="text"
                    required
                    value={taskTitle}
                    onChange={(e) => setTaskTitle(e.target.value)}
                    placeholder="New task or limitation check..."
                    className="saksham-input text-xs"
                  />
                  <input
                    type="text"
                    value={taskDue}
                    onChange={(e) => setTaskDue(e.target.value)}
                    placeholder="Due date label..."
                    className="saksham-input text-xs"
                  />
                  <button type="submit" className="saksham-btn-secondary text-xs w-full">
                    + Add Case Task
                  </button>
                </form>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};
