import { useMemo, useState } from 'react';
import { getHistory } from '../api/client';
import { useFetch } from '../lib/useFetch';
import { VERDICTS, vClass, confPct, fmtDate, titleCase } from '../lib/verdicts';

export default function HistoryView({ reloadKey, onOpenReport }) {
  const { data, loading, error } = useFetch(getHistory, [reloadKey]);
  const [filter, setFilter] = useState('ALL');

  const items = Array.isArray(data) ? data : [];

  const counts = useMemo(() => {
    const c = {};
    items.forEach((q) => {
      const k = String(q.question_category || '').toUpperCase();
      c[k] = (c[k] || 0) + 1;
    });
    return c;
  }, [items]);

  const filtered = filter === 'ALL'
    ? items
    : items.filter((q) => String(q.question_category || '').toUpperCase() === filter);

  if (loading) {
    return (
      <section className="screen">
        <div className="hero-q"><h1>История</h1><p>Загрузка…</p></div>
        <div className="skeleton" /><div className="skeleton" />
      </section>
    );
  }

  if (error) {
    return (
      <section className="screen">
        <div className="hero-q"><h1>История</h1></div>
        <div className="state"><div className="state__icon">⚠️</div><h3>Не удалось загрузить</h3><p>{error.message}</p></div>
      </section>
    );
  }

  return (
    <section className="screen">
      <div className="hero-q"><h1>История</h1><p>Ваши прошлые расследования.</p></div>

      {items.length > 0 && (
        <div className="filters">
          <button
            className={`chip ${filter === 'ALL' ? 'is-active' : ''}`}
            onClick={() => setFilter('ALL')}
          >
            Все <b>{items.length}</b>
          </button>
          {Object.keys(VERDICTS).filter((k) => counts[k]).map((k) => (
            <button
              key={k}
              className={`chip ${vClass(k)} ${filter === k ? 'is-active' : ''}`}
              onClick={() => setFilter(k)}
            >
              {titleCase(k)} <b>{counts[k]}</b>
            </button>
          ))}
        </div>
      )}

      {items.length === 0 ? (
        <div className="state">
          <div className="state__icon">🗂️</div>
          <h3>Пока пусто</h3>
          <p>Проверьте первый факт на вкладке «Проверка».</p>
        </div>
      ) : filtered.length === 0 ? (
        <div className="state">
          <div className="state__icon">🔍</div>
          <h3>Нет проверок в этой категории</h3>
          <p>Выберите другую категорию выше.</p>
        </div>
      ) : (
        <div className="list">
          {filtered.map((q) => (
            <article
              key={q.question_id}
              className="q-item"
              onClick={() => onOpenReport(q.question_id)}
            >
              <div className="q-item__top">
                <span className={`verdict-badge ${vClass(q.question_category)}`}>{q.question_category}</span>
                <span className="q-item__date">{fmtDate(q.asked_at)}</span>
              </div>
              <div className="q-item__name">{q.name}</div>
              <div className="q-item__meta">
                <span>Уверенность <b>{confPct(q.confidence)}%</b></span>
                <span>Источников <b>{q.source_ct}</b></span>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
