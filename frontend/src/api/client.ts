const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export function getStoredToken(): string | null {
  return localStorage.getItem('saksham_access_token');
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem('saksham_access_token', token);
  } else {
    localStorage.removeItem('saksham_access_token');
  }
}

export async function apiRequest<T = any>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});

  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let errDetail = `Request failed (${response.status})`;
    try {
      const errJson = await response.json();
      if (typeof errJson.detail === 'string') {
        errDetail = errJson.detail;
      } else if (Array.isArray(errJson.detail)) {
        errDetail = errJson.detail.map((e: any) => e.msg).join(', ');
      }
    } catch {
      // ignore json parse failure
    }
    throw new Error(errDetail);
  }

  return response.json() as Promise<T>;
}

export async function downloadPrivateDocument(
  documentId: string,
  filename: string
): Promise<void> {
  const token = getStoredToken();
  const response = await fetch(`${API_BASE}/documents/${documentId}/download`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!response.ok) {
    let msg = 'Unauthorized or unavailable document download.';
    try {
      const j = await response.json();
      if (j.detail) msg = j.detail;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.URL.revokeObjectURL(url);
}
