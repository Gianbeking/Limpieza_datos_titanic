/* Scroll reveal */
const revealEls = document.querySelectorAll('.reveal');
const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) entry.target.classList.add('visible');
    });
  },
  { threshold: 0.12 }
);
revealEls.forEach((el) => observer.observe(el));

/* Mobile nav */
const menuToggle = document.querySelector('#menu-toggle');
const siteNav = document.querySelector('#site-nav');
if (menuToggle && siteNav) {
  menuToggle.addEventListener('click', () => {
    const open = siteNav.classList.toggle('open');
    menuToggle.setAttribute('aria-expanded', open);
  });
  siteNav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => siteNav.classList.remove('open'));
  });
}

/* Collapsible confusion matrices */
document.querySelectorAll('.matrix-toggle').forEach((btn) => {
  const panel = btn.nextElementSibling;
  btn.addEventListener('click', () => {
    const expanded = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', !expanded);
    panel.classList.toggle('open', !expanded);
  });
});

/* Prediction form */
const form = document.querySelector('#passenger-form');
const resultCard = document.querySelector('#result-card');

function setIdle() {
  resultCard.className = 'result-card idle';
  resultCard.innerHTML = `
    <span class="result-kicker">Resultado</span>
    <p class="result-title">Esperando pasajero</p>
    <div class="result-icon">⚓</div>
    <p class="result-hint">Completa el formulario y pulsa consultar para comparar ambos modelos.</p>`;
}

function setLoading() {
  resultCard.className = 'result-card loading';
  resultCard.innerHTML = `
    <span class="result-kicker">Consultando</span>
    <p class="result-title">Analizando manifiesto</p>`;
}

function setError(message) {
  resultCard.className = 'result-card error';
  resultCard.innerHTML = `
    <span class="result-kicker">Error</span>
    <p class="result-title">${message}</p>`;
}

function setResult(data) {
  const verdict = (key) => {
    const survived = data.predictions[key] === 1;
    return {
      label: survived ? 'Sobreviviría' : 'No sobreviviría',
      cls: survived ? 'survive' : 'perish',
      prob: data.probabilities[key],
    };
  };
  const rf = verdict('rf');
  const lr = verdict('lr');

  resultCard.className = 'result-card ready';
  resultCard.innerHTML = `
    <span class="result-kicker">Veredicto comparado</span>
    <p class="result-title">Predicción de supervivencia</p>
    <div class="verdict-grid">
      <div class="verdict-item ${rf.cls}">
        <small>Random Forest</small>
        <strong>${rf.label}</strong>
        <span class="prob-label">${rf.prob}% probabilidad de supervivencia</span>
        <div class="prob-bar"><i style="width:${rf.prob}%"></i></div>
      </div>
      <div class="verdict-item ${lr.cls}">
        <small>Regresión Logística</small>
        <strong>${lr.label}</strong>
        <span class="prob-label">${lr.prob}% probabilidad de supervivencia</span>
        <div class="prob-bar"><i style="width:${lr.prob}%"></i></div>
      </div>
    </div>`;
}

if (form && resultCard) {
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    btn.disabled = true;
    setLoading();

    try {
      const response = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      const data = await response.json();
      if (data.error) {
        setError(data.error);
        return;
      }
      setResult(data);
    } catch {
      setError('No se pudo conectar con el servidor. Intenta de nuevo.');
    } finally {
      btn.disabled = false;
    }
  });
}
