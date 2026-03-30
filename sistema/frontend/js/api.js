/**
 * api.js — Capa de comunicación con el backend
 * Centraliza todas las llamadas a la API REST.
 */

const API_BASE = 'http://localhost:8000';

const Api = {

  async _request(method, path, body = null) {
    const opts = {
      method,
      headers: { 'Content-Type': 'application/json' },
    };
    if (body !== null) opts.body = JSON.stringify(body);

    const res = await fetch(`${API_BASE}${path}`, opts);

    if (res.status === 204) return null;

    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      const msg = data.detail || `Error ${res.status}`;
      throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    }

    return data;
  },

  get:    (path)        => Api._request('GET',    path),
  post:   (path, body)  => Api._request('POST',   path, body),
  put:    (path, body)  => Api._request('PUT',    path, body),
  delete: (path)        => Api._request('DELETE', path),

  // ── Estadísticas ──────────────────────────────────────
  stats: {
    get: () => Api.get('/stats'),
  },

  // ── Equipos ───────────────────────────────────────────
  equipos: {
    listar:    (params = {}) => Api.get('/equipos/?' + new URLSearchParams(params)),
    obtener:   (id)          => Api.get(`/equipos/${id}`),
    crear:     (data)        => Api.post('/equipos/', data),
    actualizar:(id, data)    => Api.put(`/equipos/${id}`, data),
    eliminar:  (id)          => Api.delete(`/equipos/${id}`),
  },

  // ── Tipos de Mantenimiento ────────────────────────────
  tipos: {
    listar:    ()           => Api.get('/tipos-mantenimiento/'),
    obtener:   (id)         => Api.get(`/tipos-mantenimiento/${id}`),
    crear:     (data)       => Api.post('/tipos-mantenimiento/', data),
    actualizar:(id, data)   => Api.put(`/tipos-mantenimiento/${id}`, data),
    eliminar:  (id)         => Api.delete(`/tipos-mantenimiento/${id}`),
  },

  // ── Mantenimientos ────────────────────────────────────
  mantenimientos: {
    listar:    (params = {}) => Api.get('/mantenimientos/?' + new URLSearchParams(params)),
    obtener:   (id)          => Api.get(`/mantenimientos/${id}`),
    crear:     (data)        => Api.post('/mantenimientos/', data),
    actualizar:(id, data)    => Api.put(`/mantenimientos/${id}`, data),
    eliminar:  (id)          => Api.delete(`/mantenimientos/${id}`),
    historial: (equipoId)    => Api.get(`/mantenimientos/historial/${equipoId}`),
  },
};
