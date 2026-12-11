function loadVendor(name) {
  return new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = `/static/vendor/${name}.min.js`;
    script.onload = resolve;
    script.onerror = reject;
    document.head.append(script);
  });
}

function movingJourney(gsap, ScrollTrigger) {
  document.querySelectorAll('[data-journey]').forEach(journey => {
    const path = journey.querySelector('.route-path');
    const truck = journey.querySelector('.journey-truck');
    const meter = journey.querySelector('.journey-progress span');
    const label = journey.querySelector('[data-stage-label]');
    const chapters = Array.from(journey.querySelectorAll('[data-stage]'));
    const boxes = journey.querySelector('.journey-boxes');
    const length = path.getTotalLength();
    let selected = -1;
    const render = progress => {
      const point = path.getPointAtLength(length * progress);
      const index = Math.min(chapters.length - 1, Math.floor(progress * chapters.length));
      truck.setAttribute('transform', `translate(${point.x} ${point.y})`);
      path.setAttribute('stroke-dasharray', `${length * progress} ${length}`);
      meter.style.transform = `scaleX(${progress})`;
      if (index === selected) return;
      selected = index;
      label.textContent = chapters[index].dataset.stage;
      chapters.forEach((row, position) => row.classList.toggle('is-current', position === index));
      if (index === 2 || index === 3) gsap.fromTo(boxes, { y: 10, opacity: .55 }, { y: 0, opacity: 1, duration: .34, overwrite: true });
    };
    render(0);
    ScrollTrigger.create({
      trigger: journey.querySelector('.chapters'), start: 'top 78%', end: 'bottom 60%',
      onUpdate: trigger => render(trigger.progress)
    });
  });
}

function desktopInteractions(gsap) {
  const hero = document.querySelector('.hero');
  const photo = hero?.querySelector('.hero-photo');
  const tiltCards = Array.from(document.querySelectorAll('[data-tilt]'));
  const magnets = Array.from(document.querySelectorAll('.hero-actions .button, .closing .button'));
  const controllers = [];

  function follow(element, change, reset) {
    const controller = new AbortController();
    const options = { signal: controller.signal, passive: true };
    element.addEventListener('pointermove', event => {
      if (event.pointerType !== 'mouse') return;
      const rect = element.getBoundingClientRect();
      change((event.clientX - rect.left) / rect.width - .5, (event.clientY - rect.top) / rect.height - .5);
    }, options);
    element.addEventListener('pointerleave', reset, options);
    controllers.push(controller);
  }

  if (hero) follow(hero, (x, y) => gsap.to(photo, { x: x * 11, y: y * 8, scale: 1.015, duration: .4, overwrite: true }), () => gsap.to(photo, { x: 0, y: 0, scale: 1, duration: .35, overwrite: true }));
  tiltCards.forEach(card => follow(card,
    (x, y) => gsap.to(card, { rotationY: x * 3, rotationX: y * -3, transformPerspective: 900, duration: .24, overwrite: true }),
    () => gsap.to(card, { rotationY: 0, rotationX: 0, duration: .3, overwrite: true })));
  magnets.forEach(button => follow(button,
    (x, y) => gsap.to(button, { x: x * 4, y: y * 4, duration: .22, overwrite: true }),
    () => gsap.to(button, { x: 0, y: 0, duration: .25, overwrite: true })));
  return () => controllers.forEach(controller => controller.abort());
}

export async function setupAnimations(motion) {
  const desktop = matchMedia('(pointer: fine) and (min-width: 961px)');
  await loadVendor('gsap');
  await Promise.all([loadVendor('ScrollTrigger'), ...(document.querySelector('[data-wizard]') ? [loadVendor('Flip')] : [])]);
  const { gsap, ScrollTrigger } = window;
  gsap.registerPlugin(ScrollTrigger);
  if (window.Flip) gsap.registerPlugin(window.Flip);
  if (desktop.matches) await loadVendor('lenis').catch(() => {});
  if (motion.matches) return;
  const media = gsap.matchMedia();
  media.add({ animate: '(prefers-reduced-motion: no-preference)', desktop: desktop.media }, context => {
    if (!context.conditions.animate) return;
    const hero = document.querySelector('.hero');
    if (hero) {
      const timeline = gsap.timeline({ defaults: { ease: 'power3.out' } });
      timeline.from(hero.querySelectorAll('h1 b'), { yPercent: 100, stagger: .1, duration: .65, clearProps: 'transform' })
        .from(hero.querySelector('.hero-photo'), { x: 25, scale: 1.035, duration: 1, clearProps: 'transform' }, 0)
        .from(hero.querySelectorAll('.hero-lines span'), { scaleX: .1, duration: .6, stagger: .08 }, .25);
    }
    gsap.utils.toArray('[data-reveal] img').forEach(image => {
      if (image.getBoundingClientRect().top < innerHeight) return;
      gsap.from(image, { clipPath: 'inset(0 0 12% 0)', scale: 1.055, duration: .55, ease: 'power2.out', clearProps: 'clipPath,transform',
        scrollTrigger: { trigger: image, start: 'top 94%', once: true } });
    });
    const closing = document.querySelector('.closing-art img');
    if (closing) gsap.from(closing, { xPercent: -32, duration: .8, ease: 'power2.out', scrollTrigger: { trigger: closing, start: 'top 96%', once: true } });
    movingJourney(gsap, ScrollTrigger);
    if (!context.conditions.desktop) return;
    const stopInteractions = desktopInteractions(gsap);
    if (!window.Lenis) return stopInteractions;
    const lenis = new window.Lenis({
      smoothWheel: true, syncTouch: false, anchors: false, autoRaf: false,
      prevent: node => node.matches('dialog, textarea, select, input')
    });
    lenis.on('scroll', ScrollTrigger.update);
    const tick = time => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    return () => {
      stopInteractions();
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  });
}
