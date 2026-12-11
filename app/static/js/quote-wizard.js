import { indianMobile } from './enquiry-inputs.js';

function checkPhone(input) {
  input.setCustomValidity(input.value && !indianMobile(input.value)
    ? 'Enter a valid 10-digit Indian mobile number.' : '');
}

function setupQuote() {
  document.querySelectorAll('[data-moving-date]').forEach(group => {
    const flexible = group.querySelector('input[type="checkbox"]');
    const date = group.querySelector('input[type="date"]');
    const syncDate = () => {
      date.disabled = flexible.checked;
      date.required = !flexible.checked;
    };
    flexible.addEventListener('change', syncDate);
    window.addEventListener('pageshow', syncDate);
    syncDate();
  });
  const quickError = document.querySelector('.quick-form [aria-invalid="true"]');
  if (quickError) quickError.focus();
  const form = document.querySelector('[data-wizard]');
  if (!form) return;
  const steps = Array.from(form.querySelectorAll('[data-step]'));
  const marker = Array.from(form.querySelectorAll('[data-marker]'));
  const next = form.querySelector('[data-next-step]');
  const prev = form.querySelector('[data-prev-step]');
  const review = form.querySelector('[data-review]');
  const phone = form.elements.phone;
  const service = form.elements.moving_type;
  const loadType = form.elements.load_type;
  const profiles = JSON.parse(form.dataset.quoteProfiles);
  const serviceFields = Array.from(form.querySelectorAll('[data-quote-field]'));
  let current = 0;

  function syncServiceFields() {
    const fields = new Set(profiles[service.value] || []);
    if (fields.has('load_type') && loadType.value !== service.value) {
      (profiles[loadType.value] || []).forEach(field => fields.add(field));
    }
    serviceFields.forEach(group => {
      const active = fields.has(group.dataset.quoteField);
      group.hidden = !active;
      group.querySelector('input,select').disabled = !active;
    });
  }

  service.addEventListener('change', syncServiceFields);
  loadType.addEventListener('change', syncServiceFields);
  form.addEventListener('reset', () => queueMicrotask(() => {
    checkPhone(phone);
    syncServiceFields();
    show(0);
  }));
  window.addEventListener('pageshow', syncServiceFields);
  syncServiceFields();

  function show(index, focus = false) {
    current = index;
    steps.forEach((step, position) => { step.hidden = position !== index; });
    marker.forEach((item, position) => {
      if (position === index) item.setAttribute('aria-current', 'step');
      else item.removeAttribute('aria-current');
      item.classList.toggle('is-done', position < index);
    });
    prev.hidden = index === 0;
    next.hidden = index === steps.length - 1;
    review.hidden = !next.hidden;
    if (focus) steps[index].querySelector('legend').focus();
    if (focus && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      if (window.gsap && window.Flip) {
        const state = window.Flip.getState(steps[index]);
        steps[index].classList.add('step-enter');
        window.Flip.from(state, { duration: .22, onComplete: () => steps[index].classList.remove('step-enter') });
      } else {
        steps[index].animate([{ opacity: .65, transform: 'translateX(6px)' }, { opacity: 1, transform: 'none' }], { duration: 155 });
      }
    }
  }

  function firstInvalid(step) {
    checkPhone(phone);
    return Array.from(step.querySelectorAll('input,select,textarea')).find(input => {
      if (input.disabled) return false;
      if (input.type === 'text' && input.required) {
        const message = input.minLength > 1 ? 'Enter at least two characters.' : 'Enter this information.';
        input.setCustomValidity(input.value && input.value.trim().length < input.minLength ? message : '');
      }
      if (input.type === 'number') {
        input.setCustomValidity(input.value && !/^\d+$/.test(input.value) ? 'Enter a whole number.' : '');
      }
      return !input.validity.valid;
    });
  }

  phone.addEventListener('input', () => checkPhone(phone));
  form.noValidate = true;
  const initialError = form.querySelector('[aria-invalid="true"]');
  show(initialError ? steps.indexOf(initialError.closest('[data-step]')) : 0);
  if (initialError) initialError.focus();
  const reviewHeading = document.querySelector('#review-heading');
  if (reviewHeading) reviewHeading.focus();
  next.addEventListener('click', () => {
    const invalid = firstInvalid(steps[current]);
    if (invalid) invalid.reportValidity();
    else show(current + 1, true);
  });
  prev.addEventListener('click', () => show(current - 1, true));
  form.addEventListener('submit', event => {
    if (current < steps.length - 1) {
      event.preventDefault();
      next.click();
      return;
    }
    for (const [index, step] of steps.entries()) {
      const invalid = firstInvalid(step);
      if (!invalid) continue;
      event.preventDefault();
      show(index);
      invalid.reportValidity();
      break;
    }
  });
  form.querySelectorAll('.form-alert a').forEach(link => link.addEventListener('click', event => {
    const target = document.getElementById(link.hash.slice(1));
    if (!target) return;
    event.preventDefault();
    show(steps.indexOf(target.closest('[data-step]')));
    target.focus();
  }));
}

setupQuote();
