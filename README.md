# TravelSmart 🧭

Sistema web de recomendación inteligente de viajes personalizados por Perú, desarrollado con un enfoque **multiparadigma** (imperativo/OO, funcional y lógico) en Python.

## Descripción general

El usuario ingresa sus preferencias de viaje (presupuesto, clima, duración, tipo de viaje, actividades y tipo de grupo) a través de un formulario web, y el sistema calcula y recomienda el destino turístico peruano que mejor se ajusta a su perfil, junto con 3 alternativas.

## Paradigmas aplicados

| Paradigma | Módulo | Descripción |
|---|---|---|
| **Imperativo / OO** | `app.py`, `controller.py` | Rutas Flask, manejo de eventos del usuario y flujo de la aplicación mediante la clase `TravelRecommendationController`. |
| **Funcional** | `processor.py` | Cálculo de puntuaciones y ranking de destinos usando funciones puras, `map()`, `filter()` y `reduce()`. |
| **Lógico** | `logic_rules.py` | Base de hechos y reglas de inferencia implementadas con **pyDatalog** (hechos por destino + reglas declarativas + consultas resueltas por el motor). |

## Estructura del proyecto

```
travelsmart/
├── app.py                  # Rutas Flask y endpoints API
├── controller.py           # Paradigma imperativo/OO - controlador principal
├── processor.py             # Paradigma funcional - scoring y ranking
├── logic_rules.py           # Paradigma lógico - hechos y reglas con pyDatalog
├── data.py                  # Base de conocimiento (11 destinos turísticos)
├── requirements.txt
├── templates/                # Vistas HTML (Jinja2)
│   ├── Index.html
│   ├── Formulario.html
│   ├── Recomendacion.html
│   └── About.html
└── static/                   # CSS, JS e imágenes
```

## Requisitos

- Python 3.11 o superior
- pip

## Instalación

1. Clonar o descargar el proyecto.
2. Crear un entorno virtual (recomendado):
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Linux / macOS
   ```
3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Ejecución

```bash
python app.py
```

Luego abrir en el navegador:

```
http://localhost:5000
```

## Flujo de uso

1. **Página principal** (`/`) — landing del sistema.
2. **Formulario** (`/formulario`) — el usuario ingresa sus preferencias (presupuesto, duración, tipo de viaje, clima, grupo, actividades).
3. **Recomendación** (`/recomendacion`) — se muestra el destino recomendado, su nivel de compatibilidad y 3 alternativas.
4. **Acerca de** (`/about`) — información sobre el sistema.

## Endpoints API

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/procesar-preferencias` | Valida y normaliza las preferencias del usuario. |
| POST | `/api/generar-recomendacion` | Genera la recomendación principal y alternativas. |
| GET | `/api/detalles-recomendacion` | Devuelve el detalle completo de la recomendación actual. |
| POST | `/api/nueva-busqueda` | Reinicia el sistema para una nueva búsqueda. |
| GET | `/api/estadisticas` | Devuelve estadísticas de uso del sistema. |

## Base de conocimiento

11 destinos turísticos peruanos: Cusco, Máncora, Huaraz, Arequipa, Puerto Maldonado, Iquitos, Chinchero, Puno, Nazca, Trujillo y Ayacucho. Cada destino cuenta con atributos de presupuesto, clima, duración ideal, tipo de viaje, actividades y tipo de grupo recomendado.

## Estructura del frontend

- `static/js/main.js` — lógica común a todas las páginas (navbar móvil, smooth scroll). Se carga en todos los templates antes del JS específico de cada página.
- `static/js/Index.js`, `About.js`, `Formulario.js`, `Recomendacion.js` — lógica particular de cada vista (partículas, tema oscuro/claro, envío del formulario, render de la recomendación).

## Autores

Proyecto académico — Curso de Lenguajes de Programación 2026-1.