/* ===== MOBILE MENU ===== */
const hamburger = document.getElementById('hamburger');
const mobileMenu = document.getElementById('mobileMenu');
const closeMenu = () => {
  hamburger.classList.remove('open');
  mobileMenu.classList.remove('open');
  hamburger.setAttribute('aria-expanded', 'false');
};
hamburger.addEventListener('click', () => {
  const open = !mobileMenu.classList.contains('open');
  hamburger.classList.toggle('open', open);
  mobileMenu.classList.toggle('open', open);
  hamburger.setAttribute('aria-expanded', String(open));
});
document.querySelectorAll('.mob-link').forEach(l => l.addEventListener('click', closeMenu));

/* ===== NAV SHADOW ON SCROLL ===== */
const nav = document.getElementById('nav');
const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 40);
window.addEventListener('scroll', onScroll, { passive: true });
onScroll();

/* ===== SCROLL REVEAL ===== */
if ('IntersectionObserver' in window) {
  const ro = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      const delay = parseInt(e.target.dataset.delay || 0, 10);
      setTimeout(() => e.target.classList.add('visible'), delay);
      ro.unobserve(e.target);
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -24px 0px' });
  document.querySelectorAll('.reveal').forEach(el => ro.observe(el));
} else {
  document.querySelectorAll('.reveal').forEach(el => el.classList.add('visible'));
}

/* ===== FORMS — POST to /api/lead (saved to Blob + emailed via Resend) ===== */
const successHTML = `
  <div class="form-success">
    <div class="si"><svg viewBox="0 0 24 24" fill="none" width="28"><path d="M20 6L9 17l-5-5" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
    <h3>Enquiry sent!</h3>
    <p>We'll be in touch within the hour. For urgent jobs call <a href="tel:1300000000">1300 FOR LIFT</a>.</p>
  </div>`;

function wireForm(form, formName) {
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    const orig = btn.innerHTML;
    btn.textContent = 'Sending…';
    btn.disabled = true;

    const payload = { form: formName, page: location.pathname };
    new FormData(form).forEach((v, k) => { payload[k] = v; });

    try {
      const r = await fetch('/api/lead', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await r.json().catch(() => ({}));
      if (!r.ok || !data.ok) throw new Error(data.error || 'send failed');
      form.innerHTML = successHTML;
    } catch (err) {
      btn.innerHTML = orig;
      btn.disabled = false;
      let el = form.querySelector('.form-error');
      if (!el) {
        el = document.createElement('p');
        el.className = 'form-note form-error';
        el.style.color = '#D42020';
        btn.after(el);
      }
      el.innerHTML = 'Something went wrong. Please call <a href="tel:1300000000">1300 FOR LIFT</a> or email info@forgelifts.com.au.';
    }
  });
}
wireForm(document.querySelector('[data-form="quick"]'), 'Quick quote');
wireForm(document.getElementById('quoteForm'), 'Quote request');

/* ===== SMOOTH SCROLL (offset for sticky nav) ===== */
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const id = a.getAttribute('href');
    if (id === '#') { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); return; }
    const target = document.querySelector(id);
    if (!target) return;
    e.preventDefault();
    const top = target.getBoundingClientRect().top + window.scrollY - nav.offsetHeight - 12;
    window.scrollTo({ top, behavior: 'smooth' });
  });
});

/* ===== PRESELECT SERVICE FROM ?service= ===== */
(() => {
  const svc = new URLSearchParams(location.search).get('service');
  const sel = document.getElementById('service');
  if (!svc || !sel) return;
  const opt = [...sel.options].find(o => o.text.toLowerCase() === svc.toLowerCase());
  if (opt) opt.selected = true;
})();
