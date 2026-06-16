// Справочник вердиктов = enum QuestionType в БД (db/models.py).
export const VERDICTS = {
  'ПРАВДА':           { cls: 'v-truth',         varName: '--truth',         note: 'Подтверждено независимыми источниками' },
  'ФЕЙК':             { cls: 'v-fake',          varName: '--fake',          note: 'Опровергнуто проверяемыми первоисточниками' },
  'ЗАБЛУЖДЕНИЕ':      { cls: 'v-misconception', varName: '--misconception', note: 'Распространённое заблуждение без фактической базы' },
  'ЧАСТИЧНАЯ ПРАВДА': { cls: 'v-partial',       varName: '--partial',       note: 'Часть утверждения верна, часть искажена' },
  'НЕТ ДАННЫХ':       { cls: 'v-nodata',        varName: '--nodata',        note: 'Недостаточно достоверных источников' },
  'ОШИБКА':           { cls: 'v-error',         varName: '--fake',          note: 'Не удалось завершить расследование' },
};

const norm = (s) => String(s || '').toUpperCase();

export const verdictMeta = (name) => VERDICTS[norm(name)] || VERDICTS['НЕТ ДАННЫХ'];
export const vClass = (name) => verdictMeta(name).cls;

// confidence в БД — float; поддерживаем и 0..1, и 0..100.
export const confPct = (c) => Math.round(Number(c) > 1 ? Number(c) : Number(c) * 100);

export const lvlLetter = (l) => ({ 3: 'A', 2: 'B', 1: 'C' }[l] || '·');

export const titleCase = (s) =>
  String(s || '').charAt(0) + String(s || '').slice(1).toLowerCase();

export const fmtDate = (iso) => {
  const d = new Date(iso);
  if (isNaN(d)) return '';
  return (
    d.toLocaleDateString('ru-RU', { day: '2-digit', month: 'short' }) +
    ', ' +
    d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
  );
};
