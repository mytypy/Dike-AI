// Прямые запросы к бэкенду FastAPI (префикс /api).
// Авторизация: access-token (Bearer) в памяти + refresh-token в httpOnly-cookie.
const BASE = import.meta.env.VITE_API_BASE || '';

let accessToken = null;
export const setAccessToken = (t) => { accessToken = t || null; };
export const getAccessToken = () => accessToken;

export class ApiError extends Error {
  constructor(status, detail) {
    super(detail || `HTTP ${status}`);
    this.status = status;
    this.detail = detail;
  }
}

// Достаём access-token из ответа авторизации/refresh (имя поля может отличаться).
const pickToken = (data) =>
  data?.access_token || data?.accessToken || data?.token || data?.access || null;

async function raw(path, { method = 'GET', body, auth = true } = {}) {
  const headers = { Accept: 'application/json' };
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (auth && accessToken) headers.Authorization = `Bearer ${accessToken}`;

  const res = await fetch(`${BASE}/api${path}`, {
    method,
    headers,
    credentials: 'include', // нужно для refresh-cookie
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  return res;
}

async function parse(res) {
  if (res.status === 204) return null;
  const text = await res.text();
  if (!res.ok) {
    let detail = text;
    try { detail = JSON.parse(text)?.detail ?? text; } catch (_) {}
    throw new ApiError(res.status, detail);
  }
  try { return JSON.parse(text); } catch (_) { return text; }
}

// Запрос с автоматическим refresh при 401.
async function request(path, opts = {}, _retried = false) {
  const res = await raw(path, opts);
  if (res.status === 401 && opts.auth !== false && !_retried) {
    const ok = await refresh();
    if (ok) return request(path, opts, true);
  }
  return parse(res);
}

// ---------- Авторизация ----------
export async function authorize(initData) {
  const data = await request('/auth/authorization/', {
    method: 'POST',
    auth: false,
    body: { initData: initData || '' },
  });
  const token = pickToken(data);
  if (token) setAccessToken(token);
  return data;
}

export async function refresh() {
  try {
    const res = await raw('/auth/refresh/', { method: 'POST', auth: false });
    if (!res.ok) return false;
    const data = await parse(res);
    const token = pickToken(data);
    if (token) setAccessToken(token);
    return Boolean(token);
  } catch (_) {
    return false;
  }
}

// ---------- Данные ----------
export const getCategories = () => request('/categories/');
export const getHistory    = () => request('/user/questions/');
export const getQuestion   = (id) => request(`/user/questions/${id}/`);
export const getStats      = () => request('/user/statistic/');
export const getStatus     = (taskId) => request(`/status/${taskId}/`);

export const makeQuery = (query) =>
  request('/user/questions/query/', { method: 'POST', body: { query } });
