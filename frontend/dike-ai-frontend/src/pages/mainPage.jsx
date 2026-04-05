import '../style.css'
import NavBar from '../components/NavBar/navbar'
import TextForm from '../components/requestForm/reqForm'
import Statistic from '../components/Statistic/statistic'
import CategoryList from '../components/CategoryList/catList'


export default function Page() {
  return (
    <>
      <NavBar />
      {/* ── Главные компоненты ──────────────────────────────────────────── */}
      <main className="main">
        <div className="main-inner">
          <TextForm />
          {/* Карточки с статистикой */}
          <Statistic />

          {/* ── Краткая сводка о кол-ве новостей/фактов ──────────────────────────────────────── */}
          <section className="feed-section">
            <div className="feed-top">
              <h2 className="feed-title">
                История валидаций
                <span className="feed-count">2</span>
              </h2>
            </div>

            <CategoryList />

            <ul className="news-feed" role="list">

              {/* ── Загрузка новости при запросе ── */}
              <li id="new-item" className="news-item news-item--incoming">

                {/* Скелет запроса */}
                <div className="skeleton-card" aria-hidden="true">
                  <div className="skeleton-question">
                    <span className="skeleton-question-label">Проверка новости/факта&hellip;</span>
                    <p className="skeleton-question-text">
                      Алексей Зомбальный умер?
                    </p>
                  </div>
                  <div className="skeleton-header">
                    <div className="skeleton-circle" />
                    <div className="skeleton-lines">
                      <div className="skeleton-line skeleton-line--badge" />
                      <div className="skeleton-line skeleton-line--title" />
                      <div className="skeleton-line skeleton-line--title skeleton-line--short" />
                      <div className="skeleton-line skeleton-line--excerpt" />
                      <div className="skeleton-line skeleton-line--excerpt skeleton-line--xshort" />
                    </div>
                  </div>
                  <div className="skeleton-scanner">
                    <div className="skeleton-scanner-bar" />
                    <span className="skeleton-scanner-label">Анализ новости/факта&hellip;</span>
                  </div>
                  <div className="skeleton-dots">
                    <span className="skeleton-dot" />
                    <span className="skeleton-dot" />
                    <span className="skeleton-dot" />
                  </div>
                </div>

                {/* RESULT LAYER */}
                <div className="result-card">
                  <details className="news-details">
                    <summary className="news-summary">
                      <div className="summary-left">
                        <div className="verdict-icon verdict-icon--true">
                          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                            <polyline points="3,8 6.5,11.5 13,5" stroke="#22c55e" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                          </svg>
                        </div>
                        <div className="summary-text">
                          <div className="summary-meta">
                            <span className="verdict verdict--true">TRUE</span>
                            <span className="confidence confidence--true">100% confidence</span>
                            <time className="timestamp">Апрель 5, 2026 · 10:42</time>
                          </div>
                          <h3 className="headline">Информация о Алексее Зонбальном</h3>
                          <p className="excerpt">Ну, он зеленый ээъэъэъъъъ Артемка пятерка на петухе Люцифер дал жира</p>
                        </div>
                      </div>
                      <span className="expand-chevron" aria-hidden="true"><ChevronIcon /></span>
                    </summary>
                    <div className="sources-panel">
                      <h4 className="sources-title">Факты &amp; Источники</h4>
                      <ol className="sources-list">
                        <li className="source-item">
                          <span className="source-publisher">Дата и место смерти</span>
                          <p className="source-desc">Алексей Навальный умер 16 февраля 2024 года в исправительной колонии №3 («Полярный волк») в Ямало-Ненецком автономном округе.</p>
                          <a className="source-link" href="https://ru.wikipedia.org/wiki/%D0%9D%D0%B0%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D1%8B%D0%B9%2C_%D0%90%D0%BB%D0%B5%D0%BA%D1%81%D0%B5%D0%B9_%D0%90%D0%BD%D0%B0%D1%82%D0%BE%D0%BB%D1%8C%D0%B5%D0%B2%D0%B8%D1%87" target="_blank" rel="noopener">
                            <GlobeIcon />
                            <span className="link-domain">ru.wikipedia.org</span>
                            <span className="link-sep" />
                            <span className="link-cta">Перейти к источнику <ExternalIcon /></span>
                          </a>
                        </li>
                        <li className="source-item">
                          <span className="source-publisher">Обстоятельства смерти (официальная версия)</span>
                          <p className="source-desc">По данным ФСИН, ему стало плохо после прогулки, он потерял сознание, реанимация не помогла.</p>
                          <a className="source-link" href="https://www.rbc.ru/politics/16/02/2024/65cf4f7b9a7947121902eb83" target="_blank" rel="noopener">
                            <GlobeIcon />
                            <span className="link-domain">www.rbc.ru</span>
                            <span className="link-sep" />
                            <span className="link-cta">Перейти к источнику <ExternalIcon /></span>
                          </a>
                        </li>
                      </ol>
                    </div>
                  </details>
                </div>
              </li>

              {/* ── 1. TRUE ── */}
              <li className="news-item">
                <details className="news-details">
                  <summary className="news-summary">
                    <div className="summary-left">
                      <div className="verdict-icon verdict-icon--true">
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                          <polyline points="3,8 6.5,11.5 13,5" stroke="#22c55e" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                        </svg>
                      </div>
                      <div className="summary-text">
                        <div className="summary-meta">
                          <span className="verdict verdict--true">TRUE</span>
                          <span className="confidence confidence--true">96% confidence</span>
                          <time className="timestamp">Апрель 5, 2026 · 09:14</time>
                        </div>
                        <h3 className="headline">Артём Золоторёв совместно с Сашей стали победителями в турнире по футболу, выступая в команде "Чикаго Буллс"</h3>
                        <p className="excerpt">Анализ показал, что это дейтсвительно. Многие, кто был на данном мероприятии утверждают то же самое</p>
                      </div>
                    </div>
                    <span className="expand-chevron" aria-hidden="true"><ChevronIcon /></span>
                  </summary>
                  <div className="sources-panel">
                    <h4 className="sources-title">Факты &amp; Источники</h4>
                    <ol className="sources-list">
                      <li className="source-item">
                        <span className="source-publisher">*Тут могла бы быть ваша реклама*</span>
                        <p className="source-desc">Да такое было и на это указывает источник "БДСМ" group.</p>
                        <a className="source-link" href="https://null.com/" target="_blank" rel="noopener">
                          <GlobeIcon />
                          <span className="link-domain">bdsm.ru</span>
                          <span className="link-sep" />
                          <span className="link-cta">Перейти к источнику <ExternalIcon /></span>
                        </a>
                      </li>
                    </ol>
                  </div>
                </details>
              </li>

            </ul>
          </section>

        </div>
      </main>

      {/* ── FOOTER ────────────────────────────────────────── */}
      <footer className="site-footer">
        <div className="footer-inner">
          <span className="footer-logo">&#x2696; DikeAI</span>
          <p className="footer-copy">&copy; 2026 DikeAI. Все права защищены. Искусственный интеллект может ошибаться.</p>
          <nav className="footer-links" aria-label="Footer navigation">
            <a href="#">About</a>
            <a href="#">API</a>
            <a href="#">Policy</a>
          </nav>
        </div>
      </footer>

      {/* ── TOAST NOTIFICATIONS ───────────────────────────── */}
      <div id="toast-success" className="toast toast--success" role="status" aria-live="polite">
        <div className="toast-icon-wrap">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <polyline points="3,8.5 6.5,12 13,5" stroke="#16a34a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <div className="toast-body">
          <span className="toast-title">Запрос отправлен</span>
          <span className="toast-msg">Все хорошо</span>
        </div>
        <a className="toast-close" href="#" aria-label="Dismiss">&#x2715;</a>
      </div>

      <div id="toast-error" className="toast toast--error" role="alert" aria-live="assertive">
        <div className="toast-icon-wrap">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <circle cx="8" cy="8" r="6" stroke="#dc2626" strokeWidth="1.6" />
            <line x1="8" y1="5" x2="8" y2="9" stroke="#dc2626" strokeWidth="1.8" strokeLinecap="round" />
            <circle cx="8" cy="11" r="0.85" fill="#dc2626" />
          </svg>
        </div>
        <div className="toast-body">
          <span className="toast-title">Ошибочка</span>
          <span className="toast-msg">Ну с кем же не бывает.</span>
        </div>
        <a className="toast-close" href="#" aria-label="Dismiss">&#x2715;</a>
      </div>
    </>
  )
}

const ExternalIcon = () => (
  <svg width="10" height="10" viewBox="0 0 10 10" fill="none" style={{ marginLeft: 3, verticalAlign: 'middle' }}>
    <path d="M2 8L8 2M8 2H4M8 2V6" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
)

const GlobeIcon = () => (
  <svg className="link-icon" width="14" height="14" viewBox="0 0 14 14" fill="none">
    <circle cx="7" cy="7" r="5.5" stroke="currentColor" strokeWidth="1.3" />
    <ellipse cx="7" cy="7" rx="2.2" ry="5.5" stroke="currentColor" strokeWidth="1.3" />
    <line x1="1.5" y1="5" x2="12.5" y2="5" stroke="currentColor" strokeWidth="1.3" />
    <line x1="1.5" y1="9" x2="12.5" y2="9" stroke="currentColor" strokeWidth="1.3" />
  </svg>
)

const ChevronIcon = () => (
  <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
    <polyline points="4,6 8,10 12,6" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
)