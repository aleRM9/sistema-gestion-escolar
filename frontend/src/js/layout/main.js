// ==========================================================================
// MAIN.JS - Navegación Principal y Coordinación General
// ==========================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('✅ Sistema Liceo listo para usar.');

    // 1. Manejo de clics en las opciones del Menú Lateral
    const enlacesDelMenu = document.querySelectorAll('.sidebar-menu li a');

    enlacesDelMenu.forEach(function(enlace) {
        enlace.addEventListener('click', function(evento) {
            const itemLista = enlace.parentElement;
            const seccion = itemLista.getAttribute('data-section');

            // Caso especial: Cerrar Sesión
            if (seccion === 'logout') {
                evento.preventDefault();
                mostrarNotificacion('Cerrando sesión de manera segura...', '🚪');
                return;
            }

            // Si es un enlace interno de demostración (#)
            if (enlace.getAttribute('href').startsWith('#')) {
                evento.preventDefault();

                // Quitamos la clase 'active' de todos y se la ponemos al seleccionado
                document.querySelectorAll('.sidebar-menu li').forEach(function(li) {
                    li.classList.remove('active');
                });
                itemLista.classList.add('active');

                // Mostramos un aviso con el nombre de la sección
                const nombreSeccion = itemLista.querySelector('.text').textContent;
                mostrarNotificacion('Navegando a: ' + nombreSeccion, '📌');

                // En celulares cerramos el menú al hacer clic
                if (window.innerWidth <= 900 && typeof cerrarMenuMovil === 'function') {
                    cerrarMenuMovil();
                }
            }
        });
    });

    // 2. Clic en el perfil del usuario (arriba a la derecha)
    const perfilUsuario = document.getElementById('user-profile-menu');

    if (perfilUsuario) {
        perfilUsuario.addEventListener('click', function() {
            mostrarNotificacion('Usuario: Gabriel A. | Rol: Administrador Liceo', '👤');
        });
    }
});
