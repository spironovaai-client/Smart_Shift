import { setupNavigation } from './navigation.js';
import { setupChecklist } from './checklist.js';
import { setupGallery } from './gallery.js';

const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
setupNavigation(motion);
setupChecklist();
setupGallery();
if (!motion.matches) {
  import('./animations.js').then(({ setupAnimations }) => setupAnimations(motion)).catch(() => {});
}
