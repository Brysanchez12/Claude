/**
 * tipos.js — Módulo de gestión de tipos de mantenimiento
 */

const TiposModule = (function () {

  let _lista = [];

  // ── Inicialización ───────────────────────────────────
  function init() {
    document.getElementById('btn-nuevo-tipo')
      .addEventListener('click', () => abrirFormulario(null));
  }

  // ── Carga y renderizado ───────────────────────────────
  async function cargar() {
    try {
      _lista = await Api.tipos.listar();
      _renderTabla(_lista);
    } catch (e) {
      App.toast.error('Error al cargar tipos: ' + e.message);
    }
  }

  function _renderTabla(lista) {
    const tbody = document.getElementById('body-tipos');

    if (!lista.length) {
      tbody.innerHTML = `
        <tr><td colspan="4" class="empty-row">
          <i class="fas fa-tags"></i>
          No hay tipos de mantenimiento registrados
        </td></tr>`;
      return;
    }

    tbody.innerHTML = lista.map(t => `
      <tr>
        <td>${t.id}</td>
        <td><span class="badge ${_badgeClass(t.nombre)}">${_esc(t.nombre)}</span></td>
        <td>${_esc(t.descripcion || '—')}</td>
        <td>
          <div class="actions-cell">
            <button class="btn-icon btn-edit" onclick="TiposModule.editar(${t.id})" title="Editar">
              <i class="fas fa-edit"></i>
            </button>
            <button class="btn-icon btn-delete" onclick="TiposModule.eliminar(${t.id}, '${_esc(t.nombre)}')" title="Eliminar">
              <i class="fas fa-trash"></i>
            </button>
          </div>
        </td>
      </tr>
    `).join('');
  }

  function _badgeClass(nombre) {
    const lower = (nombre || '').toLowerCase();
    if (lower.includes('preventivo')) return 'badge-preventivo';
    if (lower.includes('correctivo')) return 'badge-correctivo';
    if (lower.includes('predictivo')) return 'badge-predictivo';
    return 'badge-activo';
  }

  // ── Formulario ────────────────────────────────────────
  function abrirFormulario(tipo) {
    const esEdicion = tipo !== null;

    const html = `
      <form id="form-tipo" class="form-grid cols-1">
        <div class="form-group">
          <label>Nombre del tipo <span class="required">*</span></label>
          <input type="text" name="nombre"
            value="${esEdicion ? _esc(tipo.nombre) : ''}"
            placeholder="Ej: Preventivo, Correctivo, Predictivo..."
            maxlength="100" required />
        </div>
        <div class="form-group">
          <label>Descripción</label>
          <textarea name="descripcion"
            placeholder="Descripción detallada del tipo de mantenimiento..."
            maxlength="500">${esEdicion ? _esc(tipo.descripcion || '') : ''}</textarea>
        </div>
      </form>
    `;

    App.modal.open(
      esEdicion ? 'Editar Tipo de Mantenimiento' : 'Nuevo Tipo de Mantenimiento',
      html,
      () => _guardar(esEdicion ? tipo.id : null)
    );
  }

  async function _guardar(id) {
    const form = document.getElementById('form-tipo');
    if (!form.checkValidity()) { form.reportValidity(); return false; }

    const data = {
      nombre:      form.nombre.value.trim(),
      descripcion: form.descripcion.value.trim() || null,
    };

    try {
      if (id) {
        await Api.tipos.actualizar(id, data);
        App.toast.success('Tipo actualizado correctamente');
      } else {
        await Api.tipos.crear(data);
        App.toast.success('Tipo creado correctamente');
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
      const tipo = await Api.tipos.obtener(id);
      abrirFormulario(tipo);
    } catch (e) {
      App.toast.error('Error al cargar tipo: ' + e.message);
    }
  }

  // ── Eliminar ──────────────────────────────────────────
  function eliminar(id, nombre) {
    App.confirm(
      `¿Eliminar el tipo "${nombre}"?`,
      async () => {
        try {
          await Api.tipos.eliminar(id);
          App.toast.success('Tipo eliminado');
          await cargar();
        } catch (e) {
          App.toast.error('Error al eliminar: ' + e.message);
        }
      }
    );
  }

  function getLista() { return _lista; }

  function _esc(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  return { init, cargar, editar, eliminar, getLista, abrirFormulario };
})();
