# 📘 Manual Integral de Frontend: Panel Liceo (Flat Design 2.0)

Bienvenido a la guía completa de desarrollo y arquitectura del panel administrativo **Liceo**. Este documento está diseñado para que cualquier persona, sin importar su nivel de experiencia previa en desarrollo web, pueda entender **exactamente cómo funciona cada archivo**, cómo se conectan entre sí y cómo modificarlo con total libertad y seguridad.

---

## 📑 Tabla de Contenidos
1. [Los Fundamentos: ¿Cómo funciona la Web? (Lo más mínimo)](#1-los-fundamentos-cómo-funciona-la-web-lo-más-mínimo)
2. [El Estilo Visual: ¿Qué es Flat Design 2.0?](#2-el-estilo-visual-qué-es-flat-design-20)
3. [El Mapa del Proyecto: Estructura de Carpetas](#3-el-mapa-del-proyecto-estructura-de-carpetas)
4. [La Conexión: ¿Cómo se comunican los archivos entre sí?](#4-la-conexión-cómo-se-comunican-los-archivos-entre-sí)
5. [Desglose Archivo por Archivo (Línea por Línea)](#5-desglose-archivo-por-archivo)
   - 5.1 [`index.html`](#51-indexhtml-el-esqueleto)
   - 5.2 [`css/base.css`](#52-cssbasecss-el-adn-de-los-estilos)
   - 5.3 [`css/layout.css`](#53-csslayoutcss-la-estructura-de-las-habitaciones)
   - 5.4 [`css/sidebar.css`](#54-csssidebarcss-el-menú-lateral-bicapa)
   - 5.5 [`css/header.css`](#55-cssheadercss-la-barra-superior)
   - 5.6 [`css/components.css`](#56-csscomponentscss-las-tarjetas-y-tablas)
   - 5.7 [`js/sidebar.js`](#57-jssidebarjs-el-control-del-menú)
   - 5.8 [`js/dashboard.js`](#58-jsdashboardjs-búsqueda-y-notificaciones)
   - 5.9 [`js/main.js`](#59-jsmainjs-el-coordinador-general)
6. [Recetas Rápidas: ¿Cómo modificar cosas comunes?](#6-recetas-rápidas-cómo-modificar-cosas-comunes)
7. [Glosario de Términos para Principiantes](#7-glosario-de-términos-para-principiantes)

---

## 1. Los Fundamentos: ¿Cómo funciona la Web? (Lo más mínimo)

Todo sitio o panel web en el mundo funciona gracias a un trío de tecnologías que trabajan en equipo:

```mermaid
flowchart LR
    HTML["🦴 HTML\n(Estructura y Textos)"] --> Browser["🌐 NAVEGADOR WEB\n(Renderiza la Pantalla)"]
    CSS["🎨 CSS\n(Colores, Formas y Posición)"] --> Browser
    JS["⚡ JAVASCRIPT\n(Cerebro, Clics e Interacción)"] --> Browser
```

1. **HTML (`.html`) = El Esqueleto y el Contenido.**
   - Dice qué cosas existen en la página: *"Aquí hay un botón"*, *"Aquí hay un título"*, *"Aquí hay un menú"*.
   - **No le importa el color ni el tamaño**, solo define la existencia de los elementos.
2. **CSS (`.css`) = La Apariencia y la Ropa.**
   - Dice cómo se ven los elementos: *"Ese botón debe ser azul, con esquinas redondeadas y letras blancas"*, *"El menú debe estar pegado a la izquierda"*.
3. **JavaScript (`.js`) = El Cerebro y los Músculos.**
   - Dice qué pasa cuando el usuario interactúa: *"Cuando hagan clic en este botón, colapsa el menú lateral"*, *"Cuando escriban en el buscador, filtra las filas de la tabla"*.

---

## 2. El Estilo Visual: ¿Qué es Flat Design 2.0?

Este proyecto utiliza **Flat Design 2.0 (Clean UI)**. A diferencia del diseño plano antiguo (que era completamente plano y sin vida), la versión 2.0 se caracteriza por:
- **Fondos limpios y claros:** Fondo gris-azulado suave (`#f3f6fa`) y tarjetas blancas puras (`#ffffff`).
- **Sombras suaves (Soft Shadows):** Las tarjetas parecen flotar suavemente sobre el fondo mediante sombras difusas y casi imperceptibles (`rgba(15, 23, 42, 0.05)`).
- **Esquinas redondeadas:** Bordes con radios de 12px a 20px que transmiten modernidad y amabilidad.
- **Micro-interacciones:** Al pasar el cursor sobre una tarjeta (`:hover`), esta se eleva levemente 2 píxeles (`translateY(-2px)`).
- **Iconos vectoriales en pastillas suaves:** Iconos limpios encerrados en cajas con fondos tenues (ej. azul clarito `#f0f5ff`).

---

## 3. El Mapa del Proyecto: Estructura de Carpetas

En lugar de tener un archivo gigante de miles de líneas que nadie puede entender, dividimos el proyecto de forma **modular**:

```text
Frontend/
│
├── index.html            <-- Página principal (El esqueleto)
│
├── css/                  <-- Carpeta con todo el diseño
│   ├── base.css          <-- Variables de color, fuentes y reseteos
│   ├── layout.css        <-- Estructura general (Sidebar a la izq, contenido a la der)
│   ├── sidebar.css       <-- Estilos exclusivos del menú lateral
│   ├── header.css        <-- Estilos exclusivos de la barra superior
│   └── components.css    <-- Estilos de tarjetas, tablas, botones y badges
│
└── js/                   <-- Carpeta con la inteligencia/interactividad
    ├── sidebar.js        <-- Abrir, cerrar y colapsar el menú
    ├── dashboard.js      <-- Búsqueda en tiempo real y notificaciones
    └── main.js           <-- Navegación activa y coordinación general
```

---

## 4. La Conexión: ¿Cómo se comunican los archivos entre sí?

Esta es la parte más importante para entender el sistema:

### A. ¿Cómo sabe el HTML qué estilos CSS usar?
En el archivo `index.html`, dentro de la etiqueta `<head>`, hay 5 líneas mágicas llamadas `<link>`:

```html
<!-- index.html vincula sus hojas de estilo en este orden exacto -->
<link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/layout.css">
<link rel="stylesheet" href="css/sidebar.css">
<link rel="stylesheet" href="css/header.css">
<link rel="stylesheet" href="css/components.css">
```
> **⚠️ ¿Por qué importa el orden?**  
> El navegador lee de arriba a abajo en cascada (Cascade Style Sheets). `base.css` va primero porque crea las variables de colores. Si pusieras `components.css` antes de `base.css`, las tarjetas no sabrían de qué color es la variable `--primary`!

### B. ¿Cómo sabe el CSS a qué elemento del HTML debe darle color?
Mediante **Clases (`.`)** e **Identificadores (`#`)**:
- En el HTML escribes: `<div class="card">`
- En el CSS escribes: `.card { background-color: white; border-radius: 16px; }`
- Cada vez que el navegador ve `class="card"`, le aplica esas reglas.

### C. ¿Cómo sabe el JavaScript qué botón fue presionado?
En el fondo del archivo `index.html`, antes de que cierre `</body>`, se importan los scripts:

```html
<script src="js/sidebar.js"></script>
<script src="js/dashboard.js"></script>
<script src="js/main.js"></script>
```

Y en el archivo `js/sidebar.js`, JavaScript busca en el HTML un elemento con un `id` único:
```javascript
// Busca en el HTML el botón con id="toggle-btn"
const botonAlternar = document.getElementById('toggle-btn');

// Y le dice: "Cuando te hagan clic, ejecuta esta función"
botonAlternar.addEventListener('click', alternarMenuEscritorio);
```

---

## 5. Desglose Archivo por Archivo

### 5.1 `index.html` (El Esqueleto)
Se divide en dos grandes bloques dentro de un contenedor padre llamado `.app-container`:

```mermaid
graph TD
    AppContainer[".app-container (Cuerpo Completo)"]
    AppContainer --> Sidebar["aside.sidebar (Menú Lateral Izquierdo)"]
    AppContainer --> MainContent["main.main-content (Área de Contenido Derecha)"]
    
    Sidebar --> SidebarHeader[".sidebar-header (Botón ☰ y Logo 'Liceo')"]
    Sidebar --> SidebarMenu[".sidebar-menu (Lista de Enlaces: Inicio, Estudiantes...)"]
    
    MainContent --> TopHeader["header.top-header (Buscador, Campana, Perfil)"]
    MainContent --> DashboardBody[".dashboard-body (Contenido Real)"]
    
    DashboardBody --> MetricsGrid[".metrics-grid (3 Tarjetas de Arriba)"]
    DashboardBody --> AnalyticsGrid[".analytics-grid (2 Tarjetas de Abajo)"]
```

- **Líneas 23-132 (`<aside class="sidebar">`):** Todo lo que vive en la columna izquierda. Cada opción es un `<li>` con un icono SVG vectorial y un texto en una etiqueta `<span>`.
- **Líneas 137-184 (`<header class="top-header">`):** La barra superior pegada arriba (`position: sticky`). Tiene el campo de búsqueda `<input class="search-input">`, botones de acción y la foto de perfil.
- **Líneas 187-320 (`<div class="dashboard-body">`):** La zona de trabajo donde se dibujan las tarjetas.

---

### 5.2 `css/base.css` (El ADN de los Estilos)
Aquí se definen las **Variables CSS** en el bloque `:root`. Una variable es como una etiqueta con un valor que puedes reutilizar en todo el proyecto:

```css
:root {
    --bg-main: #f3f6fa;          /* El color de fondo de toda la página */
    --primary: #3b82f6;          /* El azul corporativo principal */
    --primary-hover: #2563eb;    /* El azul más oscuro cuando pasas el ratón */
    --text-primary: #1e293b;     /* El color gris oscuro de los títulos */
    --radius-xl: 20px;           /* Qué tan redondas son las tarjetas */
}
```
> **💡 ¿Por qué es genial?**  
> Si mañana decides que el Liceo ya no es azul, sino verde esmeralda (`#10b981`), **solo cambias `--primary: #10b981;` en este archivo** y ¡automáticamente cambian todos los botones, enlaces y badges del sistema!

---

### 5.3 `css/layout.css` (La Estructura de las Habitaciones)
Define cómo se ubican las dos columnas principales mediante **Flexbox**:
- `.app-container { display: flex; }`: Coloca el sidebar y el contenido principal **uno al lado del otro** horizontalmente.
- `.main-content { flex: 1; }`: Le dice al contenido principal que se estire para ocupar todo el espacio sobrante de la pantalla.
- `.sidebar-overlay`: Es una cortina oscura semitransparente que se activa en celulares cuando el menú se abre para tapar el contenido de fondo.

---

### 5.4 `css/sidebar.css` (El Menú Lateral Bicapa)
Este archivo logra el efecto visual idéntico a la imagen original (`Front principal.jpeg`):

```css
.sidebar {
    width: 260px;
    background: linear-gradient(
        to right,
        #1a2b49 68px,   /* Primeros 68 píxeles: color azul marino oscuro */
        #ffffff 68px    /* Desde el píxel 68 en adelante: color blanco */
    );
}
```
- **¿Por qué tiene un gradiente de dos colores?**  
  Porque los iconos viven sobre la franja oscura de 68px y los nombres de las secciones viven sobre la parte blanca.
- **¿Qué pasa cuando se colapsa (`.sidebar.collapsed`)?**  
  El ancho (`width`) cambia de `260px` a solo `68px`. El texto blanco se oculta y solo queda visible la columna azul marino con los iconos centrados.

---

### 5.5 `css/header.css` (La Barra Superior)
- Mantiene una altura fija de `72px` y se queda fija arriba al bajar con el scroll (`position: sticky; top: 0;`).
- El buscador `.search-box` tiene un efecto donde al hacer clic adentro (`:focus-within`), su borde se ilumina de azul y proyecta un anillo suave:
  ```css
  .search-box:focus-within {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
  }
  ```

---

### 5.6 `css/components.css` (Tarjetas, Estadísticas y Botones)
Este archivo da vida a las cajas de contenido:
1. **`.card`:** La tarjeta base blanca con esquinas redondeadas (`border-radius: 20px`) y sombra suave (`box-shadow`).
2. **`.metrics-grid`:** Utiliza `display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px;` para repartir las 3 tarjetas superiores en 3 columnas iguales automáticamente.
3. **`.card-icon-badge`:** El cuadro redondeado de 48x48px con fondo azul suave que aloja al icono superior derecho.
4. **`.stat-row`:** Cada fila de estadísticas usa una cuadrícula de 4 columnas (`grid-template-columns: 2fr 1fr 1.5fr 1fr;`) para que los números siempre queden perfectamente alineados uno debajo del otro, como en una hoja de Excel.
5. **`.toast`:** La notificación flotante que aparece abajo a la derecha con animación de entrada (`animation: toastSlideIn`).

---

### 5.7 `js/sidebar.js` (El Control del Menú)
Este archivo solo tiene 4 funciones muy sencillas:
1. `alternarMenuEscritorio()`: Le agrega o quita la clase `.collapsed` al menú para encogerlo o agrandarlo.
2. `abrirMenuMovil()`: En celulares, le agrega `.mobile-open` para que el menú salga desde la izquierda.
3. `cerrarMenuMovil()`: Cierra el menú móvil y quita el fondo oscuro.
4. Escucha la tecla **Escape** para que si un usuario en celular presiona Escape, el menú se cierre solo.

---

### 5.8 `js/dashboard.js` (Búsqueda y Notificaciones)
Contiene la interactividad del contenido:
1. `mostrarNotificacion(mensaje, icono)`: Crea un cuadro negro flotante abajo a la derecha con el texto que le pases, y programa un reloj (`setTimeout`) para destruirlo después de 3 segundos (3000ms).
2. **El Buscador:** Escucha el evento `input` (cada vez que presionas una tecla). Toma el texto escrito, lo convierte a minúsculas (`toLowerCase()`) y revisa cada fila. Si la fila no contiene la palabra, le aplica `style.display = 'none'` (se oculta instantáneamente). Si la contiene, la vuelve a mostrar.
3. **Los Botones:** Al hacer clic en los botones de las tarjetas, lanzan una notificación diciendo a qué sección estás ingresando.

---

### 5.9 `js/main.js` (El Coordinador General)
1. Escucha los clics en cada opción del menú lateral (`.sidebar-menu li a`).
2. Quita la clase `.active` de la opción anterior y se la pone a la nueva para que quede resaltada con el fondo gris/azul.
3. Si el usuario hace clic en **"Cerrar Sesión"**, intercepta el clic y muestra un aviso de cierre seguro.
4. Controla el clic en el avatar del usuario.

---

## 6. Recetas Rápidas: ¿Cómo modificar cosas comunes?

Aquí tienes ejemplos exactos de cómo cambiar lo que quieras:

### Receta 1: Cambiar el nombre del Liceo o el Logo
Abre [`index.html`](file:///c:/Users/gabri/Desktop/Frontend/index.html) y busca la línea 32:
```html
<!-- Cambia "Liceo" por el nombre de tu colegio o empresa -->
<h1 class="logo-text">Mi Colegio</h1>
```

---

### Receta 2: Cambiar los colores de todo el panel
Abre [`css/base.css`](file:///c:/Users/gabri/Desktop/Frontend/css/base.css) y busca las primeras líneas:
```css
:root {
    /* Cambia este código hexadecimal por el color que te guste */
    --primary: #10b981;        /* Si pones este código, todo se vuelve verde esmeralda */
    --primary-hover: #059669;  /* Verde oscuro para el hover */
}
```

---

### Receta 3: Modificar los números de una tarjeta de métrica
Abre [`index.html`](file:///c:/Users/gabri/Desktop/Frontend/index.html) y busca la sección `.metrics-grid`:
```html
<div class="card" data-metric="matriculados">
    <div class="card-header-top">
        <div class="card-info">
            <span class="card-title">Estudiantes Activos</span> <!-- Cambia el título -->
            <h3 class="card-value">1.540</h3>                  <!-- Cambia el número -->
        </div>
        <div class="card-icon-badge">👥</div>
    </div>
    <button class="card-btn">Ver Listado</button>              <!-- Cambia el texto del botón -->
</div>
```

---

### Receta 4: Agregar una nueva opción al menú lateral
Abre [`index.html`](file:///c:/Users/gabri/Desktop/Frontend/index.html), ve a `<ul class="sidebar-menu">` y copia/pega este bloque:
```html
<li data-section="biblioteca">
    <a href="biblioteca.html" title="Biblioteca">
        <span class="icon">📚</span>
        <span class="text">Biblioteca</span>
    </a>
</li>
```
¡Listo! Ya tienes una nueva opción con su icono y texto perfectamente alineada.

---

### Receta 5: Agregar una nueva fila a la tabla de estadísticas
Abre [`index.html`](file:///c:/Users/gabri/Desktop/Frontend/index.html), ve a `<div class="stats-list" id="stats-table">` y añade:
```html
<div class="stat-row">
    <div class="stat-col-main">
        <span class="stat-icon">🧪</span>
        <span>Laboratorios</span>
    </div>
    <strong class="stat-val-primary">12</strong>
    <span class="stat-label-sec">En uso</span>
    <span class="stat-val-sec">10</span>
</div>
```

---

## 7. Glosario de Términos para Principiantes

| Término | ¿Qué significa en lenguaje sencillo? |
| :--- | :--- |
| **DOM** *(Document Object Model)* | Es la representación que tiene el navegador del HTML en la memoria. Cuando JavaScript cambia un texto, está modificando el DOM. |
| **Selector (`.`, `#`)** | El punto (`.`) indica una **clase** (se puede repetir en muchos elementos). El numeral (`#`) indica un **ID** (debe ser único en toda la página). |
| **Flexbox** | Sistema de CSS para alinear cosas en una sola dirección: o en fila (horizontal) o en columna (vertical). |
| **CSS Grid** | Sistema de CSS para crear cuadrículas tipo tablero de ajedrez (filas y columnas a la vez). |
| **`:hover`** | Regla de CSS que se activa únicamente cuando el puntero del ratón está encima del elemento. |
| **`addEventListener`** | Función de JavaScript que se queda como un "guardia de seguridad" esperando a que ocurra un evento (un clic, una tecla, etc.) para reaccionar. |
| **`classList.toggle`** | Si el elemento tiene la clase, se la quita; si no la tiene, se la pone (como un interruptor de luz). |
| **Responsive (Móvil)** | La capacidad de la página de adaptarse automáticamente si se abre en un monitor gigante, una tablet o un celular. |

---

> **🎉 Consejo Final:**  
> No temas tocar el código ni hacer pruebas. Si cambias un color o un texto y guardas el archivo (`Ctrl + S`), al refrescar el navegador (`F5`) verás tus cambios de inmediato. ¡Esa es la belleza del desarrollo web frontend!

