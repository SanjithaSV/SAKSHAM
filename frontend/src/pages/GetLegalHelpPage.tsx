import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  FilePlus2,
  FileUp,
  RotateCcw,
  Save,
  Sparkles,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import {
  DOMAIN_LABELS,
  EpistemicBadge,
  LegalSafetyBanner,
} from '../components/DesignSystem';
import { useAuth } from '../context/AuthContext';

const EXAMPLE_PROMPTS = [
  {
    label: 'Married daughter denied father’s property',
    category: 'inheritance_succession',
    text: 'My father passed away. My brothers are saying that I have no right to his property because I am married.',
  },
  {
    label: 'Threatened with eviction from matrimonial home',
    category: 'matrimonial_residence',
    text: 'My husband and in-laws are telling me to leave our matrimonial home in Bengaluru because the house is in my father-in-law’s name.',
  },
  {
    label: 'In-laws refusing to return wedding gold (Stridhan)',
    category: 'stridhan_property',
    text: 'I moved back to my parents’ house in Dharwad, and my in-laws are refusing to return my wedding gold jewellery kept in their locker.',
  },
  {
    label: 'Brother listed as nominee on late husband’s bank FD',
    category: 'financial_assets_nominations',
    text: 'My husband passed away leaving bank fixed deposits. His brother is listed as nominee from before our marriage and says I get nothing.',
  },
];

const SESSION_KEY = 'saksham_intake_draft_v1';

