// ==========================================================================
// ESTUDIANTES.JS - Lógica de la Gestión de Estudiantes (Filtros y Nuevo Alumno)
// ==========================================================================

// 1. Elementos del Modal
const modalNuevoEstudiante = document.getElementById('modal-estudiante');
const btnAbrirModal = document.getElementById('btn-nuevo-estudiante');
const btnCerrarModal = document.getElementById('btn-cerrar-modal');
const btnCancelarModal = document.getElementById('btn-cancelar-modal');
const formEstudiante = document.getElementById('form-nuevo-estudiante');

// Función para abrir el modal
function abrirModal() {
    if (modalNuevoEstudiante) {
        modalNuevoEstudiante.classList.add('active');
        document.body.style.overflow = 'hidden'; // Evita scroll
    }
}

// Función para cerrar el modal
function cerrarModal() {
    if (modalNuevoEstudiante) {
        modalNuevoEstudiante.classList.remove('active');
        document.body.style.overflow = '';
    }
}

// Eventos de apertura y cierre
if (btnAbrirModal) btnAbrirModal.addEventListener('click', abrirModal);
if (btnCerrarModal) btnCerrarModal.addEventListener('click', cerrarModal);
if (btnCancelarModal) btnCancelarModal.addEventListener('click', cerrarModal);

// Cerrar si se hace clic fuera de la tarjeta del modal
if (modalNuevoEstudiante) {
    modalNuevoEstudiante.addEventListener('click', function(e) {
        if (e.target === modalNuevoEstudiante) {
            cerrarModal();
        }
    });
}

// 2. Filtros de la Tabla (por Curso y por Estado)
const selectCurso = document.getElementById('filtro-curso');
const selectEstado = document.getElementById('filtro-estado');

function aplicarFiltros() {
    const cursoSeleccionado = selectCurso ? selectCurso.value.toLowerCase() : 'todos';
    const estadoSeleccionado = selectEstado ? selectEstado.value.toLowerCase() : 'todos';
    const filas = document.querySelectorAll('#tabla-estudiantes-body tr');

    filas.forEach(function(fila) {
        const cursoFila = fila.getAttribute('data-curso') ? fila.getAttribute('data-curso').toLowerCase() : '';
        const estadoFila = fila.getAttribute('data-estado') ? fila.getAttribute('data-estado').toLowerCase() : '';

        const coincideCurso = (cursoSeleccionado === 'todos' || cursoFila.includes(cursoSeleccionado));
        const coincideEstado = (estadoSeleccionado === 'todos' || estadoFila.includes(estadoSeleccionado));

        if (coincideCurso && coincideEstado) {
            fila.style.display = '';
        } else {
            fila.style.display = 'none';
        }
    });
}

if (selectCurso) selectCurso.addEventListener('change', aplicarFiltros);
if (selectEstado) selectEstado.addEventListener('change', aplicarFiltros);

// 3. Agregar un Nuevo Estudiante a la Tabla
if (formEstudiante) {
    formEstudiante.addEventListener('submit', function(e) {
        e.preventDefault();

        // Obtenemos los valores escritos
        const nombre = document.getElementById('campo-nombre').value.trim();
        const codigo = document.getElementById('campo-codigo').value.trim() || 'EST-2026-' + Math.floor(1000 + Math.random() * 9000);
        const curso = document.getElementById('campo-curso').value;
        const seccion = document.getElementById('campo-seccion').value;
        const estado = document.getElementById('campo-estado').value;
        const apoderado = document.getElementById('campo-apoderado').value.trim();

        if (!nombre) {
            mostrarNotificacion('Por favor ingresa el nombre del estudiante', '⚠️');
            return;
        }

        // Obtener iniciales para el avatar
        const iniciales = nombre.split(' ').map(p => p[0]).join('').substring(0, 2).toUpperCase();

        // Color del badge según estado
        let badgeClase = 'badge-success';
        if (estado === 'Becado') badgeClase = 'badge-info';
        if (estado === 'En Observación') badgeClase = 'badge-warning';

        // Crear la nueva fila HTML
        const tablaBody = document.getElementById('tabla-estudiantes-body');
        const nuevaFila = document.createElement('tr');
        nuevaFila.setAttribute('data-curso', curso.toLowerCase());
        nuevaFila.setAttribute('data-estado', estado.toLowerCase());

        nuevaFila.innerHTML = `
            <td>
                <div class="user-cell">
                    <div class="table-avatar">${iniciales}</div>
                    <div class="user-cell-info">
                        <span class="user-cell-name">${nombre}</span>
                        <span class="user-cell-sub">${codigo} • Tutor: ${apoderado || 'No asignado'}</span>
                    </div>
                </div>
            </td>
            <td><strong>${curso} - Sec. ${seccion}</strong></td>
            <td>98.0%</td>
            <td><strong>-</strong></td>
            <td>
                <span class="badge ${badgeClase}">
                    <span class="badge-dot"></span> ${estado}
                </span>
            </td>
            <td>
                <button class="btn btn-outline" style="padding: 4px 10px; font-size: 0.8rem;" onclick="mostrarNotificacion('Abriendo expediente de ${nombre}', '📁')">Ver Ficha</button>
            </td>
        `;

        // Insertar al inicio de la tabla
        tablaBody.insertBefore(nuevaFila, tablaBody.firstChild);

        // Limpiar formulario y cerrar modal
        formEstudiante.reset();
        cerrarModal();

        // Notificación de éxito
        mostrarNotificacion(`Estudiante ${nombre} registrado con éxito`, '✅');
    });
}

// 4. Botón de Exportar a Excel
const btnExportar = document.getElementById('btn-exportar');
if (btnExportar) {
    btnExportar.addEventListener('click', function() {
        mostrarNotificacion('Exportando listado de estudiantes a formato Excel...', '📥');
    });
}

