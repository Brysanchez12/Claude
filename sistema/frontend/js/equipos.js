/**
 * equipos.js — Módulo de gestión de equipos
 */

const EquiposModule = (function () {

  let _lista = [];

  // ── Inicialización ───────────────────────────────────
  function init() {
    document.getElementById('btn-nuevo-equipo')
      .addEventListener('click', () => abrirFormulario(null));

    document.getElementById('buscar-equipo')
      .addEventListener('input', _debounce(cargar, 350));

    document.getElementById('filtro-estado-equipo')
      .addEventListener('change', cargar);
  }

  // ── Carga y renderizado ───────────────────────────────
  async function cargar() {
    const buscar = document.getElementById('buscar-equipo').value.trim();
    const estado = document.getElementById('filtro-estado-equipo').value;

    const params = {};
    if (buscar) params.buscar = buscar;
    if (estado) params.estado = estado;

    try {
      _lista = await Api.equipos.listar(params);
      _renderTabla(_lista);
    } catch (e) {
      App.toast.error('Error al cargar equipos: ' + e.message);
    }
  }

  function _renderTabla(lista) {
    const tbody = document.getElementById('body-equipos');

    if (!lista.length) {
      tbody.innerHTML = `
        <tr><td colspan="7" class="empty-row">
          <i class="fas fa-cogs"></i>
          No se encontraron equipos
        </td></tr>`;
      return;
    }

    tbody.innerHTML = lista.map(eq => `
      <tr>
        <td>${eq.id}</td>
        <td><strong>${_esc(eq.nombre)}</strong></td>
        <td><code>${_esc(eq.codigo)}</code></td>
        <td>${_esc(eq.ubicacion || '—')}</td>
        <td>${_badgeEstado(eq.estado)}</td>
        <td>${_formatDate(eq.fecha_registro)}</td>
        <td>
          <div class="actions-cell">
            <button class="btn-icon btn-hist" onclick="EquiposModule.verHistorial(${eq.id})"
              title="Ver historial">
              <i class="fas fa-history"></i>
            </button>
            <button class="btn-icon btn-edit" onclick="EquiposModule.editar(${eq.id})"
              title="Editar">
              <i class="fas fa-edit"></i>
            </button>
            <button class="btn-icon btn-delete" onclick="EquiposModule.eliminar(${eq.id}, '${_esc(eq.nombre)}')"
              title="Eliminar">
              <i class="fas fa-trash"></i>
            </button>
          </div>
        </td>
      </tr>
    `).join('');
  }

  function _badgeEstado(estado) {
    const labels = {
      activo: 'Activo',
      inactivo: 'Inactivo',
      en_mantenimiento: 'En mantenimiento',
    };
    return `<span class="badge badge-${estado}">${labels[estado] || estado}</span>`;
  }

  // ── Formulario ────────────────────────────────────────
  function abrirFormulario(equipo) {
    const esEdicion = equipo !== null;

    const html = `
      <form id="form-equipo" class="form-grid">
        <div class="form-group">
          <label>Nombre <span class="required">*</span></label>
          <input type="text" name="nombre" value="${esEdicion ? _esc(equipo.nombre) : ''}"
            placeholder="Ej: Compresor de aire" maxlength="100" required />
        </div>
        <div class="form-group">
          <label>Código / Serial <span class="required">*</span></label>
          <input type="text" name="codigo" value="${esEdicion ? _esc(equipo.codigo) : ''}"
            placeholder="Ej: EQ-001" maxlength="50" required />
        </div>
        <div class="form-group">
          <label>Ubicación</label>
          <input type="text" name="ubicacion" value="${esEdicion ? _esc(equipo.ubicacion || '') : ''}"
            placeholder="Ej: Planta 1 - Sector B" maxlength="200" />
        </div>
        <div class="form-group">
          <label>Estado <span class="required">*</span></label>
          <select name="estado">
            <option value="activo"           ${!esEdicion || equipo.estado === 'activo'           ? 'selected' : ''}>Activo</option>
            <option value="inactivo"         ${esEdicion && equipo.estado === 'inactivo'          ? 'selected' : ''}>Inactivo</option>
            <option value="en_mantenimiento" ${esEdicion && equipo.estado === 'en_mantenimiento'  ? 'selected' : ''}>En mantenimiento</option>
          </select>
        </div>
        <div class="form-group full">
          <label>Descripción</label>
          <textarea name="descripcion" placeholder="Descripción del equipo..." maxlength="500">${esEdicion ? _esc(equipo.descripcion || '') : ''}</textarea>
        </div>
      </form>
    `;

    App.modal.open(
      esEdicion ? 'Editar Equipo' : 'Nuevo Equipo',
      html,
      () => _guardar(esEdicion ? equipo.id : null)
    );
  }

  async function _guardar(id) {
    const form = document.getElementById('form-equipo');
    if (!form.checkValidity()) { form.reportValidity(); return false; }

    const data = {
      nombre:      form.nombre.value.trim(),
      codigo:      form.codigo.value.trim(),
      ubicacion:   form.ubicacion.value.trim() || null,
      estado:      form.estado.value,
      descripcion: form.descripcion.value.trim() || null,
    };

    try {
      if (id) {
        await Api.equipos.actualizar(id, data);
        App.toast.success('Equipo actualizado correctamente');
      } else {
        await Api.equipos.crear(data);
        App.toast.success('Equipo creado correctamente');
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
      const equipo = await Api.equipos.obtener(id);
      abrirFormulario(equipo);
    } catch (e) {
      App.toast.error('Error al cargar equipo: ' + e.message);
    }
  }

  // ── Eliminar ──────────────────────────────────────────
  function eliminar(id, nombre) {
    App.confirm(
      `¿Eliminar el equipo "${nombre}"? También se eliminarán todos sus mantenimientos.`,
      async () => {
        try {
          await Api.equipos.eliminar(id);
          App.toast.success('Equipo eliminado');
          await cargar();
        } catch (e) {
          App.toast.error('Error al eliminar: ' + e.message);
        }
      }
    );
  }

  // ── Ver historial (navegar a la sección) ──────────────
  function verHistorial(id) {
    App.navigate('historial');
    const sel = document.getElementById('select-equipo-historial');
    sel.value = id;
    HistorialModule.cargar(id);
  }

  // ── Helpers ───────────────────────────────────────────
  function getLista() { return _lista; }

  function _esc(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function _formatDate(iso) {
    if (!iso) return '—';
    return new Date(iso).toLocaleDateString('es-ES', {
      day: '2-digit', month: '2-digit', year: 'numeric'
    });
  }

  function _debounce(fn, ms) {
    let t;
    return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
  }

  return { init, cargar, editar, eliminar, verHistorial, getLista, abrirFormulario };
})();