export const GetLegalHelpPage: React.FC = () => {
  const { user, systemHealth } = useAuth();
  const navigate = useNavigate();

  const [narrative, setNarrative] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [started, setStarted] = useState(false);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [customAnswer, setCustomAnswer] = useState('');
  const [attachedDocs, setAttachedDocs] = useState<any[]>([]);
  const [evaluation, setEvaluation] = useState<any>(null);

  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [savingCase, setSavingCase] = useState(false);
  const [error, setError] = useState('');

  // Restore any in-progress intake if the user just registered/logged in to save her case!
  useEffect(() => {
    const saved = sessionStorage.getItem(SESSION_KEY);
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        if (parsed.narrative) {
          setNarrative(parsed.narrative);
          setSelectedCategory(parsed.selectedCategory || '');
          setAnswers(parsed.answers || {});
          if (parsed.started) {
            runEvaluation(parsed.narrative, parsed.selectedCategory || '', parsed.answers || {}, []);
          }
        }
      } catch {
        // ignore bad session cache
      }
    }
  }, []);

  const persistDraft = (nar: string, cat: string, ans: Record<string, string>, isStarted: boolean) => {
    sessionStorage.setItem(
      SESSION_KEY,
      JSON.stringify({ narrative: nar, selectedCategory: cat, answers: ans, started: isStarted })
    );
  };

  const runEvaluation = async (
    nar: string,
    cat: string,
    ans: Record<string, string>,
    docIds: string[]
  ) => {
    setError('');
    setLoading(true);
    try {
      const res = await apiRequest('/knowledge/intake/evaluate', {
        method: 'POST',
        body: JSON.stringify({
          initial_narrative: nar,
          selected_category: cat || null,
          answers: ans,
          attached_document_ids: docIds,
        }),
      });
      setEvaluation(res);
      setStarted(true);
      persistDraft(nar, cat, ans, true);
    } catch (err: any) {
      setError(err.message || 'Unable to process intake step.');
    } finally {
      setLoading(false);
    }
  };

  const handleStart = (e: React.FormEvent) => {
    e.preventDefault();
    if (narrative.trim().length < 8) {
      setError('Please describe your situation in at least one short sentence.');
      return;
    }
    runEvaluation(
      narrative,
      selectedCategory,
      answers,
      attachedDocs.map((d) => d.id)
    );
  };

  const handleAnswerQuestion = (questionKey: string, answerText: string) => {
    if (!answerText.trim()) return;
    const updated = { ...answers, [questionKey]: answerText.trim() };
    setAnswers(updated);
    setCustomAnswer('');
    runEvaluation(
      narrative,
      selectedCategory,
      updated,
      attachedDocs.map((d) => d.id)
    );
  };

  const handleInlineUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('category', 'PROPERTY_DOCUMENT');
      formData.append('description', 'Uploaded during Guided Legal Help intake');
      const uploaded = await apiRequest('/documents/upload', {
        method: 'POST',
        body: formData,
      });
      const nextDocs = [...attachedDocs, uploaded];
      setAttachedDocs(nextDocs);
      await runEvaluation(
        narrative,
        selectedCategory,
        answers,
        nextDocs.map((d) => d.id)
      );
    } catch (err: any) {
      setError(err.message || 'Document upload failed.');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleSaveAsCase = async () => {
    if (!user) {
      persistDraft(narrative, selectedCategory, answers, started);
      navigate('/auth?mode=register&role=CLIENT&next=/get-help');
      return;
    }
    if (user.role !== 'CLIENT') {
      setError('Only Client accounts can create personal client matters.');
      return;
    }
    setSavingCase(true);
    setError('');
    try {
      const domain = evaluation?.detected_domain || selectedCategory || 'inheritance_succession';
      const titleLabel = DOMAIN_LABELS[domain] || 'Legal Assistance Matter';
      const created = await apiRequest('/cases', {
        method: 'POST',
        body: JSON.stringify({
          title: `${titleLabel} — Guided Intake`,
          domain_category: domain,
          summary: narrative,
          district: answers.location || user.client_profile?.district || 'Karnataka',
          personal_law_context: answers.personal_law || undefined,
          property_type_context: answers.property_type || answers.property_nature || undefined,
          answers,
          document_ids: attachedDocs.map((d) => d.id),
        }),
      });
      sessionStorage.removeItem(SESSION_KEY);
      navigate(`/client/cases?caseId=${created.id}`);
    } catch (err: any) {
      setError(err.message || 'Could not save case.');
    } finally {
      setSavingCase(false);
    }
  };

  const handleReset = () => {
    sessionStorage.removeItem(SESSION_KEY);
    setNarrative('');
    setSelectedCategory('');
    setAnswers({});
    setAttachedDocs([]);
    setEvaluation(null);
    setStarted(false);
    setError('');
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <span className="saksham-eyebrow">Guided Conversational Intake</span>
          <h1 className="saksham-page-title">Get Legal Help — Step by Step</h1>
          <p className="saksham-page-subtitle">
            Describe what is happening in everyday words. SAKSHAM asks only relevant questions one at a time and clearly
            separates facts from preliminary legal guidance.
          </p>
        </div>
        {started && (
          <button onClick={handleReset} className="saksham-btn-secondary text-xs sm:text-sm shrink-0">
            <RotateCcw className="h-4 w-4" /> Start Fresh Intake
          </button>
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800 flex items-center gap-2.5">
          <AlertCircle className="h-4 w-4 shrink-0" /> {error}
        </div>
      )}

      {!started ? (
        <div className="saksham-card p-6 sm:p-8 space-y-7">
          <div>
            <div className="text-xs font-bold uppercase tracking-wider text-charcoal-muted mb-2.5">
              Try a Realistic Situation Example (or write your own below)
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {EXAMPLE_PROMPTS.map((ex) => (
                <button
                  key={ex.label}
                  type="button"
                  onClick={() => {
                    setNarrative(ex.text);
                    setSelectedCategory(ex.category);
                  }}
                  className="rounded-xl border border-indigoDeep-100 bg-canvasWarm p-3.5 text-left hover:border-tealMuted hover:bg-white transition-colors"
                >
                  <div className="text-sm font-bold text-indigoDeep">{ex.label}</div>
                  <p className="mt-1 text-xs sm:text-[13px] text-charcoal-muted leading-relaxed line-clamp-2">"{ex.text}"</p>
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleStart} className="space-y-6 pt-5 border-t border-indigoDeep-100/80">
            <div>
              <label className="saksham-label">Optional Broad Category (Leave blank if unsure)</label>
              <div className="flex flex-wrap gap-2 mt-1.5">
                <button
                  type="button"
                  onClick={() => setSelectedCategory('')}
                  className={`rounded-lg px-3.5 py-2 text-xs sm:text-[13px] font-semibold border transition-colors ${
                    selectedCategory === ''
                      ? 'bg-indigoDeep text-white border-indigoDeep'
                      : 'bg-white text-charcoal-muted border-indigoDeep-100 hover:bg-indigoDeep-50'
                  }`}
                >
                  Not sure — help me identify
                </button>
                {Object.entries(DOMAIN_LABELS).map(([id, label]) => (
                  <button
                    type="button"
                    key={id}
                    onClick={() => setSelectedCategory(id)}
                    className={`rounded-lg px-3.5 py-2 text-xs sm:text-[13px] font-semibold border transition-colors ${
                      selectedCategory === id
                        ? 'bg-tealMuted text-white border-tealMuted'
                        : 'bg-white text-charcoal-muted border-indigoDeep-100 hover:bg-indigoDeep-50'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="saksham-label">
                Describe Your Situation in Simple Words <span className="text-red-600">*</span>
              </label>
              <textarea
                rows={4}
                required
                value={narrative}
                onChange={(e) => setNarrative(e.target.value)}
                placeholder="For example: My father passed away last year. My brothers say I have no share in our ancestral house because I am married..."
                className="saksham-input text-sm leading-relaxed"
              />
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-1">
              <p className="text-xs sm:text-[13px] text-charcoal-muted max-w-xl leading-relaxed">
                No sign-up needed to explore guidance. Sign-in is requested only if you decide to upload private
                documents or save your case.
              </p>
              <button type="submit" disabled={loading} className="saksham-btn-primary px-6 py-3 shrink-0">
                <Sparkles className="h-4 w-4" />
                <span>{loading ? 'Analysing...' : 'Continue Step-by-Step'}</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </form>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Left Column: Progressive Conversation & Optional Document Attachment */}
          <div className="lg:col-span-6 space-y-5">
            {/* Progress Header */}
            <div className="saksham-card p-5 space-y-3">
              <div className="flex items-center justify-between text-xs font-bold">
                <span className="text-tealMuted-700">
                  Topic Identified: {DOMAIN_LABELS[evaluation?.detected_domain] || 'Property & Family Rights'}
                </span>
                <span className="text-indigoDeep">
                  Step {Math.min((evaluation?.progress?.answered || 0) + 1, evaluation?.progress?.total || 1)} of{' '}
                  {evaluation?.progress?.total || 1}
                </span>
              </div>
              <div className="h-2 w-full rounded-full bg-indigoDeep-50 overflow-hidden">
                <div
                  className="h-full bg-tealMuted transition-all"
                  style={{
                    width: `${
                      evaluation?.progress?.total
                        ? Math.round((evaluation.progress.answered / evaluation.progress.total) * 100)
                        : 100
                    }%`,
                  }}
                />
              </div>
            </div>

            {/* Active Single Progressive Follow-up Question */}
            {evaluation?.next_question ? (
              <div className="saksham-card p-6 border-l-4 border-l-tealMuted space-y-4">
                <div className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
                  Contextual Follow-Up Question
                </div>
                <h2 className="text-base sm:text-lg font-extrabold text-indigoDeep leading-snug">
                  {evaluation.next_question.question}
                </h2>
                <p className="text-[13px] text-charcoal-muted bg-canvasWarm rounded-lg p-3 border border-indigoDeep-100/70 leading-relaxed">
                  <strong className="text-indigoDeep">Why we ask:</strong> {evaluation.next_question.why_we_ask}
                </p>

                <div className="space-y-2.5">
                  {(evaluation.next_question.options || []).map((opt: string) => (
                    <button
                      key={opt}
                      type="button"
                      disabled={loading}
                      onClick={() => handleAnswerQuestion(evaluation.next_question.key, opt)}
                      className="w-full rounded-xl border border-indigoDeep-100 bg-white px-4 py-3 text-left text-sm font-semibold text-indigoDeep hover:border-tealMuted hover:bg-tealMuted-50/50 transition-colors"
                    >
                      {opt}
                    </button>
                  ))}
                </div>

                <div className="pt-3 border-t border-indigoDeep-100/70">
                  <label className="saksham-label">Or answer in your own words</label>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={customAnswer}
                      onChange={(e) => setCustomAnswer(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' && customAnswer.trim() && !loading) {
                          e.preventDefault();
                          handleAnswerQuestion(evaluation.next_question.key, customAnswer);
                        }
                      }}
                      placeholder="Type your specific answer..."
                      className="saksham-input"
                    />
                    <button
                      type="button"
                      disabled={loading || !customAnswer.trim()}
                      onClick={() => handleAnswerQuestion(evaluation.next_question.key, customAnswer)}
                      className="saksham-btn-primary shrink-0"
                    >
                      Next
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="saksham-card p-6 border-l-4 border-l-indigoDeep space-y-4">
                <div className="flex items-center gap-2 text-tealMuted-700 font-extrabold text-sm">
                  <CheckCircle2 className="h-5 w-5" /> Initial Guided Intake Complete
                </div>
                <p className="text-sm text-charcoal-muted leading-relaxed">
                  Review your structured intake summary on the right. You can now save this privately as a Case in your
                  workspace to track documents, prepare for Free Legal Aid (Section 12(c)), or consult a verified lawyer.
                </p>
                <div className="flex flex-wrap gap-3">
                  <button
                    type="button"
                    disabled={savingCase}
                    onClick={handleSaveAsCase}
                    className="saksham-btn-primary"
                  >
                    <Save className="h-4 w-4" />
                    <span>
                      {savingCase
                        ? 'Saving...'
                        : user
                        ? 'Save & Organise as My Private Case'
                        : 'Create Account to Save My Case Privately'}
                    </span>
                  </button>
                  <Link to="/find-lawyer" className="saksham-btn-secondary text-xs sm:text-sm">
                    Browse Lawyers
                  </Link>
                  <Link to="/legal-aid" className="saksham-btn-secondary text-xs sm:text-sm">
                    Free Legal Aid (15100)
                  </Link>
                </div>
              </div>
            )}

            {/* Inline Optional Document Upload & Helpful Document Checklist */}
            <div className="saksham-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-extrabold text-indigoDeep flex items-center gap-2">
                  <FilePlus2 className="h-4 w-4 text-tealMuted" /> Helpful Documents for This Matter
                </h3>
                {user?.role === 'CLIENT' ? (
                  <label className="saksham-btn-secondary text-xs py-1.5 px-3 cursor-pointer">
                    <FileUp className="h-3.5 w-3.5" />
                    <span>{uploading ? 'Extracting...' : 'Attach Document'}</span>
                    <input type="file" className="hidden" onChange={handleInlineUpload} disabled={uploading} />
                  </label>
                ) : (
                  <Link
                    to="/auth?mode=login&next=/get-help"
                    className="text-xs font-bold text-tealMuted-700 hover:underline"
                  >
                    Sign in to attach private files →
                  </Link>
                )}
              </div>

              <ul className="space-y-1.5 text-xs text-charcoal-muted">
                {(evaluation?.recommended_documents || []).map((rec: any, i: number) => (
                  <li key={i} className="flex items-start gap-2">
                    <span className="mt-1 h-1.5 w-1.5 rounded-full bg-tealMuted shrink-0" />
                    <span>{rec.title}</span>
                  </li>
                ))}
              </ul>

              {attachedDocs.length > 0 && (
                <div className="pt-2 border-t border-indigoDeep-100/70 space-y-1.5">
                  <div className="text-xs font-bold text-indigoDeep">Attached During This Intake:</div>
                  {attachedDocs.map((d) => (
                    <div key={d.id} className="rounded-lg bg-tealMuted-50 px-3 py-2 text-xs text-tealMuted-700">
                      <strong>{d.original_filename}</strong> — {d.metadata?.extraction_summary || d.processing_status}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Right Column: Strictly Separated Epistemic Summary */}
          <div className="lg:col-span-6 space-y-5">
            <div className="saksham-card p-6 space-y-5">
              <div className="flex items-center justify-between border-b border-indigoDeep-100 pb-3">
                <div>
                  <h2 className="text-base font-extrabold text-indigoDeep">Structured Intake Summary</h2>
                  <p className="text-xs text-charcoal-muted">
                    SAKSHAM strictly separates what you stated, what was extracted, what is unknown, and preliminary AI
                    guidance.
                  </p>
                </div>
                {user?.role === 'CLIENT' && (
                  <button
                    type="button"
                    disabled={savingCase}
                    onClick={handleSaveAsCase}
                    className="saksham-btn-teal text-xs py-2 px-3 shrink-0"
                  >
                    <Save className="h-3.5 w-3.5" /> Save Case
                  </button>
                )}
              </div>

              {/* 1. Facts Provided by User */}
              <div className="space-y-2.5">
                <EpistemicBadge sourceType="USER_STATED" />
                <div className="space-y-2">
                  {(evaluation?.epistemic_summary?.user_stated_facts || []).map((f: any, idx: number) => (
                    <div key={idx} className="rounded-lg bg-indigoDeep-50/60 p-3.5 text-sm">
                      <div className="text-xs font-bold text-indigoDeep">{f.label}</div>
                      <div className="mt-1 text-charcoal leading-relaxed">{f.value}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 2. Facts Extracted from Uploaded Documents */}
              <div className="space-y-2.5 pt-3 border-t border-indigoDeep-100/70">
                <EpistemicBadge sourceType="DOCUMENT_EXTRACTED" />
                {evaluation?.epistemic_summary?.document_extracted_facts?.length > 0 ? (
                  <div className="space-y-2">
                    {evaluation.epistemic_summary.document_extracted_facts.map((f: any, idx: number) => (
                      <div key={idx} className="rounded-lg bg-tealMuted-50/70 p-3.5 text-sm">
                        <div className="text-xs font-bold text-tealMuted-700">{f.label}</div>
                        <div className="mt-1 text-charcoal leading-relaxed">{f.value}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-charcoal-muted italic">
                    No private documents attached yet during this session.
                  </p>
                )}
              </div>

              {/* 3. Information Not Yet Established */}
              <div className="space-y-2.5 pt-3 border-t border-indigoDeep-100/70">
                <EpistemicBadge sourceType="UNESTABLISHED" />
                <div className="space-y-2">
                  {(evaluation?.epistemic_summary?.unestablished_information || []).map((u: any, idx: number) => (
                    <div key={idx} className="rounded-lg border border-goldWarm-100 bg-goldWarm-50/60 p-3.5 text-sm">
                      <div className="text-xs font-bold text-goldWarm-600">{u.label}</div>
                      <div className="mt-1 text-charcoal leading-relaxed">{u.detail}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 4. Preliminary AI-Generated Legal Interpretations */}
              <div className="space-y-3 pt-3 border-t border-indigoDeep-100/70">
                <EpistemicBadge sourceType="PRELIMINARY_AI_INTERPRETATION" />
                {(evaluation?.epistemic_summary?.preliminary_ai_interpretations || []).map((interp: any, idx: number) => (
                  <div key={idx} className="rounded-xl border border-lavenderSoft-300 bg-lavenderSoft-100 p-4 space-y-2.5 text-sm">
                    <div className="font-extrabold text-indigoDeep text-base">{interp.heading}</div>
                    <div className="inline-flex items-center gap-1.5 rounded bg-white px-2.5 py-1 text-xs font-bold text-tealMuted-700 border border-indigoDeep-100">
                      <BookOpen className="h-3.5 w-3.5 shrink-0" /> Source: {interp.citation}
                    </div>
                    <p className="text-charcoal leading-relaxed">{interp.plain_explanation}</p>
                    {interp.karnataka_note && (
                      <p className="text-[13px] text-indigoDeep-700 bg-white/85 rounded-lg p-3 border border-indigoDeep-100/70 leading-relaxed">
                        <strong>Karnataka Context:</strong> {interp.karnataka_note}
                      </p>
                    )}
                    <p className="text-xs text-charcoal-muted italic leading-relaxed">
                      <strong>Qualification:</strong> {interp.caution}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      <LegalSafetyBanner isDemoAi={systemHealth?.ai_is_demo_mode ?? true} />
    </div>
  );
};
