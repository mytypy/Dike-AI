import '../style.css'
import { useEffect, useState } from 'react'
import NavBar from '../components/NavBar/navbar'
import TextForm from '../components/requestForm/reqForm'
import Statistic from '../components/Statistic/statistic'
import CategoryList from '../components/CategoryList/catList'
import SkeletonRequest from '../components/Skeleton/skelet'
import { ChevronIcon, ExternalIcon, GlobeIcon } from '../components/Icons/icons'
import { SuccessNotflication, ErrorNotfilcation } from '../components/Notflications/notflications'
import { Footer } from '../components/Footer/footer'


export default function Page() {
  const [isLoading, setLoading] = useState(false)
  const [isError, setError] = useState(false)
  const [isSuccess, setSuccess] = useState(false)

  const dismissSuccess = (prev) => setSuccess(!prev)
  const dismissError = (prev) => setError(!prev)

  useEffect(() => {
    
  }, [])
  return (
    <>
      {/* Навигационная панель */}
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
              
              <SkeletonRequest loadingtype={isLoading} />

              {/* ── Пример новости ── */}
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

      {/* ── Футер ────────────────────────────────────────── */}
      <Footer />

      {/* ── Уведомления ───────────────────────────── */}
      <SuccessNotflication success={isSuccess} dismissSuccess={dismissSuccess}/>
      <ErrorNotfilcation error={isError} dismissError={dismissError}/>
    </>
  )
}