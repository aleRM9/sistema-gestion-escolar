// ==========================================================================
// SIDEBAR.JS - Control del Menú Lateral (Simplificado y Fácil de Modificar)
// ==========================================================================

// 1. Obtenemos los elementos de la página que necesitamos
const botonAlternar = document.getElementById('toggle-btn');
const botonMenuMovil = document.getElementById('mobile-toggle-btn');
const menuLateral = document.getElementById('sidebar');
const fondoOscuro = document.getElementById('sidebar-overlay');

// 2. Función para colapsar o abrir el menú en computadoras de escritorio
function alternarMenuEscritorio() {
    if (window.innerWidth <= 900) {
        cerrarMenuMovil();
    } else {
        // Alterna la clase 'collapsed' que achica el menú a solo iconos
        menuLateral.classList.toggle('collapsed');
    }
}

// 3. Función para abrir el menú en celulares o pantallas pequeñas
function abrirMenuMovil() {
    menuLateral.classList.add('mobile-open');
    if (fondoOscuro) {
        fondoOscuro.classList.add('active');
    }
}

// 4. Función para cerrar el menú en celulares
function cerrarMenuMovil() {
    menuLateral.classList.remove('mobile-open');
    if (fondoOscuro) {
        fondoOscuro.classList.remove('active');
    }
}

// 5. Asignamos los eventos de clic a cada botón
if (botonAlternar) {
    botonAlternar.addEventListener('click', alternarMenuEscritorio);
}

if (botonMenuMovil) {
    botonMenuMovil.addEventListener('click', abrirMenuMovil);
}

if (fondoOscuro) {
    fondoOscuro.addEventListener('click', cerrarMenuMovil);
}

// 6. Si presionan la tecla Escape en el teclado, cerramos el menú móvil
document.addEventListener('keydown', function(evento) {
    if (evento.key === 'Escape') {
        cerrarMenuMovil();
    }
});
