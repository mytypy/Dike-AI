import { useEffect, useState } from 'react';
import { subscribeToasts, toast } from '../lib/toast';

function Icon({ type }) {
  if (type === 'loading') return <span className="toast__spinner" aria-hidden="true" />;
  const paths = {
    success: <path d="m5 10.5 3 3 7-7.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />,
    error:   <><path d="M10 5.5v6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /><circle cx="10" cy="14.5" r="1.1" fill="currentColor" /></>,
    info:    <><path d="M10 9v5.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /><circle cx="10" cy="5.6" r="1.1" fill="currentColor" /></>,
  };
  return (
    <svg viewBox="0 0 20 20" width="18" height="18" fill="none" aria-hidden="true">
      {paths[type] || paths.info}
    </svg>
  );
}

export default function Toaster() {
  const [items, setItems] = useState([]);
  useEffect(() => subscribeToasts(setItems), []);

  if (!items.length) return null;

  return (
    <div className="toasts" role="region" aria-label="Уведомления">
      {items.map((t) => (
        <div
          key={t.id}
          className={`toast toast--${t.type} ${t.leaving ? 'is-leaving' : ''}`}
          role={t.type === 'error' ? 'alert' : 'status'}
        >
          <span className="toast__icon"><Icon type={t.type} /></span>
          <span className="toast__msg">{t.message}</span>
          <button
            className="toast__close"
            aria-label="Закрыть уведомление"
            onClick={() => toast.dismiss(t.id)}
          >
            <svg viewBox="0 0 16 16" width="14" height="14" fill="none">
              <path d="m4 4 8 8M12 4l-8 8" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
            </svg>
          </button>
        </div>
      ))}
    </div>
  );
}
