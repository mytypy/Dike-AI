export function normalizeStats(stats) {
  const defaultStats = {
    "Заблуждение": 0,
    "Нет данных": 0,
    "Ошибка": 0,
    "Правда": 0,
    "Фейк": 0,
    "Частичная правда": 0,
  };

  if (!stats || typeof stats !== 'object') {
    return defaultStats;
  }

  return { ...defaultStats, ...stats };
}


export function normalizeUserStats(data) {
    if (!data || typeof data !== 'object') {
    return {
      question_count: 0,
      stats: {},
    };
  }

  return {
    question_count: data.question_count ?? 0,
    stats: normalizeStats(data.stats),
  };
}

export function capitalize(text) {
  return text[0].toUpperCase() + text.slice(1).toLowerCase()
}