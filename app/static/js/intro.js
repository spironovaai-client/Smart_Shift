const intro = document.querySelector('.intro');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

function playIntro() {
  if (!intro?.showModal || reducedMotion.matches || location.hash) return;
  if (document.hidden) {
    document.addEventListener('visibilitychange', playIntro, { once: true });
    return;
  }

  const duration = 4500;
  const hold = 4000 / duration;
  intro.showModal();
  const wipe = intro.animate?.([
    { clipPath: 'inset(0 0 0 0)', offset: 0 },
    { clipPath: 'inset(0 0 0 0)', offset: hold },
    { clipPath: 'inset(0 0 0 100%)', offset: 1 }
  ], { duration });

  const close = () => intro.close();
  const fallback = setTimeout(close, duration + 50);
  intro.querySelector('.intro-skip').addEventListener('click', close, { once: true });
  reducedMotion.addEventListener('change', close, { once: true });
  intro.addEventListener('close', () => {
    clearTimeout(fallback);
    wipe?.cancel();
    reducedMotion.removeEventListener('change', close);
  }, { once: true });
  wipe?.finished.then(close, () => {});
}

playIntro();
