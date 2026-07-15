/* ============================================
   Recomendacion.js
   Lógica específica de la página de Recomendación.
   La navbar/menú móvil se maneja en main.js (no duplicar aquí).
   ============================================ */

const API_BASE = '/api';

function capitalizar(texto) {
    return texto.charAt(0).toUpperCase() + texto.slice(1);
}

async function loadRecommendation() {
    try {
        const response = await fetch(`${API_BASE}/detalles-recomendacion`);
        const data = await response.json();

        if (!data.success) {
            showErrorMessage(data.error || 'No hay recomendación disponible. Completa el formulario nuevamente.');
            return;
        }

        const destino = data.destino;

        document.getElementById('recTitle').textContent = 'Tu destino ideal es...';
        document.getElementById('recSubtitle').textContent =
            `Basado en tus ${destino.coincidencias_logicas} preferencias seleccionadas`;

        document.getElementById('recImage').style.backgroundImage = `url('${destino.image}')`;

        document.getElementById('recTags').innerHTML = destino.trip_types
            .map(tag => `<span class="tag">${capitalizar(tag)}</span>`)
            .join('');

        document.getElementById('recScore').textContent = `${destino.puntuacion}%`;
        document.getElementById('recName').textContent = destino.name;
        document.getElementById('recLocation').textContent = `📍 ${destino.country}`;
        document.getElementById('recDescription').textContent = destino.description;

        document.getElementById('recReasons').innerHTML = destino.razones
            .map(razon => `<li><span class="check-icon">✓</span> ${razon}</li>`)
            .join('');

        document.getElementById('highlightBudget').querySelector('.highlight-value').textContent =
            destino.highlights.budget;
        document.getElementById('highlightDuration').querySelector('.highlight-value').textContent =
            destino.highlights.duration;
        document.getElementById('highlightGroup').querySelector('.highlight-value').textContent =
            capitalizar(destino.highlights.group);

        document.getElementById('alternativesContainer').innerHTML = data.alternativas.map(alt => `
            <div class="alternative-card">
                <div class="alternative-image" style="background-image: url('${alt.image}')"></div>
                <div class="alternative-badge">${alt.porcentaje}%</div>
                <h4>${alt.name}</h4>
                <p>${alt.country}</p>
            </div>
        `).join('');

    } catch (error) {
        console.error('❌ Error:', error);
        showErrorMessage('Ocurrió un error al cargar la recomendación.');
    }
}

function showErrorMessage(message) {
    const section = document.querySelector('.recommendation-section');
    if (section) {
        section.innerHTML = `
            <div style="text-align: center; padding: 3rem;">
                <h2 style="color: #EF4444; margin-bottom: 1rem;">⚠️ Oops!</h2>
                <p style="color: #6B7280; margin-bottom: 2rem; font-size: 1.1rem;">${message}</p>
                <a href="/formulario" class="btn btn-primary">Volver al Formulario</a>
            </div>
        `;
    }
}

document.addEventListener('DOMContentLoaded', function () {
    loadRecommendation();

    const newSearchBtn = document.getElementById('newSearchBtn');
    if (newSearchBtn) {
        newSearchBtn.addEventListener('click', async function (e) {
            e.preventDefault();
            try {
                await fetch(`${API_BASE}/nueva-busqueda`, { method: 'POST' });
            } catch (error) {
                console.error('Error:', error);
            } finally {
                window.location.href = '/formulario';
            }
        });
    }
});
