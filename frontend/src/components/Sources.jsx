import { lvlLetter } from '../lib/verdicts';

export default function Sources({ sources }) {
  if (!sources || !sources.length) return null;
  return (
    <div className="sources">
      <span className="sources__title">Источники · {sources.length}</span>
      {sources.map((s, i) => (
        <a
          key={i}
          className="src"
          href={s.link || '#'}
          target="_blank"
          rel="noopener noreferrer"
        >
          <span className={`src__lvl lvl-${s.source_level ?? 0}`}>{lvlLetter(s.source_level)}</span>
          <span className="src__txt">{s.text}</span>
          <i>↗</i>
        </a>
      ))}
    </div>
  );
}
