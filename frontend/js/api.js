// api.js - small JWT-aware fetch wrapper for the University Management System API.
const API = (() => {
  const BASE = '/api/';

  function extractError(data) {
    if (!data) return 'Request failed';
    if (typeof data === 'string') return data;
    if (data.detail) return data.detail;
    if (Array.isArray(data)) return data.join(', ');
    const parts = [];
    for (const [k, v] of Object.entries(data)) {
      if (Array.isArray(v)) {
        parts.push(v.join(', '));
      } else if (v && typeof v === 'object') {
        parts.push(Object.values(v).join(', '));
      } else {
        parts.push(String(v));
      }
    }
    return parts.join(' | ');
  }

  async function request(method, url, { body, form, auth = true } = {}) {
    const headers = {};
    let payload = body;

    if (form) {
      payload = form; // FormData - browser sets multipart boundary
    } else if (payload !== undefined) {
      headers['Content-Type'] = 'application/json';
      payload = JSON.stringify(payload);
    }

    if (auth) {
      const token = localStorage.getItem('ums_access');
      if (token) headers['Authorization'] = 'Bearer ' + token;
    }

    let res = await fetch(BASE + url, { method, headers, body: payload });

    if (res.status === 401 && auth) {
      const ok = await refresh();
      if (ok) {
        const token = localStorage.getItem('ums_access');
        if (token) headers['Authorization'] = 'Bearer ' + token;
        res = await fetch(BASE + url, { method, headers, body: payload });
      }
    }

    const data = res.status === 204 ? null : await res.json().catch(() => null);

    if (!res.ok) {
      const err = new Error(extractError(data));
      err.status = res.status;
      err.data = data;
      throw err;
    }
    return data;
  }

  async function refresh() {
    const refreshToken = localStorage.getItem('ums_refresh');
    if (!refreshToken) return false;
    try {
      const res = await fetch(BASE + 'token/refresh/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh: refreshToken }),
      });
      if (!res.ok) return false;
      const data = await res.json();
      localStorage.setItem('ums_access', data.access);
      return true;
    } catch (e) {
      return false;
    }
  }

  return {
    get: (url, opts) => request('GET', url, opts),
    post: (url, body, opts = {}) => request('POST', url, { ...opts, body }),
    patch: (url, body, opts = {}) => request('PATCH', url, { ...opts, body }),
    put: (url, body, opts = {}) => request('PUT', url, { ...opts, body }),
    del: (url, opts) => request('DELETE', url, opts),

    async login(username, password) {
      const data = await request('POST', 'token/', { body: { username, password }, auth: false });
      localStorage.setItem('ums_access', data.access);
      localStorage.setItem('ums_refresh', data.refresh);
    },

    async logout() {
      localStorage.removeItem('ums_access');
      localStorage.removeItem('ums_refresh');
    },

    isAuthenticated() {
      return !!localStorage.getItem('ums_access');
    },

    extractError,
  };
})();
