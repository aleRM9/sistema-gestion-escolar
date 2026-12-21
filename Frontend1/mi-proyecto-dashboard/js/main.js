/**
 * ==========================================================================
 * MAIN.JS - Punto de Entrada Principal y Coordinador de la Aplicación
 * ==========================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Liceo Dashboard Flat Design 2.0 inicializado con éxito.');

    // Manejo de la navegación activa en el menú lateral
    const menuItems = document.querySelectorAll('.sidebar-menu li');
    
    menuItems.forEach(item => {
        const link = item.querySelector('a');
        if (!link) return;

        link.addEventListener('click', (e) => {
            const section = item.getAttribute('data-section');

            // Caso especial: Cerrar Sesión
            if (section === 'logout') {
                e.preventDefault();
                if (window.Dashboard && window.Dashboard.showToast) {
                    Dashboard.showToast('Sesión finalizada. Redirigiendo...', 'warning');
                }
                return;
            }

            // Para los enlaces de navegación demo (evitar salto brusco de scroll #)
            e.preventDefault();

            // Cambiar clase activa visual
            menuItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');

            // Actualizar título dinámico en el área principal si aplica
            const sectionTitle = item.querySelector('.text').textContent;
            const mainTitle = document.querySelector('.dashboard-title');
            if (mainTitle && section !== 'inicio') {
                mainTitle.textContent = sectionTitle;
            } else if (mainTitle && section === 'inicio') {
                mainTitle.textContent = 'Dashboard';
            }

            // Notificación sutil
            if (window.Dashboard && window.Dashboard.showToast) {
                Dashboard.showToast(`Navegando a: ${sectionTitle}`, 'info');
            }

            // En dispositivos móviles, cerrar el sidebar tras elegir una opción
            if (window.innerWidth <= 900 && window.Sidebar && window.Sidebar.closeMobile) {
                Sidebar.closeMobile();
            }
        });
    });

    // Clic en el perfil de usuario
    const userProfile = document.getElementById('user-profile-menu');
    if (userProfile) {
        userProfile.addEventListener('click', () => {
            if (window.Dashboard && window.Dashboard.showToast) {
                Dashboard.showToast('Perfil de usuario: Gabriel A. (Administrador Liceo)', 'info');
            }
        });
    }
});
