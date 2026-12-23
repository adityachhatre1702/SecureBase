export const apiBase = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '');

export async function api(path, options = {}) {
  const csrf = document.cookie.split('; ').find((cookie) => cookie.startsWith('csrftoken='));
  const method = (options.method || 'GET').toUpperCase();
  const response = await fetch(`${apiBase}/v1/${path}`, {
    ...options,
    credentials: 'include',
    method,
    headers: {
      ...(csrf && !['GET', 'HEAD', 'OPTIONS'].includes(method)
        ? { 'X-CSRFToken': csrf.slice('csrftoken='.length) }
        : {}),
      ...options.headers
    }
  });
  if (response.status === 401) {
    const next = encodeURIComponent(window.location.pathname);
    window.location.assign(`/accounts/login/?next=${next}`);
  }
  const data = await response.json().catch(() => null);
  if (!response.ok || !data) {
    const error = new Error(data?.message || 'The server could not complete this request. Please try again.');
    error.code = data?.error_code;
    throw error;
  }
  return data;
}

export async function downloadContract(contractId, filename) {
  const response = await fetch(`${apiBase}/v1/contracts/${contractId}/download/`, {
    credentials: 'include'
  });
  if (response.status === 401) {
    window.location.assign(`/accounts/login/?next=${encodeURIComponent(window.location.pathname)}`);
    return;
  }
  if (!response.ok) {
    throw new Error('The PDF could not be downloaded.');
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
