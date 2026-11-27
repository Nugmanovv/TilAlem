// JavaScript carousel: horizontal sliding, manual controls and automatic rotation.
document.querySelectorAll('[data-carousel]').forEach(carousel => {
  const slides = Array.from(carousel.querySelectorAll('.slide'));
  const track = carousel.querySelector('.slides');
  const controls = carousel.querySelector('[data-controls]');
  const status = carousel.querySelector('[data-status]');
  const dots = carousel.querySelector('[data-dots]');
  const pauseButton = carousel.querySelector('[data-pause]');
  if (!slides.length || !track || !controls || !status || !dots || !pauseButton) return;

  let current = 0;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let paused = reducedMotion.matches;
  let timer;
  carousel.classList.add('is-ready');
  const indicators = slides.map((slide, index) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'carousel-dot';
    button.setAttribute('aria-label', `${index + 1} курс: ${slide.querySelector('h3').textContent}`);
    button.addEventListener('click', () => choose(index));
    dots.appendChild(button);
    return button;
  });

  function show(index, announce = false, instant = false) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.setAttribute('aria-hidden', String(i !== current));
      slide.inert = i !== current;
    });
    track.scrollTo({
      left: slides[current].offsetLeft - slides[0].offsetLeft,
      behavior: instant || reducedMotion.matches ? 'instant' : 'smooth'
    });
    indicators.forEach((button, i) => button.setAttribute('aria-pressed', String(i === current)));
    status.setAttribute('aria-live', announce ? 'polite' : 'off');
    status.textContent = `${current + 1} / ${slides.length}`;
    carousel.dataset.current = String(current);
  }
  function pauseLabel() {
    pauseButton.textContent = paused ? 'Авто: қосу' : 'Авто: тоқтату';
    pauseButton.setAttribute('aria-label', paused ? 'Автоауыстыруды қосу' : 'Автоауыстыруды тоқтату');
    pauseButton.setAttribute('aria-pressed', String(paused));
  }
  function restartTimer() {
    window.clearInterval(timer);
    if (slides.length < 2) return;
    timer = window.setInterval(() => {
      // Keep a focused course link stable. Focus on the controls does not stop rotation.
      const focusedCourseLink = slides[current].contains(document.activeElement);
      if (!paused && !document.hidden && !focusedCourseLink) show(current + 1);
    }, 4000);
  }
  function choose(index) { show(index, true); restartTimer(); }
  carousel.querySelector('[data-prev]').addEventListener('click', () => choose(current - 1));
  carousel.querySelector('[data-next]').addEventListener('click', () => choose(current + 1));
  pauseButton.addEventListener('click', () => { paused = !paused; pauseLabel(); restartTimer(); });
  carousel.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      choose(current + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  controls.hidden = slides.length < 2;
  show(0, false, true);
  pauseLabel();
  restartTimer();
  let startX;
  track.addEventListener('pointerdown', event => { startX = event.clientX; });
  track.addEventListener('pointerup', event => {
    if (startX !== undefined && Math.abs(event.clientX - startX) > 45) {
      choose(current + (event.clientX < startX ? 1 : -1));
    }
    startX = undefined;
  });
  if ('ResizeObserver' in window) new ResizeObserver(() => show(current, false, true)).observe(track);
});
