/* ============================================
   Formulario.js
   Lógica específica de la página de Formulario.
   La navbar/menú móvil se maneja en main.js (no duplicar aquí).
   ============================================ */

const API_BASE = '/api';

document.addEventListener('DOMContentLoaded', function () {
    const form = document.querySelector('.form-container form');
    if (form) {
        form.addEventListener('submit', handleFormSubmit);
    }
});

async function handleFormSubmit(e) {
    e.preventDefault();

    const formData = new FormData(e.target);
    const preferences = {
        presupuesto: formData.get('presupuesto'),
        // OJO: 'duracion' viene del <select> como texto ("corta", "media", "larga",
        // "extensa"), NO es un número. Antes se le aplicaba parseInt() y como
        // "media" no es numérico, parseInt devolvía NaN -> JSON.stringify(NaN)
        // manda 'null' -> el backend explotaba con un 500 al hacer int(None).
        // Se envía el string tal cual; controller.py ya lo traduce a días.
        duracion: formData.get('duracion'),
        tipo_viaje: formData.get('tipo_viaje'),
        clima: formData.get('clima'),
        grupo: formData.get('grupo'),
        genero: formData.get('genero') || null,
        actividades: formData.getAll('actividades')
    };

    // Validar que todas las opciones requeridas estén seleccionadas
    if (!preferences.presupuesto || !preferences.duracion || !preferences.tipo_viaje || !preferences.clima || !preferences.grupo) {
        alert('⚠️ Por favor completa todas las opciones requeridas');
        return;
    }

    const submitBtn = document.querySelector('.btn-submit');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Procesando...';
    submitBtn.disabled = true;

    try {
        // Paso 1: Procesar preferencias
        const response1 = await fetch(`${API_BASE}/procesar-preferencias`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(preferences)
        });

        if (!response1.ok) {
            throw new Error(`Error: ${response1.status}`);
        }

        const data1 = await response1.json();
        if (!data1.success) {
            throw new Error(data1.error || 'Error al procesar preferencias');
        }

        // Paso 2: Generar recomendación
        const response2 = await fetch(`${API_BASE}/generar-recomendacion`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        if (!response2.ok) {
            throw new Error(`Error: ${response2.status}`);
        }

        const data2 = await response2.json();
        if (!data2.success) {
            throw new Error(data2.error || 'Error al generar recomendación');
        }

        submitBtn.innerHTML = '<i class="fas fa-check"></i> ¡Recomendación lista!';
        window.location.href = '/recomendacion';

    } catch (error) {
        console.error('❌ Error:', error);
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
        alert(`❌ Error: ${error.message}\n\nIntenta de nuevo o recarga la página.`);
    }
}

/* ===== PARTÍCULAS (fondo animado) ===== */
const canvas = document.getElementById('particles-canvas');
if (canvas) {
    const ctx = canvas.getContext('2d');
    let particles = [];
    let w, h;

    function resize() {
        w = canvas.width = window.innerWidth;
        h = canvas.height = window.innerHeight;
    }
    window.addEventListener('resize', resize);
    resize();

    class Particle {
        constructor() { this.reset(); }
        reset() {
            this.x = Math.random() * w;
            this.y = Math.random() * h;
            this.size = Math.random() * 3 + 1;
            this.speedX = (Math.random() - 0.5) * 0.5;
            this.speedY = (Math.random() - 0.5) * 0.5;
            this.opacity = Math.random() * 0.6 + 0.2;
        }
        update() {
            this.x += this.speedX;
            this.y += this.speedY;
            if (this.x < 0 || this.x > w || this.y < 0 || this.y > h) this.reset();
        }
        draw() {
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(108, 92, 231, ${this.opacity})`;
            ctx.fill();
        }
    }

    function initParticles(count = 100) {
        for (let i = 0; i < count; i++) particles.push(new Particle());
    }
    function animateParticles() {
        ctx.clearRect(0, 0, w, h);
        particles.forEach(p => { p.update(); p.draw(); });
        requestAnimationFrame(animateParticles);
    }
    initParticles(120);
    animateParticles();
}

/* ===== TEMA OSCURO/CLARO (con localStorage) ===== */
const themeToggle = document.getElementById('theme-toggle');
if (themeToggle) {
    const icon = themeToggle.querySelector('i');
    const savedTheme = localStorage.getItem('theme') || 'light';

    if (savedTheme === 'dark') {
        document.body.classList.add('dark-theme');
        icon.className = 'fas fa-sun';
        themeToggle.classList.add('dark');
    }

    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('dark-theme');
        const isDark = document.body.classList.contains('dark-theme');
        icon.className = isDark ? 'fas fa-sun' : 'fas fa-moon';
        themeToggle.classList.toggle('dark', isDark);
        localStorage.setItem('theme', isDark ? 'dark' : 'light');
    });
}
