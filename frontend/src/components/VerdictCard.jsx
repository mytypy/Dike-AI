import { vClass, verdictMeta, confPct, fmtDate } from '../lib/verdicts';
import ConfidenceRing from './ConfidenceRing';
import Sources from './Sources';

export default function VerdictCard({ question, clampReport = false, onOpen }) {
  if (!question) return null;
  const conf = confPct(question.confidence);
  const meta = verdictMeta(question.question_category);

  return (
    <div className="verdict-card">
      <div className="verdict-card__head">
        <span className={`verdict-badge ${vClass(question.question_category)}`}>
          {question.question_category}
        </span>
        <span className="verdict-card__time">
          {question.asked_at ? fmtDate(question.asked_at) : 'только что'}
        </span>
      </div>

      <p className="verdict-card__claim">«{question.name}»</p>

      <div className="confidence">
        <ConfidenceRing value={conf} />
        <div className="confidence__label">
          <strong>Уверенность эксперта</strong>
          <span>{meta.note}</span>
        </div>
      </div>

      {question.expert_response && (
        <p className={`verdict-card__report ${clampReport ? 'verdict-card__report--clamp' : ''}`}>
          {question.expert_response}
        </p>
      )}

      <Sources sources={question.sources} />

      {onOpen && (
        <div className="report__actions">
          <button className="btn btn--ghost btn--block" onClick={onOpen}>
            Открыть полный отчёт
          </button>
        </div>
      )}
    </div>
  );
}
