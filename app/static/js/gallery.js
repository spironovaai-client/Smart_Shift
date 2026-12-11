export function setupGallery() {
  const items = Array.from(document.querySelectorAll('[data-gallery-index]'));
  if (!items.length) return;
  const dialog = document.querySelector('.lightbox');
  const image = dialog.querySelector('img');
  const caption = dialog.querySelector('figcaption');
  const close = dialog.querySelector('[data-close]');
  let startX;
  let current = 0;
  let opener;

  function show(index) {
    current = (index + items.length) % items.length;
    const item = items[current];
    const thumbnail = item.querySelector('img');
    image.src = item.href;
    image.alt = thumbnail.alt;
    caption.textContent = `${item.parentElement.querySelector('figcaption').textContent} (${current + 1} of ${items.length})`;
  }

  items.forEach((item, index) => item.addEventListener('click', event => {
    event.preventDefault();
    opener = item;
    show(index);
    dialog.showModal();
    document.body.classList.add('dialog-open');
    close.focus();
  }));
  close.addEventListener('click', () => dialog.close());
  dialog.querySelector('[data-prev]').addEventListener('click', () => show(current - 1));
  dialog.querySelector('[data-next]').addEventListener('click', () => show(current + 1));
  dialog.addEventListener('close', () => {
    document.body.classList.remove('dialog-open');
    opener?.focus();
  });
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') show(current - 1);
    if (event.key === 'ArrowRight') show(current + 1);
  });
  image.addEventListener('touchstart', event => { startX = event.changedTouches[0].clientX; }, { passive: true });
  image.addEventListener('touchend', event => {
    const change = event.changedTouches[0].clientX - startX;
    if (Math.abs(change) > 45) show(current - Math.sign(change));
  }, { passive: true });
}
