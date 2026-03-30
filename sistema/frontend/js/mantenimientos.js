/**
 * mantenimientos.js — Módulo de gestión de mantenimientos
 */

const MantenimientosModule = (function () {

  // ── Inicialización ───────────────────────────────────
  function init() {
    document.getElementById('btn-nuevo-mantenimiento')
      .addEventListener('click', () => abrirFormulario(null));

    document.getElementById('filtro-equipo-mant')
      .addEventListener('change', cargar);

    document.getElementById('filtro-tipo-mant')
      .addEventListener('change', cargar);

    document.getElementById('filtro-fecha-desde')
      .addEventListener('change', cargar);

    document.getElementById('filtro-fecha-hasta')
      .addEventListener('change', cargar);

    document.getElementById('btn-limpiar-filtros')
      .addEventListener('click', _limpiarFiltros);
  }

  // ── Poblar selects de filtros ─────────────────────────
  async function poblarFiltros() {
    const equipos = EquiposModule.getLista();
    const tipos   = TiposModule.getLista();

    const selEquipo = document.getElementById('filtro-equipo-mant');
    const selTipo   = document.getElementById('filtro-tipo-mant');
    const valEquipo = selEquipo.value;
    const valTipo   = selTipo.value;

    selEquipo.innerHTML = '<option value="">Todos los equipos</option>' +
      equipos.map(e => `<option value="${e.id}">${_esc(e.nombre)} (${_esc(e.codigo)})</option>`).join('');

    selTipo.innerHTML = '<option value="">Todos los tipos</option>' +
      tipos.map(t => `<option value="${t.id}">${_esc(t.nombre)}</option>`).join('');

    if (valEquipo) selEquipo.value = valEquipo;
    if (valTipo)   selTipo.value   = valTipo;
  }

  function _limpiarFiltros() {
    document.getElementById('filtro-equipo-mant').value    = '';
    document.getElementById('filtro-tipo-mant').value      = '';
    document.getElementById('filtro-fecha-desde').value    = '';
    document.getElementById('filtro-fecha-hasta').value    = '';
    cargar();
  }

  // ── Carga y renderizado ───────────────────────────────
  async function cargar() {
    const equipoId   = document.getElementById('filtro-equipo-mant').value;
    const tipoId     = document.getElementById('filtro-tipo-mant').value;
    const fechaDesde = document.getElementById('filtro-fecha-desde').value;
    const fechaHasta = document.getElementById('filtro-fecha-hasta').value;

    const params = {};
    if (equipoId)   params.equipo_id   = equipoId;
    if (tipoId)     params.tipo_id     = tipoId;
    if (fechaDesde) params.fecha_desde = fechaDesde;
    if (fechaHasta) params.fecha_hasta = fechaHasta;

    try {
      const lista = await Api.mantenimientos.listar(params);
      _renderTabla(lista);
    } catch (e) {
      App.toast.error('Error al cargar mantenimientos: ' + e.message);
    }
  }

  function _renderTabla(lista) {
    const tbody = document.getElementById('body-mantenimientos');

    if (!lista.length) {
      tbody.innerHTML = `
        <tr><td colspan="8" class="empty-row">
          <i class="fas fa-wrench"></i>
          No se encontraron mantenimientos con los filtros aplicados
        </td></tr>`;
      return;
    }

    tbody.innerHTML = lista.map(m => `
      <tr>
        <td>${m.id}</td>
        <td>
          <strong>${_esc(m.equipo_nombre || '—')}</strong><br>
          <small class="text-muted">${_esc(m.equipo_codigo || '')}</small>
        </td>
        <td>${_badgeTipo(m.tipo_nombre)}</td>
        <td>${_formatDate(m.fecha)}</td>
        <td>${_esc(m.tecnico_responsable)}</td>
        <td>${_formatCosto(m.costo)}</td>
        <td>${m.proxima_fecha ? `<span class="${_classDias(m.proxima_fecha)}">${_formatDate(m.proxima_fecha)}</span>` : '—'}</td>
        <td>
          <div class="actions-cell">
            <button class="btn-icon btn-edit" onclick="MantenimientosModule.editar(${m.id})" title="Editar">
              <i class="fas fa-edit"></i>
            </button>
            <button class="btn-icon btn-delete" onclick="MantenimientosModule.eliminar(${m.id})" title="Eliminar">
              <i class="fas fa-trash"></i>
            </button>
          </div>
        </td>
      </tr>
    `).join('');
  }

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
    if (diff < 0)  return 'dias-urgente';
    if (diff <= 7) return 'dias-urgente';
    if (diff <= 30) return 'dias-proximo';
    return 'dias-ok';
  }

  // ── Formulario ────────────────────────────────────────
  function abrirFormulario(mantenimiento) {
    const esEdicion = mantenimiento !== null;
    const equipos   = EquiposModule.getLista();
    const tipos     = TiposModule.getLista();

    const optsEquipos = equipos.map(e =>
      `<option value="${e.id}" ${esEdicion && mantenimiento.equipo_id === e.id ? 'selected' : ''}>
        ${_esc(e.nombre)} (${_esc(e.codigo)})
      </option>`
    ).join('');

    const optsTipos = tipos.map(t =>
      `<option value="${t.id}" ${esEdicion && mantenimiento.tipo_mantenimiento_id === t.id ? 'selected' : ''}>
        ${_esc(t.nombre)}
      </option>`
    ).join('');

    const html = `
      <form id="form-mantenimiento" class="form-grid">
        <div class="form-group">
          <label>Equipo <span class="required">*</span></label>
          <select name="equipo_id" required>
            <option value="">-- Seleccione equipo --</option>
            ${optsEquipos}
          </select>
        </div>
        <div class="form-group">
          <label>Tipo de mantenimiento <span class="required">*</span></label>
          <select name="tipo_mantenimiento_id" required>
            <option value="">-- Seleccione tipo --</option>
            ${optsTipos}
          </select>
        </div>
        <div class="form-group">
          <label>Fecha <span class="required">*</span></label>
          <input type="date" name="fecha"
            value="${esEdicion ? mantenimiento.fecha : ''}" required />
        </div>
        <div class="form-group">
          <label>Técnico responsable <span class="required">*</span></label>
          <input type="text" name="tecnico_responsable"
            value="${esEdicion ? _esc(mantenimiento.tecnico_responsable) : ''}"
            placeholder="Nombre del técnico" maxlength="200" required />
        </div>
        <div class="form-group">
          <label>Costo (USD)</label>
          <input type="number" name="costo" min="0" step="0.01"
            value="${esEdicion ? (mantenimiento.costo || 0) : 0}"
            placeholder="0.00" />
        </div>
        <div class="form-group">
          <label>Próxima fecha de mantenimiento</label>
          <input type="date" name="proxima_fecha"
            value="${esEdicion && mantenimiento.proxima_fecha ? mantenimiento.proxima_fecha : ''}" />
        </div>
        <div class="form-group full">
          <label>Descripción del trabajo realizado</label>
          <textarea name="descripcion_trabajo"
            placeholder="Detalle las actividades realizadas..."
            maxlength="1000">${esEdicion ? _esc(mantenimiento.descripcion_trabajo || '') : ''}</textarea>
        </div>
        <div class="form-group full">
          <label>Observaciones</label>
          <textarea name="observaciones"
            placeholder="Observaciones adicionales..."
            maxlength="1000">${esEdicion ? _esc(mantenimiento.observaciones || '') : ''}</textarea>
        </div>
      </form>
    `;

    App.modal.open(
      esEdicion ? 'Editar Mantenimiento' : 'Registrar Mantenimiento',
      html,
      () => _guardar(esEdicion ? mantenimiento.id : null)
    );
  }

  async function _guardar(id) {
    const form = document.getElementById('form-mantenimiento');
    if (!form.checkValidity()) { form.reportValidity(); return false; }

    const data = {
      equipo_id:              parseInt(form.equipo_id.value),
      tipo_mantenimiento_id:  parseInt(form.tipo_mantenimiento_id.value),
      fecha:                  form.fecha.value,
      tecnico_responsable:    form.tecnico_responsable.value.trim(),
      costo:                  parseFloat(form.costo.value) || 0,
      proxima_fecha:          form.proxima_fecha.value || null,
      descripcion_trabajo:    form.descripcion_trabajo.value.trim() || null,
      observaciones:          form.observaciones.value.trim() || null,
    };

    try {
      if (id) {
        await Api.mantenimientos.actualizar(id, data);
        App.toast.success('Mantenimiento actualizado correctamente');
      } else {
        await Api.mantenimientos.crear(data);
        App.toast.success('Mantenimiento registrado correctamente');
      }
      await cargar();
      return true;
    } catch (e) {
      App.toast.error(e.message);
      return false;
    }
  }

  // ── Editar ────────────────────────────────────────────
  async function editar(id) {
    try {
      const mant = await Api.mantenimientos.obtener(id);
      abrirFormulario(mant);
    } catch (e) {
      App.toast.error('Error al cargar mantenimiento: ' + e.message);
    }
  }

  // ── Eliminar ──────────────────────────────────────────
  function eliminar(id) {
    App.confirm(
      '¿Eliminar este registro de mantenimiento?',
      async () => {
        try {
          await Api.mantenimientos.eliminar(id);
          App.toast.success('Mantenimiento eliminado');
          await cargar();
        } catch (e) {
          App.toast.error('Error al eliminar: ' + e.message);
        }
      }
    );
  }

  // ── Helpers ───────────────────────────────────────────
  function _esc(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function _formatDate(str) {
    if (!str) return '—';
    const [y, m, d] = str.split('-');
    return `${d}/${m}/${y}`;
  }

  function _formatCosto(val) {
    if (val === null || val === undefined || val === 0) return '—';
    return '$' + Number(val).toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  return { init, cargar, poblarFiltros, editar, eliminar, abrirFormulario };
})();
