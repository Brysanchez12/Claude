/**
 * app.js — Punto de entrada principal
 * Controla navegación, modal, toasts, confirmaciones y dashboard.
 */

const App = {

  // ══════════════════════════════════════════
  // NAVEGACIÓN
  // ══════════════════════════════════════════
  navigate(section) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));

    const target = document.getElementById(`section-${section}`);
    if (target) target.classList.add('active');

    const navItem = document.querySelector(`.nav-item[data-section="${section}"]`);
    if (navItem) navItem.classList.add('active');

    const titles = {
      dashboard:      'Dashboard',
      equipos:        'Equipos',
      tipos:          'Tipos de Mantenimiento',
      mantenimientos: 'Mantenimientos',
      historial:      'Historial por Equipo',
    };
    document.getElementById('pageTitle').textContent = titles[section] || section;

    this._onSectionChange(section);
  },

  async _onSectionChange(section) {
    if (section === 'dashboard')      await this._loadDashboard();
    if (section === 'equipos')        await EquiposModule.cargar();
    if (section === 'tipos')          await TiposModule.cargar();
    if (section === 'mantenimientos') {
      await Promise.all([EquiposModule.cargar(), TiposModule.cargar()]);
      MantenimientosModule.poblarFiltros();
      await MantenimientosModule.cargar();
    }
    if (section === 'historial') {
      await EquiposModule.cargar();
      HistorialModule.poblarSelector();
    }
  },

  // ══════════════════════════════════════════
  // DASHBOARD
  // ══════════════════════════════════════════
  async _loadDashboard() {
    try {
      const stats = await Api.stats.get();
      document.getElementById('stat-total-equipos').textContent       = stats.total_equipos;
      document.getElementById('stat-equipos-activos').textContent     = stats.equipos_activos;
      document.getElementById('stat-total-mantenimientos').textContent = stats.total_mantenimientos;
      document.getElementById('stat-proximos').textContent            = stats.proximos_mantenimientos_30_dias;
    } catch (e) {
      console.warn('No se pudieron cargar estadísticas:', e.message);
    }

    await this._loadUltimosMantenimientos();
    await this._loadProximosMantenimientos();
  },

  async _loadUltimosMantenimientos() {
    const tbody = document.getElementById('body-ultimos-mantenimientos');
    try {
      const lista = await Api.mantenimientos.listar({ limit: 8 });
      if (!lista.length) {
        tbody.innerHTML = '<tr><td colspan="4" class="empty-row">Sin registros aún</td></tr>';
        return;
      }
      tbody.innerHTML = lista.map(m => `
        <tr>
          <td><strong>${_esc(m.equipo_nombre || '—')}</strong></td>
          <td>${_badgeTipo(m.tipo_nombre)}</td>
          <td>${_formatDate(m.fecha)}</td>
          <td>${_esc(m.tecnico_responsable)}</td>
        </tr>
      `).join('');
    } catch (e) {
      tbody.innerHTML = '<tr><td colspan="4" class="empty-row text-muted">Error al cargar</td></tr>';
    }
  },

  async _loadProximosMantenimientos() {
    const tbody = document.getElementById('body-proximos');
    try {
      const hoy    = new Date();
      const en30   = new Date(hoy); en30.setDate(en30.getDate() + 30);
      const desde  = hoy.toISOString().split('T')[0];
      const hasta  = en30.toISOString().split('T')[0];

      const lista = await Api.mantenimientos.listar({ fecha_desde: desde, fecha_hasta: hasta, limit: 50 });
      const proximos = lista.filter(m => m.proxima_fecha).sort((a, b) =>
        new Date(a.proxima_fecha) - new Date(b.proxima_fecha)
      ).slice(0, 8);

      if (!proximos.length) {
        tbody.innerHTML = '<tr><td colspan="3" class="empty-row">Sin próximos mantenimientos</td></tr>';
        return;
      }

      tbody.innerHTML = proximos.map(m => {
        const hoyMs  = new Date(); hoyMs.setHours(0,0,0,0);
        const prox   = new Date(m.proxima_fecha + 'T00:00:00');
        const dias   = Math.ceil((prox - hoyMs) / 86400000);
        const cls    = dias <= 7 ? 'dias-urgente' : dias <= 30 ? 'dias-proximo' : 'dias-ok';
        const label  = dias < 0 ? `Vencido (${Math.abs(dias)}d)` : dias === 0 ? 'Hoy' : `${dias} días`;

        return `
          <tr>
            <td><strong>${_esc(m.equipo_nombre || '—')}</strong></td>
            <td>${_formatDate(m.proxima_fecha)}</td>
            <td><span class="${cls}">${label}</span></td>
          </tr>
        `;
      }).join('');
    } catch (e) {
      tbody.innerHTML = '<tr><td colspan="3" class="empty-row text-muted">Error al cargar</td></tr>';
    }
  },

  // ══════════════════════════════════════════
  // MODAL
  // ══════════════════════════════════════════
  modal: {
    _onSave: null,

    open(title, contentHTML, onSave) {
      this._onSave = onSave;
      document.getElementById('modal-title').textContent = title;
      document.getElementById('modal-body').innerHTML   = contentHTML;
      document.getElementById('modalOverlay').style.display = 'flex';
    },

    close() {
      document.getElementById('modalOverlay').style.display = 'none';
      document.getElementById('modal-body').innerHTML = '';
      this._onSave = null;
    },

    async save() {
      if (!this._onSave) return;
      const btn = document.getElementById('btn-guardar-modal');
      btn.disabled = true;
      btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Guardando...';

      const ok = await this._onSave();

      btn.disabled = false;
      btn.innerHTML = '<i class="fas fa-save"></i> Guardar';

      if (ok !== false) this.close();
    },
  },

  // ══════════════════════════════════════════
  // CONFIRMACIÓN
  // ══════════════════════════════════════════
  _confirmCallback: null,

  confirm(message, onConfirm) {
    this._confirmCallback = onConfirm;
    document.getElementById('confirm-message').textContent = message;
    document.getElementById('confirmOverlay').style.display = 'flex';
  },

  // ══════════════════════════════════════════
  // TOASTS
  // ══════════════════════════════════════════
  toast: {
    show(message, type = 'info') {
      const icons = { success: 'check-circle', error: 'times-circle', warning: 'exclamation-triangle', info: 'info-circle' };
      const container = document.getElementById('toastContainer');

      const toast = document.createElement('div');
      toast.className = `toast toast-${type}`;
      toast.innerHTML = `<i class="fas fa-${icons[type] || 'info-circle'}"></i> ${message}`;
      container.appendChild(toast);

      setTimeout(() => {
        toast.classList.add('removing');
        setTimeout(() => toast.remove(), 300);
      }, 3500);
    },
    success: (msg) => App.toast.show(msg, 'success'),
    error:   (msg) => App.toast.show(msg, 'error'),
    warning: (msg) => App.toast.show(msg, 'warning'),
    info:    (msg) => App.toast.show(msg, 'info'),
  },

  // ══════════════════════════════════════════
  // INICIALIZACIÓN
  // ══════════════════════════════════════════
  init() {
    // Fecha en top-bar
    document.getElementById('currentDate').textContent =
      new Date().toLocaleDateString('es-ES', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });

    // Navegación
    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => {
        const section = item.dataset.section;
        if (section) App.navigate(section);
      });
    });

    // Toggle sidebar
    const sidebar  = document.getElementById('sidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    const isMobile = () => window.innerWidth <= 768;

    function closeSidebarMobile() {
      sidebar.classList.remove('open');
      backdrop.classList.remove('visible');
    }

    document.getElementById('toggleSidebar').addEventListener('click', () => {
      if (isMobile()) {
        const opening = !sidebar.classList.contains('open');
        sidebar.classList.toggle('open');
        backdrop.classList.toggle('visible', opening);
      } else {
        sidebar.classList.toggle('collapsed');
      }
    });

    backdrop.addEventListener('click', closeSidebarMobile);

    // Al navegar en móvil, cerrar el sidebar
    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => { if (isMobile()) closeSidebarMobile(); });
    });

    // Al redimensionar, limpiar estado inconsistente
    window.addEventListener('resize', () => {
      if (!isMobile()) closeSidebarMobile();
    });

    // Modal: cerrar
    document.getElementById('modalClose').addEventListener('click',         () => App.modal.close());
    document.getElementById('btn-cancelar-modal').addEventListener('click', () => App.modal.close());
    document.getElementById('btn-guardar-modal').addEventListener('click',  () => App.modal.save());

    // Cerrar modal al hacer clic fuera
    document.getElementById('modalOverlay').addEventListener('click', (e) => {
      if (e.target === document.getElementById('modalOverlay')) App.modal.close();
    });

    // Confirmación
    document.getElementById('btn-cancel-confirm').addEventListener('click', () => {
      document.getElementById('confirmOverlay').style.display = 'none';
      App._confirmCallback = null;
    });

    document.getElementById('btn-confirm-delete').addEventListener('click', async () => {
      document.getElementById('confirmOverlay').style.display = 'none';
      if (App._confirmCallback) {
        await App._confirmCallback();
        App._confirmCallback = null;
      }
    });

    document.getElementById('confirmOverlay').addEventListener('click', (e) => {
      if (e.target === document.getElementById('confirmOverlay')) {
        document.getElementById('confirmOverlay').style.display = 'none';
        App._confirmCallback = null;
      }
    });

    // Inicializar módulos
    EquiposModule.init();
    TiposModule.init();
    MantenimientosModule.init();
    HistorialModule.init();

    // Cargar vista inicial
    App.navigate('dashboard');
  },
};

// ── Helpers globales para templates inline ──────────────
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

function _badgeTipo(nombre) {
  if (!nombre) return '—';
  const lower = nombre.toLowerCase();
  let cls = 'badge-activo';
  if (lower.includes('preventivo')) cls = 'badge-preventivo';
  else if (lower.includes('correctivo')) cls = 'badge-correctivo';
  else if (lower.includes('predictivo')) cls = 'badge-predictivo';
  return `<span class="badge ${cls}">${_esc(nombre)}</span>`;
}

// Iniciar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => App.init());
