import { useRef, useState } from 'react';
import { makeQuery, getStatus, getHistory, getQuestion } from '../api/client';
import VerdictCard from '../components/VerdictCard';
import { toast } from '../lib/toast';

const AGENTS = ['Модератор', 'Поисковик', 'Парсер', 'Эксперт'];
const STAGES = [
  'Проверка на спам и инъекции…',
  'Поиск и агрегация источников…',
  'Парсинг и извлечение фактов…',
  'Анализ и вердикт эксперта…',
];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const pickTaskId = (r) => r?.task_id || r?.taskId || r?.id || (typeof r === 'string' ? r : null);

const POLL_INTERVAL = 2000;
const POLL_TIMEOUT = 90000;

export default function CheckView({ onDone, onOpenReport }) {
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [stage, setStage] = useState(-1);     // активный агент (0..3)
  const [doneUpto, setDoneUpto] = useState(-1); // докуда «готово»
  const [status, setStatus] = useState('');
  const [result, setResult] = useState(null);
  const animRef = useRef(null);

  const tooShort = text.trim().length > 0 && text.trim().length < 10;

  // Плавно «прокручиваем» агентов, пока идёт реальный опрос статуса.
  const startAgentsAnim = () => {
    let i = 0;
    setStage(0);
    setDoneUpto(-1);
    setStatus(STAGES[0]);
    animRef.current = setInterval(() => {
      setDoneUpto(i);
      i = Math.min(i + 1, AGENTS.length - 1);
      setStage(i);
      setStatus(STAGES[i]);
    }, 1600);
  };
  const stopAgentsAnim = (success) => {
    clearInterval(animRef.current);
    if (success) { setDoneUpto(AGENTS.length - 1); setStage(-1); setStatus('Готово'); }
  };

  // Опрос Redis-статуса: пока 'processing' — ждём; иначе терминальный статус.
  const pollStatus = async (taskId) => {
    const deadline = Date.now() + POLL_TIMEOUT;
    while (Date.now() < deadline) {
      const { status: st } = await getStatus(taskId);
      if (st && st !== 'processing') return st;     // done / error / др.
      await sleep(POLL_INTERVAL);
    }
    return 'timeout';
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    const q = text.trim();
    if (q.length < 10) { toast('Минимум 10 символов'); return; }

    setBusy(true);
    setResult(null);
    startAgentsAnim();

    const tid = toast.loading('Запрос отправлен — идёт расследование…');

    try {
      // 1. Ставим задачу
      const resp = await makeQuery(q);
      if (resp?.error) throw new Error(resp.error);
      const taskId = pickTaskId(resp);

      // 2. Ждём завершения конвейера (если бэкенд вернул task_id)
      let finalStatus = 'done';
      if (taskId) finalStatus = await pollStatus(taskId);
      else await sleep(4000); // фолбэк, если task_id не пришёл

      if (finalStatus === 'timeout') throw new Error('Превышено время ожидания. Попробуйте позже.');
      if (String(finalStatus).toLowerCase().includes('error')) throw new Error('Ошибка при расследовании.');

      // 3. Забираем свежий результат из истории и открываем полный отчёт
      const history = await getHistory();
      const latest = Array.isArray(history) && history.length ? history[0] : null;
      if (!latest) throw new Error('Результат не найден.');

      const full = await getQuestion(latest.question_id);
      stopAgentsAnim(true);
      setResult(full);
      toast.update(tid, { type: 'success', message: 'Расследование завершено — вердикт готов' });
      onDone?.(); // обновить счётчик/историю выше
    } catch (err) {
      stopAgentsAnim(false);
      setStatus('');
      setStage(-1);
      toast.update(tid, { type: 'error', message: err.message || 'Не удалось выполнить проверку' });
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="screen">
      <div className="hero-q">
        <h1>Проверить факт</h1>
        <p>Новость, слух или тезис — агенты проведут расследование по источникам и вынесут вердикт с цитатами.</p>
      </div>

      <form className="query" onSubmit={onSubmit}>
        <textarea
          className="query__input"
          maxLength={1000}
          rows={4}
          value={text}
          disabled={busy}
          onChange={(e) => setText(e.target.value)}
          placeholder="Например: «Центробанк объявил о заморозке всех вкладов с 1 числа»"
        />
        <div className="query__row">
          <span className="query__counter" style={tooShort ? { color: 'var(--fake)' } : undefined}>
            {text.length} / 1000
          </span>
          <button type="submit" className="btn btn--primary" disabled={busy}>
            {busy ? 'Расследование…' : result ? 'Проверить ещё раз' : 'Проверить'}
          </button>
        </div>
      </form>

      {(busy || doneUpto >= 0) && (
        <>
          <div className="agents">
            {AGENTS.map((name, i) => (
              <div
                key={name}
                className={`agent ${stage === i ? 'active' : ''} ${i <= doneUpto ? 'done' : ''}`}
              >
                <i />
                <span>{name}</span>
              </div>
            ))}
          </div>
          {status && <p className="agents__status">{status}</p>}
        </>
      )}

      {result && <VerdictCard question={result} clampReport onOpen={() => onOpenReport?.(result.question_id)} />}
    </section>
  );
}
