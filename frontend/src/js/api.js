const URL_BASE_API = "http://localhost:8000"; // Enlace base para los endpoints de la API (backend)
const CLAVE_TOKEN = "sge_access_token"; // Nombre de la etiqueta de LocalStorage

// Error para respuestas HTTP no exitosas del backend
class ErrorAPI extends Error {
    constructor(estado, mensaje, data = null) {
        super(mensaje);
        this.name = "ErrorAPI";
        this.estado = estado;
        this.data = data;
    }
}

// Wrapper que centraliza cómo el frontend lee, guarda y borra el JWT asociado a CLAVE_TOKEN
const AlmacenamientoToken = {
    get: () => localStorage.getItem(CLAVE_TOKEN),
    set: (token) => localStorage.setItem(CLAVE_TOKEN, token),
    clear: () => localStorage.removeItem(CLAVE_TOKEN)
};