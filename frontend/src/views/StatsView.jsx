import { getStats } from '../api/client';
import { useFetch } from '../lib/useFetch';
import { verdictMeta } from '../lib/verdicts';

export default function StatsView({ reloadKey }) {
  const { data, loading, error } = useFetch(getStats, [reloadKey]);

  if (loading) {
    return (
      <section className="screen">
        <div className="hero-q"><h1>Статистика</h1><p>Загрузка…</p></div>
        <div className="skeleton" />
      </section>
    );
  }

  if (error) {
    return (
      <section className="screen">
        <div className="hero-q"><h1>Статистика</h1></div>
        <div className="state"><div className="state__icon">⚠️</div><h3>Не удалось загрузить</h3><p>{error.message}</p></div>
      </section>
    );
  }

  const total = data?.question_count ?? 0;
  const stats = data?.stats || {}; // { 'Правда': n, 'Фейк': n, ... }
  const entries = Object.entries(stats).sort((a, b) => b[1] - a[1]);
  const max = Math.max(1, ...entries.map(([, n]) => n));

  return (
    <section className="screen">
      <div className="hero-q"><h1>Статистика</h1><p>Сводка по вашим расследованиям.</p></div>

      <div className="stats-grid">
        <div className="stat-hero">
          <div className="stat-hero__num">{total}</div>
          <div className="stat-hero__lbl">всего проверок</div>
        </div>

        <div className="bars">
          {entries.length === 0 ? (
            <div className="state"><div className="state__icon">📊</div><h3>Пока нет данных</h3></div>
          ) : entries.map(([name, n]) => (
            <div className="bar" key={name}>
              <div className="bar__head"><span>{name}</span><b>{n}</b></div>
              <div className="bar__track">
                <div
                  className="bar__fill"
                  style={{ width: `${(n / max) * 100}%`, background: `var(${verdictMeta(name).varName})` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
