// Мини-стор уведомлений (pub/sub). Рендерит <Toaster />.
// API:
//   toast.success(msg) | toast.error(msg) | toast.info(msg) | toast.loading(msg)
//   const id = toast.loading('…'); toast.update(id, { type:'success', message:'Готово' })
//   toast.dismiss(id)
let toasts = [];
const listeners = new Set();
let seq = 0;
const timers = new Map();

const DURATION = { success: 4000, info: 4000, error: 6000, loading: 0 };

const notify = () => listeners.forEach((l) => l(toasts));

function schedule(id, type, duration) {
  clearTimeout(timers.get(id));
  const ms = duration ?? DURATION[type] ?? 4000;
  if (ms > 0) timers.set(id, setTimeout(() => dismiss(id), ms));
}

function add(type, message, opts = {}) {
  const id = ++seq;
  toasts = [...toasts, { id, type, message, leaving: false }];
  notify();
  schedule(id, type, opts.duration);
  return id;
}

function update(id, patch = {}) {
  toasts = toasts.map((t) => (t.id === id ? { ...t, ...patch, leaving: false } : t));
  notify();
  const t = toasts.find((x) => x.id === id);
  if (t) schedule(id, patch.type ?? t.type, patch.duration);
}

function dismiss(id) {
  clearTimeout(timers.get(id));
  timers.delete(id);
  toasts = toasts.map((t) => (t.id === id ? { ...t, leaving: true } : t));
  notify();
  setTimeout(() => {
    toasts = toasts.filter((t) => t.id !== id);
    notify();
  }, 240);
}

export function subscribeToasts(listener) {
  listeners.add(listener);
  listener(toasts);
  return () => listeners.delete(listener);
}

export const toast = Object.assign((m, o) => add('info', m, o), {
  info: (m, o) => add('info', m, o),
  success: (m, o) => add('success', m, o),
  error: (m, o) => add('error', m, o),
  loading: (m, o) => add('loading', m, o),
  update,
  dismiss,
});
