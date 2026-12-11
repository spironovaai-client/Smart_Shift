import { indianMobile } from './enquiry-inputs.js';

const template = document.querySelector('#static-enquiry-review');
const wizard = document.querySelector('[data-wizard]');
const quick = document.querySelector('.quick-form');
const contact = document.querySelector('[data-static-contact]');
const params = new URLSearchParams(location.search);
const phoneURL = `https://wa.me/${template.dataset.whatsapp}`;
const quoteIntro = 'I would like to request a quotation for my moving requirements.';
const contactIntro = 'I am planning to relocate and would like to know more about your moving services.';

function localToday() {
  const formatter = new Intl.DateTimeFormat('en', {
    year: 'numeric', month: '2-digit', day: '2-digit', timeZone: 'Asia/Kolkata',
  });
  const parts = Object.fromEntries(formatter.formatToParts(new Date()).map(part => [part.type, part.value]));
  return `${parts.year}-${parts.month}-${parts.day}`;
}

function syncDates() {
  const today = localToday();
  document.querySelectorAll('[data-moving-date] input[type="date"]').forEach(field => {
    field.min = today;
  });
  if (wizard) {
    const { moving_date: pickup, preferred_delivery_date: delivery, flexible_date: flexible } = wizard.elements;
    delivery.min = flexible.checked || pickup.value < today ? today : pickup.value;
  }
}

function read(data, name) {
  return String(data.get(name) || '').trim();
}

function showReview(editor, rows, introduction, request) {
  const panel = template.content.firstElementChild.cloneNode(true);
  const list = panel.querySelector('dl');
  for (const [label, value] of rows) {
    const entry = document.createElement('div');
    const name = document.createElement('dt');
    const answer = document.createElement('dd');
    name.textContent = label;
    answer.textContent = value;
    entry.append(name, answer);
    list.append(entry);
  }
  const details = rows.map(([label, value]) => `${label}: ${value}`).join('\n');
  const draft = `Hello ${template.dataset.business},\n\n${introduction}\n\n${details}\n\n${request}\n\nThank you.`;
  panel.querySelector('a[href^="https://wa.me/"]').href = `${phoneURL}?text=${encodeURIComponent(draft)}`;
  editor.parentElement.querySelector('.review-panel')?.remove();
  editor.before(panel);
  if (editor.tagName === 'DETAILS') {
    editor.removeAttribute('data-initial-editor');
    editor.open = false;
  }
  panel.querySelector('h2').focus();
}

if (wizard) {
  const types = JSON.parse(wizard.dataset.serviceTypes);
  const requested = params.get('type');
  const service = wizard.elements.moving_type;
  if (Object.hasOwn(types, requested)) {
    service.value = types[requested];
    service.dispatchEvent(new Event('change', { bubbles: true }));
  }
  const { moving_date: date, flexible_date: flexible } = wizard.elements;
  date.addEventListener('change', syncDates);
  flexible.addEventListener('change', syncDates);
  wizard.addEventListener('reset', () => queueMicrotask(syncDates));
}

if (contact) {
  const area = params.get('area');
  if (JSON.parse(contact.dataset.staticContact).includes(area)) {
    contact.elements.message.value = `Could you confirm availability for a move involving ${area}?`;
  }
  contact.addEventListener('input', event => event.target.setCustomValidity(''));
}
window.addEventListener('pageshow', syncDates);
syncDates();

document.addEventListener('submit', event => {
  const form = event.target;
  if (event.defaultPrevented || ![wizard, quick, contact].includes(form)) return;
  event.preventDefault();
  const data = new FormData(form);

  if (form === quick) {
    const editor = wizard.closest('details');
    editor.parentElement.querySelector('.review-panel')?.remove();
    editor.setAttribute('data-initial-editor', '');
    editor.open = true;
    form.closest('main').querySelector('#quick-quote-wizard').hidden = false;
    wizard.reset();
    for (const name of ['pickup', 'destination', 'moving_date', 'moving_type']) {
      wizard.elements[name].value = read(data, name);
    }
    wizard.elements.flexible_date.checked = data.has('flexible_date');
    wizard.elements.moving_type.dispatchEvent(new Event('change', { bubbles: true }));
    wizard.elements.flexible_date.dispatchEvent(new Event('change', { bubbles: true }));
    queueMicrotask(() => wizard.elements.name.focus());
    return;
  }

  const name = read(data, 'name');
  const phone = indianMobile(read(data, 'phone'));
  const message = read(data, 'message');
  if (form === contact) {
    const checks = [
      [form.elements.name, name.length >= 2, 'Enter at least two characters.'],
      [form.elements.phone, phone, 'Enter a valid 10-digit Indian mobile number.'],
      [form.elements.message, message.length >= 5, 'Enter at least five characters.'],
    ];
    for (const [field, valid, error] of checks) {
      if (valid) continue;
      field.setCustomValidity(error);
      field.reportValidity();
      return;
    }
    showReview(form, [['Full name', name], ['Mobile number', phone], ['Message', message]],
      contactIntro, 'Please share your availability and quotation details.');
    return;
  }

  const rows = [
    ['Full Name', name],
    ['Mobile Number', phone],
    ['Service Required', read(data, 'moving_type')],
    ['Pickup Location', read(data, 'pickup')],
    ['Delivery Location', read(data, 'destination')],
    ['Preferred Moving Date', data.has('flexible_date') ? 'Flexible' : read(data, 'moving_date')],
  ];
  for (const field of form.querySelectorAll('[data-quote-label]:not([hidden])')) {
    const value = read(data, field.dataset.quoteField);
    if (value) rows.push([field.dataset.quoteLabel, value]);
  }
  const notes = read(data, 'notes');
  if (notes) rows.push(['Additional Requirements', notes]);
  showReview(form.closest('details'), rows, quoteIntro, 'Please share your availability and quotation.');
});
