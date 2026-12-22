import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
});

// ---- login token -----------------------------------------------------------
// The login response stores { id, username, token } in localStorage ('epaper_user').
function authToken() {
  try {
    return JSON.parse(localStorage.getItem('epaper_user') || 'null')?.token || null;
  } catch {
    return null;
  }
}

function addAuthHeader(config) {
  const token = authToken();
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}

// Session expired / token missing (for example users who were logged in before this update):
// clear it and show the login page again. A wrong password on the login form is not affected.
function handleUnauthorized(error) {
  const status = error?.response?.status;
  const url = String(error?.config?.url || '');
  if (status === 401 && !url.includes('/auth/login') && localStorage.getItem('epaper_user')) {
    localStorage.removeItem('epaper_user');
    window.location.reload();
  }
  return Promise.reject(error);
}

// the shared "api" client AND the plain axios used directly in App.jsx
[api, axios].forEach((client) => {
  client.interceptors.request.use(addAuthHeader);
  client.interceptors.response.use((response) => response, handleUnauthorized);
});

function currentUserId() {
  try {
    const user = JSON.parse(localStorage.getItem('epaper_user') || 'null');
    return user?.id ?? null;
  } catch {
    return null;
  }
}

export const getProducts = () => {
  const userId = currentUserId();
  return api.get('/products', {
    params: userId != null ? { user_id: userId } : {},
  });
};

export const createProduct = (data) => {
  const userId = currentUserId();
  return api.post('/products', {
    ...data,
    user_id: data?.user_id ?? userId,
  });
};

export const updateProduct = (id, data) => api.put(`/products/${id}`, data);

export const deleteProduct = (id) => api.delete(`/products/${id}`);

// ---- tags (per-user token range, e.g. AB1..AB100) ----
export const getTagConfig = () =>
  api.get('/tags/config', { params: { user_id: currentUserId() } });

export const generateTags = () =>
  api.post('/tags/generate', { user_id: currentUserId() });

// ---- what this account may use: sizes, colours, payment ----
export const getPermissions = () =>
  api.get('/permissions', { params: { user_id: currentUserId() } });

// ---- gateways (a user can own several ESPs) ----
export const getGateways = () =>
  api.get('/gateway/list', { params: { user_id: currentUserId() } });
