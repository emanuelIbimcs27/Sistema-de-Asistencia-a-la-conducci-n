/* Optional UI enhancement: hyperlinks, language switch and English nav work without JS. */
document.addEventListener('DOMContentLoaded', () => {
  const english = document.documentElement.getAttribute('data-adas-lang') === 'en';
  if (!english) return;
  const query = document.getElementById('adas-en-query');
  const results = document.getElementById('adas-en-results');
  const empty = document.getElementById('adas-en-empty');
  if (query && results) {
    query.addEventListener('input', () => {
      const words = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let count = 0;
      for (const li of results.querySelectorAll('li')) {
        li.hidden = !words.every(word => li.textContent.toLowerCase().includes(word));
        if (!li.hidden) count++;
      }
      if (empty) empty.hidden = count !== 0;
    });
  }
  for (const anchor of document.querySelectorAll('.aux-nav a')) {
    if (anchor.textContent.trim() === 'Repositorio GitHub') anchor.textContent = 'GitHub repository';
  }
  for (const anchor of document.querySelectorAll('a')) {
    if (anchor.textContent.trim() === 'Volver arriba') anchor.textContent = 'Back to top';
  }
  const spanish = 'Proyecto terminal · Universidad Iberoamericana CDMX · 2026';
  for (const node of document.querySelectorAll('footer p, footer span, .site-footer p')) {
    if (node.textContent.trim() === spanish) node.textContent = 'Capstone project · Universidad Iberoamericana Mexico City · 2026';
  }
});
