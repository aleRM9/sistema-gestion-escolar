/**
 * ==========================================================================
 * SIDEBAR.JS - Lógica del Menú Lateral (Colapso, Modo Móvil y Persistencia)
 * ==========================================================================
 */

const Sidebar = (() => {
    // Referencias a los elementos del DOM
    let toggleBtn = null;
    let mobileToggleBtn = null;
    let sidebar = null;
    let overlay = null;

    /**
     * Inicializa los listeners y recupera el estado guardado
     */
    const init = () => {
        toggleBtn = document.getElementById('toggle-btn');
        mobileToggleBtn = document.getElementById('mobile-toggle-btn');
        sidebar = document.getElementById('sidebar');
        overlay = document.getElementById('sidebar-overlay');

        if (!sidebar) return;

        // Recuperar estado colapsado previo en desktop (localStorage)
        const isCollapsed = localStorage.getItem('liceo_sidebar_collapsed') === 'true';
        if (isCollapsed && window.innerWidth > 900) {
            sidebar.classList.add('collapsed');
        }

        // Listener para el botón principal de alternar (Escritorio)
        if (toggleBtn) {
            toggleBtn.addEventListener('click', handleDesktopToggle);
        }

        // Listener para el botón de menú móvil en el header
        if (mobileToggleBtn) {
            mobileToggleBtn.addEventListener('click', openMobileSidebar);
        }

        // Listener para cerrar al hacer clic en el fondo oscurecido
        if (overlay) {
            overlay.addEventListener('click', closeMobileSidebar);
        }

        // Listener para tecla Escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && sidebar.classList.contains('mobile-open')) {
                closeMobileSidebar();
            }
        });

        // Limpiar estado móvil al redimensionar ventana hacia escritorio
        window.addEventListener('resize', handleResize);
    };

    /**
     * Alterna el estado colapsado en pantallas de escritorio
     */
    const handleDesktopToggle = () => {
        if (window.innerWidth <= 900) {
            // En móvil, este botón puede cerrar el menú si está abierto
            closeMobileSidebar();
        } else {
            sidebar.classList.toggle('collapsed');
            const isCollapsed = sidebar.classList.contains('collapsed');
            localStorage.setItem('liceo_sidebar_collapsed', isCollapsed);
        }
    };

    /**
     * Abre el menú en pantallas móviles
     */
    const openMobileSidebar = () => {
        sidebar.classList.add('mobile-open');
        if (overlay) overlay.classList.add('active');
        document.body.style.overflow = 'hidden'; // Evita scroll de fondo
    };

    /**
     * Cierra el menú en pantallas móviles
     */
    const closeMobileSidebar = () => {
        sidebar.classList.remove('mobile-open');
        if (overlay) overlay.classList.remove('active');
        document.body.style.overflow = '';
    };

    /**
     * Ajusta clases al redimensionar
     */
    const handleResize = () => {
        if (window.innerWidth > 900 && sidebar.classList.contains('mobile-open')) {
            closeMobileSidebar();
        }
    };

    return {
        init,
        openMobile: openMobileSidebar,
        closeMobile: closeMobileSidebar
    };
})();

// Auto-inicializar al cargar el DOM
document.addEventListener('DOMContentLoaded', () => {
    Sidebar.init();
});
