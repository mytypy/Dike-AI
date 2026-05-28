export default function Statistic({stats}) {
    return (
        <section className="stats-section">
            <div className="stats-header">
              <span className="stats-icon-wrap">
                <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
                  <defs>
                    <linearGradient id="statsGrad" x1="0" y1="0" x2="18" y2="18" gradientUnits="userSpaceOnUse">
                      <stop offset="0%" stopColor="#5796F5" />
                      <stop offset="100%" stopColor="#EA61FF" />
                    </linearGradient>
                  </defs>
                  <rect x="2" y="10" width="3" height="6" rx="1" fill="url(#statsGrad)" />
                  <rect x="7.5" y="6" width="3" height="10" rx="1" fill="url(#statsGrad)" />
                  <rect x="13" y="2" width="3" height="14" rx="1" fill="url(#statsGrad)" />
                </svg>
              </span>
              <h2 className="stats-title">Статистика проверки</h2>
            </div>

            <div className="stats-grid">
              {/* TRUE */}
              <div className="stat-card stat-card--true">
                <div className="stat-card-icon">
                  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                    <circle cx="14" cy="14" r="11" stroke="#22D17C" strokeWidth="1.8" opacity="0.4" />
                    <circle cx="14" cy="14" r="7" stroke="#22D17C" strokeWidth="1.5" />
                    <polyline points="10,14 13,17 18,11" stroke="#22D17C" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                </div>
                <span className="stat-card-number">{stats.stats['Правда']}</span>
                <span className="stat-card-label">Правда</span>
              </div>

              {/* FAKE */}
              <div className="stat-card stat-card--fake">
                <div className="stat-card-icon">
                  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                    <circle cx="14" cy="14" r="11" stroke="#FF5168" strokeWidth="1.8" opacity="0.4" />
                    <circle cx="14" cy="14" r="7" stroke="#FF5168" strokeWidth="1.5" />
                    <line x1="11" y1="11" x2="17" y2="17" stroke="#FF5168" strokeWidth="2" strokeLinecap="round" />
                    <line x1="17" y1="11" x2="11" y2="17" stroke="#FF5168" strokeWidth="2" strokeLinecap="round" />
                  </svg>
                </div>
                <span className="stat-card-number">{stats.stats['Фейк']}</span>
                <span className="stat-card-label">Фейк</span>
              </div>

              {/* MISCONCEPTION */}
              <div className="stat-card stat-card--misconception">
                <div className="stat-card-icon">
                  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                    <path d="M14 4 L25 23 H3 Z" stroke="#F5A524" strokeWidth="1.8" strokeLinejoin="round" fill="none" opacity="0.4" />
                    <path d="M14 6 L23.5 22 H4.5 Z" stroke="#F5A524" strokeWidth="1.5" strokeLinejoin="round" fill="none" />
                    <line x1="14" y1="12" x2="14" y2="17" stroke="#F5A524" strokeWidth="2" strokeLinecap="round" />
                    <circle cx="14" cy="20" r="1" fill="#F5A524" />
                  </svg>
                </div>
                <span className="stat-card-number">{stats.stats['Заблуждение']}</span>
                <span className="stat-card-label">Заблуждение</span>
              </div>

              {/* PARTIAL TRUTH */}
              <div className="stat-card stat-card--partial">
                <div className="stat-card-icon">
                  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                    <path d="M14 4 L25 23 H3 Z" stroke="#5796F5" strokeWidth="1.8" strokeLinejoin="round" fill="none" opacity="0.4" />
                    <path d="M14 6 L23.5 22 H4.5 Z" stroke="#5796F5" strokeWidth="1.5" strokeLinejoin="round" fill="none" />
                    <line x1="14" y1="12" x2="14" y2="17" stroke="#5796F5" strokeWidth="2" strokeLinecap="round" />
                    <circle cx="14" cy="20" r="1" fill="#5796F5" />
                  </svg>
                </div>
                <span className="stat-card-number">{stats.stats['Частичная правда']}</span>
                <span className="stat-card-label">Частичная правда</span>
              </div>

              {/* NO DATA */}
              <div className="stat-card stat-card--nodata">
                <div className="stat-card-icon">
                  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                    <circle cx="14" cy="14" r="11" stroke="#9AABD8" strokeWidth="1.8" opacity="0.4" />
                    <circle cx="14" cy="14" r="7" stroke="#9AABD8" strokeWidth="1.5" />
                    <circle cx="14" cy="11.5" r="1.2" fill="#9AABD8" />
                    <path d="M14 14.5 Q13 16 14 18" stroke="#9AABD8" strokeWidth="1.8" strokeLinecap="round" fill="none" />
                  </svg>
                </div>
                <span className="stat-card-number">{stats.stats['Нет данных']}</span>
                <span className="stat-card-label">Нет данных</span>
              </div>

              {/* ERROR */}
              <div className="stat-card stat-card--error">
                <div className="stat-card-icon">
                  <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                    <circle cx="14" cy="14" r="11" stroke="#EA61FF" strokeWidth="1.8" opacity="0.4" />
                    <circle cx="14" cy="14" r="7" stroke="#EA61FF" strokeWidth="1.5" />
                    <line x1="14" y1="10" x2="14" y2="15" stroke="#EA61FF" strokeWidth="2" strokeLinecap="round" />
                    <circle cx="14" cy="18" r="1" fill="#EA61FF" />
                  </svg>
                </div>
                <span className="stat-card-number">{stats.stats['Ошибка']}</span>
                <span className="stat-card-label">Ошибка</span>
              </div>
            </div>

            <p className="stats-total">Всего запросов: <strong>{stats.question_count}</strong></p>
          </section>
    )
}