// ==========================================================================
// DASHBOARD.JS - Búsqueda, Notificaciones e Interacciones de las Tarjetas
// ==========================================================================

// 1. Función para mostrar mensajes flotantes (Toast) en pantalla
function mostrarNotificacion(mensaje, icono = 'ℹ️') {
    const contenedor = document.getElementById('toast-container');
    if (!contenedor) return;

    // Creamos el elemento del mensaje
    const alerta = document.createElement('div');
    alerta.className = 'toast';
    alerta.innerHTML = `<span>${icono}</span> <span>${mensaje}</span>`;
    contenedor.appendChild(alerta);

    // Se borra automáticamente después de 3 segundos (3000 milisegundos)
    setTimeout(function() {
        alerta.remove();
    }, 3000);
}

// 2. Buscador en tiempo real: filtra las filas al escribir
const inputBuscador = document.querySelector('.search-input');

if (inputBuscador) {
    inputBuscador.addEventListener('input', function() {
        const textoBuscado = inputBuscador.value.toLowerCase().trim();
        const filas = document.querySelectorAll('.stat-row, .daily-stat-row, .data-table tbody tr');

        filas.forEach(function(fila) {
            const contenidoFila = fila.textContent.toLowerCase();
            // Si la fila contiene lo escrito, se muestra; si no, se oculta
            if (contenidoFila.includes(textoBuscado)) {
                fila.style.display = '';
            } else {
                fila.style.display = 'none';
            }
        });
    });
}

// 3. Evento para los botones de las tarjetas del Dashboard
const botonesTarjetas = document.querySelectorAll('.card-btn');

botonesTarjetas.forEach(function(boton) {
    boton.addEventListener('click', function() {
        const tarjeta = boton.closest('.card');
        const titulo = tarjeta ? tarjeta.querySelector('.card-title').textContent : 'Módulo';
        mostrarNotificacion('Accediendo a: ' + titulo, '🚀');
    });
});

// 4. Botón de la campana de notificaciones del Header
const botonNotificaciones = document.getElementById('notif-btn');

if (botonNotificaciones) {
    botonNotificaciones.addEventListener('click', function() {
        const puntoRojo = botonNotificaciones.querySelector('.notification-dot');
        if (puntoRojo) {
            puntoRojo.style.display = 'none'; // Ocultamos el puntito de aviso
        }
        mostrarNotificacion('Tienes 3 notificaciones del Liceo pendientes', '🔔');
    });
}

// 5. Enlace "Ver reporte completo"
const enlaceReporte = document.getElementById('link-reporte');

if (enlaceReporte) {
    enlaceReporte.addEventListener('click', function(e) {
        e.preventDefault();
        mostrarNotificacion('Generando reporte institucional completo...', '📊');
    });
}
