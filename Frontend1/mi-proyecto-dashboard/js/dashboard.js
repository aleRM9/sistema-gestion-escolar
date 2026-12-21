/**
 * ==========================================================================
 * DASHBOARD.JS - Interactividad de Datos, Filtros en Vivo y Notificaciones
 * ==========================================================================
 */

const Dashboard = (() => {
    /**
     * Muestra una notificación emergente tipo Toast limpia (Flat Design)
     * @param {string} message - Texto del mensaje
     * @param {string} type - Tipo de notificación ('info', 'success', 'warning')
     */
    const showToast = (message, type = 'info') => {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        
        let icon = 'ℹ️';
        if (type === 'success') icon = '✅';
        if (type === 'warning') icon = '⚠️';

        toast.innerHTML = `<span>${icon}</span> <span>${message}</span>`;
        container.appendChild(toast);

        // Remover automáticamente a los 3 segundos
        setTimeout(() => {
            toast.classList.add('toast-hiding');
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 250);
        }, 3000);
    };

    /**
     * Inicializa el filtro en tiempo real en la barra de búsqueda
     */
    const initSearch = () => {
        const searchInput = document.querySelector('.search-input');
        const statRows = document.querySelectorAll('.stat-row');
        const dailyRows = document.querySelectorAll('.daily-stat-row');

        if (!searchInput) return;

        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();

            // Filtrar filas de estadísticas
            statRows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(query)) {
                    row.style.display = 'grid';
                } else {
                    row.style.display = 'none';
                }
            });

            // Filtrar filas de resumen diario
            dailyRows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(query)) {
                    row.style.display = 'flex';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    };

    /**
     * Inicializa eventos de clics en los botones de las tarjetas
     */
    const initCardActions = () => {
        const cardButtons = document.querySelectorAll('.card-btn');
        cardButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                const action = button.getAttribute('data-action');
                const card = button.closest('.card');
                const title = card ? card.querySelector('.card-title').textContent : 'Métrica';

                showToast(`Abriendo módulo de ${title}...`, 'info');
            });
        });

        // Enlace del reporte completo
        const reportLink = document.getElementById('link-reporte');
        if (reportLink) {
            reportLink.addEventListener('click', (e) => {
                e.preventDefault();
                showToast('Generando reporte institucional completo en PDF/Excel...', 'success');
            });
        }

        // Botón de notificaciones
        const notifBtn = document.getElementById('notif-btn');
        if (notifBtn) {
            notifBtn.addEventListener('click', () => {
                const dot = notifBtn.querySelector('.notification-dot');
                if (dot) dot.style.display = 'none';
                showToast('Tienes 3 avisos pendientes de secretaría académica', 'info');
            });
        }
    };

    /**
     * Animación sutil de números al cargar las tarjetas
     */
    const animateMetrics = () => {
        const metricValues = document.querySelectorAll('.card-value[data-count]');
        
        metricValues.forEach(elem => {
            const target = parseFloat(elem.getAttribute('data-count'));
            const suffix = elem.getAttribute('data-suffix') || '';
            const isDecimal = target % 1 !== 0;
            const duration = 1000; // 1 segundo
            const startTime = performance.now();

            const updateNumber = (currentTime) => {
                const elapsed = currentTime - startTime;
                const progress = Math.min(elapsed / duration, 1);
                // Función de aceleración suave (easeOutQuad)
                const easeOut = 1 - (1 - progress) * (1 - progress);
                const currentVal = target * easeOut;

                if (isDecimal) {
                    elem.textContent = currentVal.toFixed(1) + suffix;
                } else if (target > 1000) {
                    elem.textContent = Math.round(currentVal).toLocaleString('es-ES') + suffix;
                } else {
                    elem.textContent = Math.round(currentVal) + suffix;
                }

                if (progress < 1) {
                    requestAnimationFrame(updateNumber);
                }
            };

            requestAnimationFrame(updateNumber);
        });
    };

    /**
     * Inicialización del módulo
     */
    const init = () => {
        initSearch();
        initCardActions();
        animateMetrics();
    };

    return {
        init,
        showToast
    };
})();

// Auto-inicializar al cargar el DOM
document.addEventListener('DOMContentLoaded', () => {
    Dashboard.init();
});
