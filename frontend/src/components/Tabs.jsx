const TABS = [
  { key: 'check', label: 'Проверка' },
  { key: 'history', label: 'История' },
  { key: 'stats', label: 'Статистика' },
  { key: 'files', label: 'Файлы' },
];

export default function Tabs({ active, onChange }) {
  return (
    <nav className="tabs">
      {TABS.map((t) => (
        <button
          key={t.key}
          className={`tab ${active === t.key ? 'is-active' : ''}`}
          onClick={() => onChange(t.key)}
        >
          {t.label}
        </button>
      ))}
    </nav>
  );
}
