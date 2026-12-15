import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Download,
  Eye,
  FileText,
  FileUp,
  FolderLock,
  Lock,
  Search,
  Share2,
  X,
} from 'lucide-react';
import { apiRequest, downloadPrivateDocument } from '../api/client';
import { useAuth } from '../context/AuthContext';

const CATEGORY_LABELS: Record<string, string> = {
  PROPERTY_DOCUMENT: 'Property Documents (RTC / Khata / EC)',
  SALE_DEED: 'Sale Deeds',
  WILL: 'Wills & Codicils',
  DEATH_CERTIFICATE: 'Death Certificates',
  IDENTITY_FAMILY: 'Identity & Family Tree (Vamshavruksha)',
  FINANCIAL_RECORD: 'Financial Records & Stridhan Bills',
  LEGAL_NOTICE: 'Legal Notices',
  COURT_DOCUMENT: 'Court Documents & Orders',
  OTHER_EVIDENCE: 'Other Supporting Evidence',
};

export const ClientDocumentsPage: React.FC = () => {
  const { systemHealth } = useAuth();
  const [searchParams] = useSearchParams();
  const preselectCaseId = searchParams.get('caseId') || '';
  const preselectCat = searchParams.get('category') || 'PROPERTY_DOCUMENT';

  const [documents, setDocuments] = useState<any[]>([]);
  const [cases, setCases] = useState<any[]>([]);
  const [filterCat, setFilterCat] = useState('');
  const [searchText, setSearchText] = useState('');
  const [previewDoc, setPreviewDoc] = useState<any>(null);

  // Upload form
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [category, setCategory] = useState(preselectCat);
  const [caseId, setCaseId] = useState(preselectCaseId);
  const [description, setDescription] = useState('');
  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadAll = async () => {
    setLoading(true);
    try {
      const qs = new URLSearchParams();
      if (filterCat) qs.set('category', filterCat);
      if (searchText.trim()) qs.set('q', searchText.trim());
      const [docsRes, casesRes] = await Promise.all([
        apiRequest(`/documents?${qs.toString()}`),
        apiRequest('/cases'),
      ]);
      setDocuments(docsRes.documents || []);
      setCases(casesRes.cases || []);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [filterCat]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      setError('Please choose a document file (PDF, TXT, JPG, PNG, DOC, DOCX) to upload.');
      return;
    }
    setUploading(true);
    setError('');
    setUploadSuccess('');
    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('category', category);
      if (description.trim()) formData.append('description', description.trim());
      if (caseId) formData.append('case_id', caseId);

      const created = await apiRequest('/documents/upload', {
        method: 'POST',
        body: formData,
      });
      setUploadSuccess(
        `Uploaded "${created.original_filename}" securely (${created.processing_status}). Kept private until you choose to share.`
      );
      setSelectedFile(null);
      setDescription('');
      await loadAll();
    } catch (err: any) {
      setError(err.message || 'Upload failed.');
    } finally {
      setUploading(false);
    }
  };

  const handleDownload = async (docId: string, filename: string) => {
    setError('');
    try {
      await downloadPrivateDocument(docId, filename);
    } catch (err: any) {
      setError(err.message || 'Unable to download document.');
    }
  };

  const storageSec = systemHealth?.storage_security;
  const encryptionActive = storageSec?.encryption_at_rest_active ?? false;

  return (
    <div className="space-y-6">
      <div>
        <span className="saksham-eyebrow">
          {storageSec?.security_mode_label || 'Private Permission-Gated Evidence Vault'}
        </span>
        <h1 className="saksham-page-title">My Documents</h1>
        <p className="saksham-page-subtitle">
          Organise your property deeds, RTC/Khata extracts, certificates, and financial proof. No lawyer can view any
          file unless you explicitly turn on sharing for that file.
        </p>
      </div>

      {storageSec && !encryptionActive && (
        <div role="status" className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs sm:text-[13px] font-medium text-amber-900 flex items-start gap-2.5 leading-relaxed">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
          <span>
            Storage Mode Notice: {storageSec.security_mode_label}. New document uploads require a valid 32-byte{' '}
            <code>DOCUMENT_ENCRYPTION_KEY</code> in the server configuration so files and extracted text are encrypted
            at rest with AES-256-GCM.
          </span>
        </div>
      )}

      {error && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm font-medium text-red-800 flex items-center gap-2.5">
          <AlertCircle className="h-4 w-4 shrink-0" /> {error}
        </div>
      )}
      {uploadSuccess && (
        <div role="status" className="rounded-xl border border-tealMuted-100 bg-tealMuted-50 p-3.5 text-sm font-medium text-tealMuted-700 flex items-center gap-2.5">
          <CheckCircle2 className="h-4 w-4 shrink-0" /> {uploadSuccess}
        </div>
      )}

      {/* Upload Form Card */}
      <form onSubmit={handleUpload} className="saksham-card p-6 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-indigoDeep-100/80">
          <h2 className="text-base font-extrabold text-indigoDeep flex items-center gap-2">
            <FileUp className="h-4 w-4 text-tealMuted" /> Upload & Categorise Document
          </h2>
          <span className="text-xs font-medium text-charcoal-muted">
            PDF, TXT, PNG, JPG, DOC/DOCX · Max 15 MB
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="saksham-label">
              1. Select File <span className="text-red-600">*</span>
            </label>
            <input
              type="file"
              accept=".pdf,.txt,.png,.jpg,.jpeg,.doc,.docx"
              onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              className="saksham-input text-xs py-2 file:mr-2.5 file:rounded-md file:border-0 file:bg-indigoDeep-50 file:px-2.5 file:py-1 file:text-xs file:font-semibold file:text-indigoDeep"
            />
          </div>
          <div>
            <label className="saksham-label">2. Document Category</label>
            <select value={category} onChange={(e) => setCategory(e.target.value)} className="saksham-input">
              {Object.entries(CATEGORY_LABELS).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="saksham-label">3. Link to Case (Optional)</label>
            <select value={caseId} onChange={(e) => setCaseId(e.target.value)} className="saksham-input">
              <option value="">Keep in personal vault (unlinked)</option>
              {cases.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.case_number} — {c.title}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-3 items-end">
          <div className="flex-1 w-full">
            <label className="saksham-label">Short Note (Optional)</label>
            <input
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="e.g., Certified RTC extract for Mysuru Survey No. 48/2 downloaded from Bhoomi"
              className="saksham-input"
            />
          </div>
          <button type="submit" disabled={uploading} className="saksham-btn-primary shrink-0">
            <FileUp className="h-4 w-4" />
            <span>{uploading ? 'Uploading & Extracting...' : 'Upload Privately'}</span>
          </button>
        </div>
      </form>

      {/* Filter & Search Bar */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-3 h-4 w-4 text-charcoal-muted" />
          <input
            type="text"
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadAll()}
            placeholder="Search filename, note, or extracted text..."
            className="saksham-input pl-10"
          />
        </div>
        <select
          value={filterCat}
          onChange={(e) => setFilterCat(e.target.value)}
          className="saksham-input sm:w-64"
        >
          <option value="">All Categories</option>
          {Object.entries(CATEGORY_LABELS).map(([k, v]) => (
            <option key={k} value={k}>
              {v}
            </option>
          ))}
        </select>
        <button onClick={loadAll} className="saksham-btn-secondary">
          Filter
        </button>
      </div>

      {/* Document Cards */}
      {loading ? (
        <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading your private vault...</div>
      ) : documents.length === 0 ? (
        <div className="saksham-card p-8 text-center space-y-2">
          <FolderLock className="h-8 w-8 text-tealMuted mx-auto" />
          <div className="text-sm font-bold text-indigoDeep">No documents in this view yet</div>
          <p className="text-xs text-charcoal-muted">
            Upload PDFs, images, or text extracts above to organise your evidence safely.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {documents.map((doc) => {
            const isShared = (doc.shared_with_lawyer_ids || []).length > 0;
            return (
              <div key={doc.id} className="saksham-card p-5 flex flex-col justify-between space-y-4">
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="rounded-md bg-indigoDeep-50 px-2.5 py-0.5 text-[11px] font-bold text-indigoDeep">
                      {CATEGORY_LABELS[doc.category] || doc.category}
                    </span>
                    {isShared ? (
                      <span className="inline-flex items-center gap-1 rounded-md bg-tealMuted-50 border border-tealMuted-100 px-2 py-0.5 text-[11px] font-bold text-tealMuted-700">
                        <Share2 className="h-3 w-3" /> Shared with Consented Lawyer
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 rounded-md bg-gray-100 px-2 py-0.5 text-[11px] font-bold text-charcoal-muted">
                        <Lock className="h-3 w-3" /> Private — Only You
                      </span>
                    )}
                  </div>

                  <div className="flex items-start gap-2.5">
                    <FileText className="h-5 w-5 text-tealMuted shrink-0 mt-0.5" />
                    <div>
                      <h3 className="text-base font-extrabold text-indigoDeep break-all leading-snug">{doc.original_filename}</h3>
                      {doc.description && <p className="text-[13px] text-charcoal-muted mt-1 leading-relaxed">{doc.description}</p>}
                    </div>
                  </div>

                  {doc.metadata?.extraction_summary && (
                    <div className="rounded-lg bg-canvasWarm p-3.5 border border-indigoDeep-100/70 text-[13px] space-y-1.5 leading-relaxed">
                      <div className="flex flex-wrap items-center justify-between gap-1.5">
                        <span className="text-xs font-bold text-indigoDeep">
                          Automated Intelligence ({doc.processing_status} · Unverified):
                        </span>
                        {doc.metadata?.is_ambiguous_classification && (
                          <span className="rounded bg-amber-100 border border-amber-300 px-2 py-0.5 text-[11px] font-bold text-amber-900">
                            Ambiguous Type — Review Category
                          </span>
                        )}
                      </div>
                      <div className="text-charcoal-muted">{doc.metadata.extraction_summary}</div>
                      {doc.metadata?.supporting_indicators?.length > 0 && (
                        <div className="text-xs text-charcoal-muted">
                          <strong className="text-indigoDeep">Indicators:</strong> {doc.metadata.supporting_indicators.slice(0, 4).join(', ')}
                        </div>
                      )}
                    </div>
                  )}

                  {doc.extracted_entities?.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {doc.extracted_entities.slice(0, 5).map((ent: any) => (
                        <span
                          key={ent.id}
                          className="rounded bg-lavenderSoft-100 border border-lavenderSoft-300 px-2 py-0.5 text-[11px] font-medium text-indigoDeep"
                        >
                          {ent.entity_type.replace(/_/g, ' ')}: <strong>{ent.entity_value}</strong>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="flex items-center justify-between border-t border-indigoDeep-100/70 pt-3 text-xs">
                  <span className="text-charcoal-muted">
                    {(doc.file_size_bytes / 1024).toFixed(1)} KB
                  </span>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setPreviewDoc(doc)}
                      className="saksham-btn-secondary py-1.5 px-3 text-xs"
                    >
                      <Eye className="h-3.5 w-3.5" /> Preview & Metadata
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDownload(doc.id, doc.original_filename)}
                      className="saksham-btn-teal py-1.5 px-3 text-xs"
                    >
                      <Download className="h-3.5 w-3.5" /> Download
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Preview Modal */}
      {previewDoc && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Preview ${previewDoc.original_filename}`}
          className="fixed inset-0 z-50 flex items-center justify-center bg-indigoDeep/50 p-4"
        >
          <div className="saksham-card max-w-2xl w-full max-h-[85vh] flex flex-col overflow-hidden">
            <div className="flex items-start justify-between gap-3 px-6 py-4 border-b border-indigoDeep-100">
              <div>
                <h3 className="text-base font-extrabold text-indigoDeep break-all">{previewDoc.original_filename}</h3>
                <p className="text-xs sm:text-[13px] text-charcoal-muted mt-0.5">{previewDoc.extraction_notice}</p>
              </div>
              <button
                type="button"
                aria-label="Close document preview"
                onClick={() => setPreviewDoc(null)}
                className="rounded-lg p-1.5 text-charcoal-muted hover:bg-indigoDeep-50 shrink-0"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="p-6 overflow-y-auto space-y-4 text-xs sm:text-[13px]">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 rounded-xl bg-canvasWarm p-4 border border-indigoDeep-100/70">
                <div>
                  <strong>Processing Status:</strong> {previewDoc.processing_status}
                </div>
                <div>
                  <strong>Legal Verification:</strong>{' '}
                  {previewDoc.metadata?.is_legally_verified ? 'Advocate Verified' : 'Unverified Automated Extract'}
                </div>
                <div>
                  <strong>Inferred Type:</strong>{' '}
                  {previewDoc.metadata?.inferred_document_type || previewDoc.category} (
                  {Math.round((previewDoc.metadata?.classification_confidence ?? 0) * 100)}%
                  {previewDoc.metadata?.is_ambiguous_classification ? ' · Ambiguous' : ''})
                </div>
                <div>
                  <strong>Encryption at Rest:</strong>{' '}
                  {previewDoc.encryption_at_rest?.file_encrypted ? 'AES-256-GCM Encrypted' : 'Legacy Unencrypted Record'}
                </div>
                <div className="col-span-2 break-all">
                  <strong>SHA-256 Integrity Hash:</strong> {previewDoc.sha256_hash}
                </div>
              </div>

              <div>
                <div className="font-bold text-indigoDeep mb-1.5">Extracted Text Preview:</div>
                <pre className="whitespace-pre-wrap rounded-xl border border-indigoDeep-100 bg-indigoDeep-900 text-indigoDeep-50 p-4 font-mono text-xs max-h-72 overflow-y-auto">
                  {previewDoc.extracted_text_preview ||
                    'No machine-readable text layer detected (file stored safely; ready for visual preview or OCR adapter).'}
                </pre>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
