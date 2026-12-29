// ==========================================================================
// DOCENTES.JS - Gestión del Personal Docente (Filtros y Registro de Profesores)
// ==========================================================================

// 1. Elementos del Modal
const modalNuevoDocente = document.getElementById('modal-docente');
const btnAbrirModalDocente = document.getElementById('btn-nuevo-docente');
const btnCerrarModalDocente = document.getElementById('btn-cerrar-modal-docente');
const btnCancelarModalDocente = document.getElementById('btn-cancelar-modal-docente');
const formDocente = document.getElementById('form-nuevo-docente');

// Funciones para abrir y cerrar el modal
function abrirModalDocente() {
    if (modalNuevoDocente) {
        modalNuevoDocente.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function cerrarModalDocente() {
    if (modalNuevoDocente) {
        modalNuevoDocente.classList.remove('active');
        document.body.style.overflow = '';
    }
}

if (btnAbrirModalDocente) btnAbrirModalDocente.addEventListener('click', abrirModalDocente);
if (btnCerrarModalDocente) btnCerrarModalDocente.addEventListener('click', cerrarModalDocente);
if (btnCancelarModalDocente) btnCancelarModalDocente.addEventListener('click', cerrarModalDocente);

// Cerrar al hacer clic fuera del modal
if (modalNuevoDocente) {
    modalNuevoDocente.addEventListener('click', function(e) {
        if (e.target === modalNuevoDocente) {
            cerrarModalDocente();
        }
    });
}

// 2. Filtros de la Nómina Docente (por Departamento y por Jornada)
const selectDepto = document.getElementById('filtro-depto');
const selectJornada = document.getElementById('filtro-jornada');

function filtrarDocentes() {
    const deptoSeleccionado = selectDepto ? selectDepto.value.toLowerCase() : 'todos';
    const jornadaSeleccionada = selectJornada ? selectJornada.value.toLowerCase() : 'todos';
    const filas = document.querySelectorAll('#tabla-docentes-body tr');

    filas.forEach(function(fila) {
        const deptoFila = fila.getAttribute('data-depto') ? fila.getAttribute('data-depto').toLowerCase() : '';
        const jornadaFila = fila.getAttribute('data-jornada') ? fila.getAttribute('data-jornada').toLowerCase() : '';

        const coincideDepto = (deptoSeleccionado === 'todos' || deptoFila.includes(deptoSeleccionado));
        const coincideJornada = (jornadaSeleccionada === 'todos' || jornadaFila.includes(jornadaSeleccionada));

        if (coincideDepto && coincideJornada) {
            fila.style.display = '';
        } else {
            fila.style.display = 'none';
        }
    });
}

if (selectDepto) selectDepto.addEventListener('change', filtrarDocentes);
if (selectJornada) selectJornada.addEventListener('change', filtrarDocentes);

// 3. Registrar un Nuevo Docente
if (formDocente) {
    formDocente.addEventListener('submit', function(e) {
        e.preventDefault();

        const nombre = document.getElementById('campo-docente-nombre').value.trim();
        const depto = document.getElementById('campo-docente-depto').value;
        const materia = document.getElementById('campo-docente-materia').value.trim();
        const horas = document.getElementById('campo-docente-horas').value || '36';
        const jornada = document.getElementById('campo-docente-jornada').value;

        if (!nombre || !materia) {
            mostrarNotificacion('Por favor completa los campos obligatorios (*)', '⚠️');
            return;
        }

        const iniciales = nombre.split(' ').map(p => p[0]).join('').substring(0, 2).toUpperCase();

        const tablaBody = document.getElementById('tabla-docentes-body');
        const nuevaFila = document.createElement('tr');
        nuevaFila.setAttribute('data-depto', depto.toLowerCase());
        nuevaFila.setAttribute('data-jornada', jornada.toLowerCase());

        nuevaFila.innerHTML = `
            <td>
                <div class="user-cell">
                    <div class="table-avatar" style="background-color: #ecfdf5; color: #059669;">${iniciales}</div>
                    <div class="user-cell-info">
                        <span class="user-cell-name">${nombre}</span>
                        <span class="user-cell-sub">${materia} • Depto. ${depto}</span>
                    </div>
                </div>
            </td>
            <td><strong>${materia}</strong></td>
            <td>${horas} hrs / sem</td>
            <td>
                <span class="badge badge-info">
                    <span class="badge-dot"></span> ${jornada}
                </span>
            </td>
            <td>
                <span class="badge badge-success">
                    <span class="badge-dot"></span> Activo en Aula
                </span>
            </td>
            <td>
                <button class="btn btn-outline" style="padding: 4px 10px; font-size: 0.8rem;" onclick="mostrarNotificacion('Horario de ${nombre} cargado', '📅')">Ver Horario</button>
            </td>
        `;

        tablaBody.insertBefore(nuevaFila, tablaBody.firstChild);
        formDocente.reset();
        cerrarModalDocente();
        mostrarNotificacion(`Prof. ${nombre} añadido al equipo docente`, '✅');
    });
}

