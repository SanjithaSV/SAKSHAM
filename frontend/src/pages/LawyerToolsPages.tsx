import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Calendar,
  CheckCircle2,
  CheckSquare,
  Download,
  FileSearch,
  FolderLock,
  MessageSquare,
  PenTool,
  Plus,
  Save,
  Search,
  Sparkles,
  UserCheck,
  XCircle,
} from 'lucide-react';
import { apiRequest, downloadPrivateDocument } from '../api/client';
import { DOMAIN_LABELS, VerificationBadge, formatStatusLabel } from '../components/DesignSystem';
import { useAuth } from '../context/AuthContext';

/* ============================================================================
 * 1. CONSULTATION REQUESTS PAGE
 * ========================================================================== */
export const LawyerConsultationsPage: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [feedback, setFeedback] = useState('');

  const load = () => {
    apiRequest('/lawyers/consultations').then((res) => setItems(res.consultations || []));
  };

  useEffect(() => {
    load();
  }, []);

  const respond = async (id: string, decision: 'ACCEPTED' | 'DECLINED') => {
    const note =
      notes[id] ||
      (decision === 'ACCEPTED'
        ? 'Accepted. I will review your shared documents and coordinate our consultation.'
        : 'Unable to take up representation at this time due to schedule/conflict.');
    await apiRequest(`/lawyers/consultations/${id}/respond`, {
      method: 'POST',
      body: JSON.stringify({ decision, response_note: note }),
    });
    setFeedback(`Consultation request ${decision.toLowerCase()}.`);
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Client Intake Review</span>
        <h1 className="saksham-page-title">Consultation Requests</h1>
        <p className="saksham-page-subtitle">
          Review incoming client consultation requests, inspect shared document counts, and accept or decline with a note.
        </p>
      </div>

      {feedback && (
        <div role="status" className="rounded-xl bg-tealMuted-50 border border-tealMuted-100 p-3.5 text-sm font-medium text-tealMuted-700">
          {feedback}
        </div>
      )}

      {items.length === 0 ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">No consultation requests yet.</div>
      ) : (
        <div className="space-y-4">
          {items.map((r) => (
            <div key={r.id} className="saksham-card p-6 space-y-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="text-xs font-extrabold text-tealMuted-700">{r.case_number}</span>
                  <h2 className="text-base sm:text-lg font-extrabold text-indigoDeep">{r.case_title}</h2>
                </div>
                <span className="rounded-md bg-indigoDeep-50 px-2.5 py-1 text-xs font-bold text-indigoDeep">
                  {formatStatusLabel(r.status)} · {formatStatusLabel(r.preferred_mode)}
                </span>
              </div>

              <div className="text-xs sm:text-[13px] text-charcoal-muted">
                Client: <strong className="text-indigoDeep">{r.client_name}</strong> · District: {r.case_district} ·
                Consented Documents Shared: <strong className="text-indigoDeep">{r.shared_document_ids?.length || 0}</strong>
              </div>
              <p className="rounded-xl bg-canvasWarm p-3.5 text-sm text-charcoal border border-indigoDeep-100/70 leading-relaxed">
                "{r.client_message}"
              </p>

              {r.status === 'PENDING' ? (
                <div className="space-y-3 pt-1">
                  <input
                    type="text"
                    aria-label={`Optional response note for ${r.client_name}`}
                    value={notes[r.id] || ''}
                    onChange={(e) => setNotes({ ...notes, [r.id]: e.target.value })}
                    placeholder="Optional response note to client..."
                    className="saksham-input"
                  />
                  <div className="flex flex-wrap gap-2.5">
                    <button onClick={() => respond(r.id, 'ACCEPTED')} className="saksham-btn-teal text-xs sm:text-sm">
                      <UserCheck className="h-4 w-4" /> Accept & Open Workspace
                    </button>
                    <button
                      onClick={() => respond(r.id, 'DECLINED')}
                      className="rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-red-700 hover:bg-red-100 inline-flex items-center gap-1.5 transition-colors"
                    >
                      <XCircle className="h-4 w-4" /> Decline (Revokes Temp Access)
                    </button>
                  </div>
                </div>
              ) : (
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs sm:text-[13px] text-charcoal-muted pt-1">
                  <span>Response: {r.lawyer_response_note}</span>
                  {r.status === 'ACCEPTED' && (
                    <Link to={`/lawyer/cases?caseId=${r.case_id}`} className="font-bold text-tealMuted-700 underline">
                      Open Case Workspace →
                    </Link>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

/* ============================================================================
 * 2. EVIDENCE REPOSITORY PAGE (CONSENTED DOCUMENTS ONLY)
 * ========================================================================== */
export const LawyerEvidenceRepositoryPage: React.FC = () => {
  const [docs, setDocs] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const [error, setError] = useState('');

  const load = () => {
    const qs = q.trim() ? `?q=${encodeURIComponent(q.trim())}` : '';
    apiRequest(`/documents${qs}`).then((res) => setDocs(res.documents || []));
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Client-Authorised Evidence Index</span>
        <h1 className="saksham-page-title">Evidence Repository</h1>
        <p className="saksham-page-subtitle">
          Displays strictly the documents for which clients have granted active read consent. Automated entity extraction
          is marked unverified until counsel review.
        </p>
      </div>

      <div className="flex flex-col sm:flex-row gap-2.5">
        <input
          type="text"
          aria-label="Search consented evidence"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && load()}
          placeholder="Search across consented evidence text, survey numbers, filenames..."
          className="saksham-input flex-1"
        />
        <button onClick={load} className="saksham-btn-primary shrink-0">
          <Search className="h-4 w-4" /> Search
        </button>
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800">
          {error}
        </div>
      )}

      {docs.length === 0 ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">
          <FolderLock className="h-7 w-7 text-tealMuted mx-auto mb-2" />
          No client-consented documents match this query.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {docs.map((d) => (
            <div key={d.id} className="saksham-card p-5 space-y-3 text-sm">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <span className="rounded bg-indigoDeep-50 px-2.5 py-0.5 text-xs font-bold text-indigoDeep">
                    {formatStatusLabel(d.category)}
                  </span>
                  <h2 className="text-base font-extrabold text-indigoDeep mt-1.5 break-all">{d.original_filename}</h2>
                </div>
                <button
                  onClick={() =>
                    downloadPrivateDocument(d.id, d.original_filename).catch((err: any) =>
                      setError(err.message || 'Unable to download document.')
                    )
                  }
                  className="saksham-btn-teal py-2 px-3 text-xs shrink-0"
                >
                  <Download className="h-3.5 w-3.5" /> Download
                </button>
              </div>
              <p className="text-[13px] text-charcoal-muted leading-relaxed">{d.metadata?.extraction_summary || d.extraction_notice}</p>
              <div className="flex flex-wrap gap-1.5">
                {(d.extracted_entities || []).map((e: any) => (
                  <span key={e.id} className="rounded bg-canvasWarm border border-indigoDeep-100 px-2 py-0.5 text-xs">
                    <strong className="text-indigoDeep">{formatStatusLabel(e.entity_type)}:</strong> {e.entity_value}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

/* ============================================================================
 * 3. LAWYER LEGAL RESEARCH PAGE (HYBRID STATUTORY + PRECEDENT RAG)
 * ========================================================================== */
export const LawyerResearchPage: React.FC = () => {
  const [query, setQuery] = useState('Section 6 Hindu Succession Act married daughter Karnataka partition');
  const [domain, setDomain] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const runResearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setLoading(true);
    try {
      const res = await apiRequest('/knowledge/rag/query', {
        method: 'POST',
        body: JSON.stringify({
          query,
          domain_category: domain || null,
          audience: 'LAWYER',
        }),
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runResearch();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Hybrid Semantic & Statutory-Section RAG</span>
        <h1 className="saksham-page-title">Legal Research Assistant</h1>
        <p className="saksham-page-subtitle">
          Retrieves statutory provisions, Supreme Court ratios, personal-law scope, and Karnataka procedural notes with
          explicit authority tiers.
        </p>
      </div>

      <form onSubmit={runResearch} className="saksham-card p-5 grid grid-cols-1 sm:grid-cols-12 gap-3 items-end">
        <div className="sm:col-span-7">
          <label htmlFor="lawyer-research-query" className="saksham-label">
            Legal Query or Statutory Reference
          </label>
          <input
            id="lawyer-research-query"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search statutory sections, Supreme Court holdings, personal law scope..."
            className="saksham-input"
          />
        </div>
        <div className="sm:col-span-3">
          <label htmlFor="lawyer-research-domain" className="saksham-label">
            Domain Filter
          </label>
          <select id="lawyer-research-domain" value={domain} onChange={(e) => setDomain(e.target.value)} className="saksham-input">
            <option value="">All Domains</option>
            {Object.entries(DOMAIN_LABELS).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </div>
        <button type="submit" disabled={loading} className="saksham-btn-primary sm:col-span-2">
          <FileSearch className="h-4 w-4" /> {loading ? 'Searching...' : 'Retrieve'}
        </button>
      </form>

      {result && (
        <div className="space-y-5">
          <div className="saksham-card p-6 border-l-4 border-l-indigoDeep space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-extrabold text-indigoDeep uppercase tracking-wider">
                Advocate-Audience RAG Synthesis
              </span>
              <span className="rounded bg-lavenderSoft px-2.5 py-1 font-bold text-indigoDeep">
                {result.mode_banner}
              </span>
            </div>
            <div className="whitespace-pre-line text-sm sm:text-[15px] text-charcoal leading-7 max-w-4xl">
              {result.answer_markdown}
            </div>
          </div>

          <div className="space-y-3.5">
            <h2 className="text-sm font-extrabold uppercase tracking-wider text-indigoDeep">
              Underlying Retrieved Statutory & Judicial Authorities ({result.retrieved_sources?.length || 0})
            </h2>
            {(result.retrieved_sources || []).map((src: any) => (
              <div key={src.provision_id} className="saksham-card p-5 space-y-2.5 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-extrabold text-tealMuted-700">{src.section_or_citation}</span>
                  <span className="rounded bg-indigoDeep-50 px-2.5 py-0.5 text-xs font-bold text-indigoDeep">
                    {formatStatusLabel(src.source.authority_tier)} · Relevance: {src.relevance_score}
                  </span>
                </div>
                <div className="font-bold text-indigoDeep text-base">{src.heading}</div>
                <p className="text-charcoal leading-relaxed">{src.legal_text_or_principle}</p>
                <div className="text-xs sm:text-[13px] text-charcoal-muted">
                  <strong className="text-indigoDeep">Personal Law Scope:</strong> {src.personal_law_applicability}
                </div>
                {src.karnataka_implementation_note && (
                  <div className="rounded-lg bg-tealMuted-50/75 p-3 text-xs sm:text-[13px] text-tealMuted-700 font-medium leading-relaxed">
                    <strong>Karnataka Note:</strong> {src.karnataka_implementation_note}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

/* ============================================================================
 * 4. STANDALONE & CASE-LINKED DRAFTING ASSISTANT PAGE
 * ========================================================================== */
export const LawyerDraftingPage: React.FC = () => {
  const [cases, setCases] = useState<any[]>([]);
  const [caseId, setCaseId] = useState('');
  const [draftType, setDraftType] = useState('PARTITION_LEGAL_NOTICE');
  const [instructions, setInstructions] = useState('');
  const [draft, setDraft] = useState<any>(null);

  useEffect(() => {
    apiRequest('/cases').then((r) => {
      const list = r.cases || [];
      setCases(list);
      if (list[0]) setCaseId(list[0].id);
    });
  }, []);

  const generate = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest('/cases/workspace/drafting', {
      method: 'POST',
      body: JSON.stringify({
        draft_type: draftType,
        case_id: caseId || null,
        custom_instructions: instructions || null,
      }),
    });
    setDraft(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Advocate Verification Mandatory</span>
        <h1 className="saksham-page-title">Legal Drafting Assistant</h1>
        <p className="saksham-page-subtitle">
          Generate case-grounded working outlines for notices, mutation objections, and applications requiring professional review.
        </p>
      </div>

      <form onSubmit={generate} className="saksham-card p-5 grid grid-cols-1 md:grid-cols-12 gap-3.5 items-end">
        <div className="md:col-span-4">
          <label className="saksham-label">Ground in Consented Case</label>
          <select value={caseId} onChange={(e) => setCaseId(e.target.value)} className="saksham-input">
            <option value="">Blank Statutory Template (No Case)</option>
            {cases.map((c) => (
              <option key={c.id} value={c.id}>
                {c.case_number} — {c.title}
              </option>
            ))}
          </select>
        </div>
        <div className="md:col-span-4">
          <label className="saksham-label">Instrument / Pleading Type</label>
          <select value={draftType} onChange={(e) => setDraftType(e.target.value)} className="saksham-input">
            <option value="PARTITION_LEGAL_NOTICE">Partition & Separate Possession Legal Notice</option>
            <option value="REVENUE_MUTATION_OBJECTION">KLR Act Sec 129 Revenue Mutation Objection</option>
            <option value="PWDVA_RESIDENCE_STRIDHAN_OUTLINE">PWDVA Sec 12/17/19 Residence & Stridhan Outline</option>
          </select>
        </div>
        <div className="md:col-span-4">
          <label className="saksham-label">Custom Clauses (Optional)</label>
          <div className="flex gap-2">
            <input
              type="text"
              value={instructions}
              onChange={(e) => setInstructions(e.target.value)}
              placeholder="Specific instructions..."
              className="saksham-input"
            />
            <button type="submit" className="saksham-btn-primary shrink-0">
              <PenTool className="h-4 w-4" /> Draft
            </button>
          </div>
        </div>
      </form>

      {draft && (
        <div className="saksham-card p-6 space-y-3.5">
          <div className="rounded-lg border border-amber-300 bg-amber-50 px-4 py-2.5 text-xs sm:text-[13px] font-semibold text-amber-900 leading-relaxed">
            {draft.mandatory_warning}
          </div>
          <textarea
            rows={18}
            aria-label="Generated legal draft text"
            value={draft.content}
            onChange={(e) => setDraft({ ...draft, content: e.target.value })}
            className="w-full rounded-xl border border-indigoDeep-100 bg-canvasWarm p-4 font-mono text-xs sm:text-[13px] leading-relaxed text-charcoal"
          />
        </div>
      )}
    </div>
  );
};

/* ============================================================================
 * 5. CLIENT COMMUNICATION HUB
 * ========================================================================== */
export const LawyerCommunicationPage: React.FC = () => {
  const [cases, setCases] = useState<any[]>([]);

  useEffect(() => {
    apiRequest('/cases').then((r) => setCases(r.cases || []));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Case Messaging</span>
        <h1 className="saksham-page-title">Client Communication</h1>
        <p className="saksham-page-subtitle">
          Open a consented client matter directly on its communication and task thread.
        </p>
      </div>
      {cases.length === 0 ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">No active client threads.</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {cases.map((c) => (
            <div key={c.id} className="saksham-card p-5 flex items-center justify-between gap-4">
              <div className="min-w-0">
                <div className="text-xs font-bold text-tealMuted-700">{c.case_number}</div>
                <div className="text-base font-extrabold text-indigoDeep mt-0.5 truncate">{c.title}</div>
                <div className="text-xs sm:text-[13px] text-charcoal-muted mt-1">Client: {c.client_name}</div>
              </div>
              <Link
                to={`/lawyer/cases?caseId=${c.id}&tab=comms_tasks`}
                className="saksham-btn-primary text-xs sm:text-sm shrink-0"
              >
                <MessageSquare className="h-4 w-4" /> Open Thread
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

/* ============================================================================
 * 6. APPOINTMENTS PAGE
 * ========================================================================== */
export const LawyerAppointmentsPage: React.FC = () => {
  const [dash, setDash] = useState<any>(null);
  const [cases, setCases] = useState<any[]>([]);
  const [caseId, setCaseId] = useState('');
  const [title, setTitle] = useState('Case Document Review & Next Steps');
  const [dateStr, setDateStr] = useState('2026-12-15T11:00');
  const [mode, setMode] = useState('VIDEO');

  const load = async () => {
    const [d, c] = await Promise.all([apiRequest('/cases/dashboard/lawyer'), apiRequest('/cases')]);
    setDash(d);
    const list = c.cases || [];
    setCases(list);
    if (list[0] && !caseId) setCaseId(list[0].id);
  };

  useEffect(() => {
    load();
  }, []);

  const schedule = async (e: React.FormEvent) => {
    e.preventDefault();
    const targetCase = cases.find((x) => x.id === caseId);
    if (!targetCase) return;
    await apiRequest('/cases/workspace/appointments', {
      method: 'POST',
      body: JSON.stringify({
        case_id: targetCase.id,
        client_user_id: targetCase.client_user_id,
        title,
        scheduled_iso: new Date(dateStr).toISOString(),
        mode,
      }),
    });
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Consultation Calendar</span>
        <h1 className="saksham-page-title">Appointments</h1>
        <p className="saksham-page-subtitle">
          Schedule video, phone, or in-person consultations linked to your consented client matters.
        </p>
      </div>

      {cases.length > 0 && (
        <form onSubmit={schedule} className="saksham-card p-5 grid grid-cols-1 md:grid-cols-12 gap-3.5 items-end">
          <div className="md:col-span-3">
            <label className="saksham-label">Client Matter</label>
            <select value={caseId} onChange={(e) => setCaseId(e.target.value)} className="saksham-input">
              {cases.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.case_number} — {c.client_name}
                </option>
              ))}
            </select>
          </div>
          <div className="md:col-span-3">
            <label className="saksham-label">
              Consultation Title <span className="text-red-600">*</span>
            </label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="saksham-input"
            />
          </div>
          <div className="md:col-span-3">
            <label className="saksham-label">
              Date & Time <span className="text-red-600">*</span>
            </label>
            <input
              type="datetime-local"
              required
              value={dateStr}
              onChange={(e) => setDateStr(e.target.value)}
              className="saksham-input"
            />
          </div>
          <div className="md:col-span-3 flex gap-2 items-end">
            <div className="flex-1">
              <label htmlFor="lawyer-appt-mode" className="saksham-label">
                Mode
              </label>
              <select id="lawyer-appt-mode" value={mode} onChange={(e) => setMode(e.target.value)} className="saksham-input">
                <option value="VIDEO">Video</option>
                <option value="PHONE">Phone</option>
                <option value="IN_PERSON">In-Person</option>
              </select>
            </div>
            <button type="submit" className="saksham-btn-primary shrink-0">
              <Calendar className="h-4 w-4" /> Schedule
            </button>
          </div>
        </form>
      )}

      {(dash?.upcoming_appointments || []).length === 0 ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">
          No upcoming appointments scheduled yet.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(dash?.upcoming_appointments || []).map((a: any) => (
            <div key={a.id} className="saksham-card p-5 text-sm space-y-1.5">
              <div className="text-base font-extrabold text-indigoDeep">{a.title}</div>
              <div className="text-xs sm:text-[13px] text-charcoal-muted">Client: {a.client_name}</div>
              <div className="text-xs font-bold text-tealMuted-700">
                {a.scheduled_at ? new Date(a.scheduled_at).toLocaleString() : ''} · {formatStatusLabel(a.mode)}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

/* ============================================================================
 * 7. TASKS & DEADLINES PAGE
 * ========================================================================== */
export const LawyerTasksPage: React.FC = () => {
  const [tasks, setTasks] = useState<any[]>([]);
  const [title, setTitle] = useState('');
  const [due, setDue] = useState('This week');
  const [priority, setPriority] = useState('HIGH');

  const load = () => {
    apiRequest('/cases/dashboard/lawyer').then((d) => setTasks(d.tasks || []));
  };

  useEffect(() => {
    load();
  }, []);

  const addTask = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest('/cases/workspace/tasks', {
      method: 'POST',
      body: JSON.stringify({ title, due_date_display: due, priority }),
    });
    setTitle('');
    load();
  };

  const toggle = async (id: string) => {
    await apiRequest(`/cases/workspace/tasks/${id}/toggle`, { method: 'POST' });
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">Limitation & Filing Tracker</span>
        <h1 className="saksham-page-title">Tasks & Deadlines</h1>
        <p className="saksham-page-subtitle">
          Track filing steps, revenue mutation objections, and follow-up tasks across your practice.
        </p>
      </div>

      <form onSubmit={addTask} className="saksham-card p-5 grid grid-cols-1 sm:grid-cols-12 gap-3 items-end">
        <div className="sm:col-span-5">
          <label htmlFor="lawyer-task-title" className="saksham-label">
            Task Description <span className="text-red-600">*</span>
          </label>
          <input
            id="lawyer-task-title"
            type="text"
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Add filing, mutation objection, or research task..."
            className="saksham-input"
          />
        </div>
        <div className="sm:col-span-3">
          <label htmlFor="lawyer-task-due" className="saksham-label">
            Due Date / Window
          </label>
          <input
            id="lawyer-task-due"
            type="text"
            value={due}
            onChange={(e) => setDue(e.target.value)}
            placeholder="e.g., This week"
            className="saksham-input"
          />
        </div>
        <div className="sm:col-span-2">
          <label htmlFor="lawyer-task-priority" className="saksham-label">
            Priority
          </label>
          <select id="lawyer-task-priority" value={priority} onChange={(e) => setPriority(e.target.value)} className="saksham-input">
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
          </select>
        </div>
        <button type="submit" className="saksham-btn-primary sm:col-span-2">
          <Plus className="h-4 w-4" /> Add Task
        </button>
      </form>

      <div className="space-y-2.5">
        {tasks.length === 0 ? (
          <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">No tasks added yet.</div>
        ) : (
          tasks.map((tk) => (
            <div key={tk.id} className="saksham-card p-4 flex flex-wrap items-center justify-between gap-3 text-sm">
              <label className="flex items-center gap-3 cursor-pointer flex-1 min-w-0">
                <input
                  type="checkbox"
                  checked={tk.status === 'COMPLETED'}
                  onChange={() => toggle(tk.id)}
                  className="h-4 w-4 shrink-0"
                />
                <span className={`font-bold leading-snug ${tk.status === 'COMPLETED' ? 'line-through text-charcoal-muted' : 'text-indigoDeep'}`}>
                  {tk.title}
                </span>
              </label>
              <span className="rounded bg-indigoDeep-50 px-2.5 py-1 text-xs font-bold text-indigoDeep shrink-0">
                {formatStatusLabel(tk.priority)} · {tk.due_date_display || 'Open'}
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

/* ============================================================================
 * 8. LAWYER PROFESSIONAL PROFILE PAGE
 * ========================================================================== */
export const LawyerProfilePage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const lp = user?.lawyer_profile;

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [officeCity, setOfficeCity] = useState(lp?.office_city || 'Bengaluru');
  const [yearsExp, setYearsExp] = useState(lp?.years_experience || 5);
  const [bio, setBio] = useState(lp?.bio || '');
  const [feeNote, setFeeNote] = useState(lp?.fee_structure_note || '');
  const [acceptsLegalAid, setAcceptsLegalAid] = useState(Boolean(lp?.accepts_legal_aid_referrals));
  const [saved, setSaved] = useState('');

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest('/auth/me/lawyer-profile', {
      method: 'PUT',
      body: JSON.stringify({
        full_name: fullName,
        office_city: officeCity,
        years_experience: Number(yearsExp),
        bio,
        fee_structure_note: feeNote,
        accepts_legal_aid_referrals: acceptsLegalAid,
      }),
    });
    await refreshUser();
    setSaved('Professional profile updated.');
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <span className="saksham-eyebrow">Bar Enrolment & Verification Status</span>
          <h1 className="saksham-page-title">Professional Profile</h1>
        </div>
        <VerificationBadge status={lp?.verification_status || 'REGISTERED'} isDemo={user?.is_demo} />
      </div>

      {saved && (
        <div role="status" className="rounded-xl bg-tealMuted-50 border border-tealMuted-100 p-3.5 text-sm font-medium text-tealMuted-700 flex items-center gap-2.5">
          <CheckCircle2 className="h-4 w-4 shrink-0" /> {saved}
        </div>
      )}

      <form onSubmit={save} className="saksham-card p-6 space-y-4">
        <div className="rounded-xl bg-canvasWarm p-4 border border-indigoDeep-100/70 text-sm space-y-1.5">
          <div>
            <strong className="text-indigoDeep">Submitted Bar Enrolment Number:</strong> {lp?.bar_council_number}
          </div>
          <div>
            <strong className="text-indigoDeep">State Bar Council:</strong> {lp?.state_bar_council}
          </div>
          <div>
            <strong className="text-indigoDeep">Verification Status:</strong> {formatStatusLabel(lp?.verification_status)}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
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
            <label className="saksham-label">Office City</label>
            <input
              type="text"
              value={officeCity}
              onChange={(e) => setOfficeCity(e.target.value)}
              className="saksham-input"
            />
          </div>
          <div>
            <label className="saksham-label">Years of Practice</label>
            <input
              type="number"
              value={yearsExp}
              onChange={(e) => setYearsExp(Number(e.target.value))}
              className="saksham-input"
            />
          </div>
        </div>

        <div>
          <label className="saksham-label">Professional Bio & Practice Summary</label>
          <textarea rows={3} value={bio} onChange={(e) => setBio(e.target.value)} className="saksham-input" />
        </div>

        <div>
          <label className="saksham-label">Fee Structure / Legal Aid Note</label>
          <input type="text" value={feeNote} onChange={(e) => setFeeNote(e.target.value)} className="saksham-input" />
        </div>

        <label className="flex items-center gap-2 text-xs font-bold text-indigoDeep">
          <input
            type="checkbox"
            checked={acceptsLegalAid}
            onChange={(e) => setAcceptsLegalAid(e.target.checked)}
          />
          <span>Accept Legal Aid / Pro-Bono Referrals for Women</span>
        </label>

        <button type="submit" className="saksham-btn-primary">
          <Save className="h-4 w-4" /> Save Professional Profile
        </button>
      </form>
    </div>
  );
};
