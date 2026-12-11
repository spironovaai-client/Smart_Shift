export function setupNavigation(motion) {
  const toggle = document.querySelector('.menu-toggle');
  const menu = document.querySelector('#mobile-menu');
  const wide = matchMedia('(min-width: 1081px)');
  toggle.addEventListener('click', () => {
    menu.showModal();
    document.body.classList.add('dialog-open');
    toggle.setAttribute('aria-expanded', 'true');
    menu.querySelector('.menu-close').focus();
  });
  menu.querySelector('.menu-close').addEventListener('click', () => menu.close());
  menu.addEventListener('click', event => {
    if (event.target === menu || event.target.closest('a')) menu.close();
  });
  menu.addEventListener('close', () => {
    document.body.classList.remove('dialog-open');
    toggle.setAttribute('aria-expanded', 'false');
    if (!wide.matches) toggle.focus();
  });
  wide.addEventListener('change', () => {
    if (wide.matches && menu.open) menu.close();
  });

  const dropdown = document.querySelector('.service-nav details');
  document.addEventListener('click', event => {
    if (dropdown.open && !dropdown.contains(event.target)) dropdown.open = false;
  });
  dropdown.addEventListener('keydown', event => {
    if (event.key === 'Escape' && dropdown.open) {
      dropdown.open = false;
      dropdown.querySelector('summary').focus();
    }
  });

  const header = document.querySelector('.site-header');
  const bar = document.querySelector('.scroll-meter');
  const back = document.querySelector('.back-top');
  let isQueued = false;
  const renderScroll = () => {
    const span = document.documentElement.scrollHeight - innerHeight;
    header.classList.toggle('compact', scrollY > 110 || (scrollY > 85 && header.classList.contains('compact')));
    bar.style.transform = `scaleX(${span > 0 ? scrollY / span : 0})`;
    back.hidden = scrollY < 730;
    isQueued = false;
  };
  window.addEventListener('scroll', () => {
    if (isQueued) return;
    isQueued = true;
    requestAnimationFrame(renderScroll);
  }, { passive: true });
  window.addEventListener('pageshow', renderScroll);
  back.addEventListener('click', () => window.scrollTo({ top: 0, behavior: motion.matches ? 'auto' : 'smooth' }));
  document.querySelector('.hero-scroll')?.addEventListener('click', event => {
    if (motion.matches || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const target = document.getElementById('quick-quote');
    event.preventDefault();
    history.pushState(null, '', '#quick-quote');
    target.querySelector('h2').focus({ preventScroll: true });
    target.scrollIntoView({ behavior: 'smooth' });
  });
  document.querySelector('.skip-link').addEventListener('click', () => document.querySelector('main').focus());
}
