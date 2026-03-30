/**
 * historial.js — Módulo de historial de mantenimiento por equipo
 */

const HistorialModule = (function () {

  // ── Inicialización ───────────────────────────────────
  function init() {
    document.getElementById('btn-ver-historial')
      .addEventListener('click', () => {
        const id = document.getElementById('select-equipo-historial').value;
        if (!id) {
          App.toast.warning('Seleccione un equipo para ver su historial.');
          return;
        }
        cargar(id);
      });
  }

  // ── Poblar selector de equipos ────────────────────────
  function poblarSelector() {
    const equipos = EquiposModule.getLista();
    const sel = document.getElementById('select-equipo-historial');
    const valorActual = sel.value;

    sel.innerHTML = '<option value="">-- Seleccione un equipo --</option>' +
      equipos.map(e =>
        `<option value="${e.id}" ${valorActual == e.id ? 'selected' : ''}>
          ${_esc(e.nombre)} — ${_esc(e.codigo)}
        </option>`
      ).join('');

    if (valorActual) sel.value = valorActual;
  }

  // ── Cargar historial ──────────────────────────────────
  async function cargar(equipoId) {
    const content = document.getElementById('historial-content');
    content.style.display = 'flex';

    // Mostrar info del equipo
    const equipos = EquiposModule.getLista();
    const equipo  = equipos.find(e => e.id == equipoId);
    _renderEquipoInfo(equipo);

    // Mostrar loading
    document.getElementById('body-historial').innerHTML =
      '<tr><td colspan="8" class="loading-row"><i class="fas fa-spinner fa-spin"></i> Cargando historial...</td></tr>';
    document.getElementById('historial-stats').innerHTML = '';

    try {
      const lista = await Api.mantenimientos.historial(equipoId);
      _renderStats(lista);
      _renderTabla(lista);
    } catch (e) {
      App.toast.error('Error al cargar historial: ' + e.message);
    }
  }

  function _renderEquipoInfo(equipo) {
    const header = document.getElementById('equipo-info-header');
    if (!equipo) {
      header.innerHTML = '';
      return;
    }

    const estadoLabel = {
      activo: 'Activo',
      inactivo: 'Inactivo',
      en_mantenimiento: 'En mantenimiento',
    };

    header.innerHTML = `
      <div class="equipo-info-card" style="display:flex; align-items:center; gap:20px; padding:20px 24px;">
        <div class="equipo-info-icon">
          <i class="fas fa-cogs"></i>
        </div>
        <div class="equipo-info-details">
          <h3>${_esc(equipo.nombre)}</h3>
          <p>
            <strong>Código:</strong> ${_esc(equipo.codigo)}
            ${equipo.ubicacion ? ` &nbsp;|&nbsp; <strong>Ubicación:</strong> ${_esc(equipo.ubicacion)}` : ''}
            &nbsp;|&nbsp; <strong>Estado:</strong>
            <span class="badge badge-${equipo.estado}">${estadoLabel[equipo.estado] || equipo.estado}</span>
          </p>
          ${equipo.descripcion ? `<p class="text-muted mt-8">${_esc(equipo.descripcion)}</p>` : ''}
        </div>
      </div>
    `;
  }

  function _renderStats(lista) {
    const container = document.getElementById('historial-stats');
    if (!lista.length) {
      container.innerHTML = '';
      return;
    }

    const totalCosto = lista.reduce((acc, m) => acc + (m.costo || 0), 0);
    const ultima     = lista[0];
    const proxima    = lista
      .filter(m => m.proxima_fecha)
      .sort((a, b) => new Date(b.proxima_fecha) - new Date(a.proxima_fecha))[0];

    container.innerHTML = `
      <div class="historial-stat-item">
        <span class="value">${lista.length}</span>
        <span class="label">Total mantenimientos</span>
      </div>
      <div class="historial-stat-item">
        <span class="value">$${Number(totalCosto).toLocaleString('es-ES', {minimumFractionDigits: 2})}</span>
        <span class="label">Costo acumulado</span>
      </div>
      <div class="historial-stat-item">
        <span class="value">${ultima ? _formatDate(ultima.fecha) : '—'}</span>
        <span class="label">Último mantenimiento</span>
      </div>
    `;
  }

  function _renderTabla(lista) {
    const tbody = document.getElementById('body-historial');

    if (!lista.length) {
      tbody.innerHTML = `
        <tr><td colspan="8" class="empty-row">
          <i class="fas fa-history"></i>
          Este equipo no tiene mantenimientos registrados
        </td></tr>`;
      return;
    }

    tbody.innerHTML = lista.map((m, idx) => `
      <tr>
        <td>${lista.length - idx}</td>
        <td><strong>${_formatDate(m.fecha)}</strong></td>
        <td>${_badgeTipo(m.tipo_nombre)}</td>
        <td>${_esc(m.tecnico_responsable)}</td>
        <td>${m.descripcion_trabajo ? _esc(_truncar(m.descripcion_trabajo, 80)) : '<span class="text-muted">—</span>'}</td>
        <td>${_formatCosto(m.costo)}</td>
        <td>${m.proxima_fecha
              ? `<span class="${_classDias(m.proxima_fecha)}">${_formatDate(m.proxima_fecha)}</span>`
              : '<span class="text-muted">—</span>'}</td>
        <td>${m.observaciones ? _esc(_truncar(m.observaciones, 60)) : '<span class="text-muted">—</span>'}</td>
      </tr>
    `).join('');
  }

  // ── Helpers ───────────────────────────────────────────
  function _badgeTipo(nombre) {
    if (!nombre) return '—';
    const lower = nombre.toLowerCase();
    let cls = 'badge-activo';
    if (lower.includes('preventivo')) cls = 'badge-preventivo';
    else if (lower.includes('correctivo')) cls = 'badge-correctivo';
    else if (lower.includes('predictivo')) cls = 'badge-predictivo';
    return `<span class="badge ${cls}">${_esc(nombre)}</span>`;
  }

  function _classDias(fechaStr) {
    const hoy     = new Date(); hoy.setHours(0,0,0,0);
    const proxima = new Date(fechaStr + 'T00:00:00');
    const diff    = Math.ceil((proxima - hoy) / 86400000);
    if (diff < 0)   return 'dias-urgente';
    if (diff <= 7)  return 'dias-urgente';
    if (diff <= 30) return 'dias-proximo';
    return 'dias-ok';
  }

  function _formatDate(str) {
    if (!str) return '—';
    const [y, m, d] = str.split('-');
    return `${d}/${m}/${y}`;
  }

  function _formatCosto(val) {
    if (!val) return '—';
    return '$' + Number(val).toLocaleString('es-ES', { minimumFractionDigits: 2 });
  }

  function _truncar(str, n) {
    if (!str) return '';
    return str.length > n ? str.substring(0, n) + '…' : str;
  }

  function _esc(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  return { init, cargar, poblarSelector };
})();
