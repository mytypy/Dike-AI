import { useEffect } from 'react';
import { getQuestion } from '../api/client';
import { useFetch } from '../lib/useFetch';
import { tg } from '../lib/telegram';
import VerdictCard from '../components/VerdictCard';

export default function ReportScreen({ id, onClose }) {
  const { data, loading, error } = useFetch(() => getQuestion(id), [id]);

  // Блокируем прокрутку фона + Telegram BackButton.
  useEffect(() => {
    document.body.style.overflow = 'hidden';
    const back = tg?.BackButton;
    if (back) { back.show(); back.onClick(onClose); }
    return () => {
      document.body.style.overflow = '';
      if (back) { back.hide(); back.offClick(onClose); }
    };
  }, [onClose]);

  return (
    <section className="report">
      <div className="report__inner">
        <button className="report__back" onClick={onClose}>← Назад</button>
        <div className="hero-q"><h1>Отчёт</h1></div>

        {loading && <div className="skeleton" style={{ height: 260 }} />}
        {error && (
          <div className="state"><div className="state__icon">⚠️</div><h3>Не удалось загрузить отчёт</h3><p>{error.message}</p></div>
        )}
        {data && <VerdictCard question={data} />}
      </div>
    </section>
  );
}
