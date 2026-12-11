export function setupChecklist() {
  const board = document.querySelector('[data-checklist]');
  if (!board) return;
  const tasks = Array.from(board.querySelectorAll('input[data-task]'));
  const progress = board.querySelector('progress');
  const status = board.querySelector('[data-check-count]');
  const key = 'smartshift-checklist-v1';
  let saved = [];
  try {
    const parsed = JSON.parse(localStorage.getItem(key) || '[]');
    if (Array.isArray(parsed)) saved = parsed;
  } catch {
    // The checklist remains available for this page when storage is unavailable.
  }
  tasks.forEach(task => { task.checked = saved.includes(task.dataset.task); });

  function update(persist = false) {
    const checked = tasks.filter(task => task.checked).map(task => task.dataset.task);
    progress.max = tasks.length;
    progress.value = checked.length;
    status.textContent = `${checked.length} of ${tasks.length} complete`;
    if (persist) {
      try { localStorage.setItem(key, JSON.stringify(checked)); } catch { /* Browser storage is optional. */ }
    }
  }

  update();
  board.addEventListener('change', () => update(true));
  board.querySelector('[data-print]').addEventListener('click', () => window.print());
}
