import { ChevronIcon, GlobeIcon, ExternalIcon } from '../Icons/icons'
import { styleTable } from '../../utils/constants'
import { useState, useRef } from 'react'
import { months } from '../../utils/constants'


export default function QuestionTemplate({question_id, main_type, confidence, timestamp, question, onExpand, url}) {
    const [isLoading, setIsLoading] = useState(false)
    const [isOpen, setIsOpen] = useState(false)
    const [detail, setDetail] = useState(null)
    
    const fetchedRef = useRef(false)

    function getData() {
      const date = new Date(timestamp)

      const month = date.getMonth() + 1
      const day = date.getDate()
      const hours = date.getHours()
      const minutes = date.getMinutes().toString().padStart(2, '0')

      return `${day}-ого ${months[month]} в ${hours}:${minutes}`
    }

    async function handleToggle(e) {
      const open = e.currentTarget.open
      setIsOpen(open)

      if (!open) {
        setDetail(null)
        fetchedRef.current = false
        return
      }

      if (fetchedRef.current || !onExpand) return
      fetchedRef.current = true
      setIsLoading(true)

      try {
        const data = await onExpand(question_id, url + `/user/questions/${question_id}/`)
        setDetail(data)
      } catch {
        setDetail({ expert_response: 'Ошибка загрузки', sources: [] })
      } finally {
        setIsLoading(false)
      }
    }

    return (
        <details className="news-details" key={question_id} onToggle={handleToggle}>
            <summary className="news-summary">
                <div className="summary-left">
                    <div className={`verdict-icon verdict-icon--${styleTable[main_type][0]}`}>
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                            <polyline points="3,8 6.5,11.5 13,5" stroke={`${styleTable[main_type][1]}`} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                        </svg>
                    </div>
                    <div className="summary-text">
                        <div className="summary-meta">
                          <span className={`verdict verdict--${styleTable[main_type][0]}`}>{main_type}</span>
                          <span className={`confidence confidence--${styleTable[main_type][0]}`}>Уверенность {confidence}%</span>
                          <time className="timestamp">{getData()}</time>
                        </div>
                        <h3 className="headline">{question}</h3>
                      </div>
                    </div>
                    <span className="expand-chevron" aria-hidden="true"><ChevronIcon /></span>
            </summary>

            {isOpen && isLoading && (
              <div className="detail-skeleton" aria-label="Загрузка данных...">
                    <div className="detail-skeleton-scanner">
                        <div className="detail-skeleton-bar" />
                        <span className="detail-skeleton-label">Загрузка данных...</span>
                    </div>
                    <div className="detail-skeleton-lines">
                        <div className="detail-skeleton-line detail-skeleton-line--wide" />
                        <div className="detail-skeleton-line detail-skeleton-line--medium" />
                        <div className="detail-skeleton-line detail-skeleton-line--narrow" />
                    </div>
                    <div className="detail-skeleton-dots">
                        <span className="skeleton-dot" />
                        <span className="skeleton-dot" />
                        <span className="skeleton-dot" />
                    </div>
                </div>
            )}

            {isOpen && detail && (
              <div className="sources-panel">
                <h4 className="sources-title">Вердикт эксперта</h4>
                <p className="excerpt excerpt--detail">{detail.expert_response}</p>

                {detail.sources && detail.sources.length > 0 && (
                  <>
                  <div className="sources-panel">
                      <h4 className="sources-title">Факты &amp; Источники</h4>
                    <ol className="sources-list">
                      {detail.sources.map((data, index) => {
                          return (
                        <li className="source-item" key={index} data-source-number={data.source_level}>
                            <span className="source-publisher"></span>
                            <p className="source-desc">{data.text}</p>
                          <a className="source-link" href={data.link} target="_blank" rel="noopener">
                            <GlobeIcon />
                            <span className="link-domain">{data.link}</span>
                            <span className="link-sep" />
                            <span className="link-cta">Перейти к источнику <ExternalIcon /></span>
                          </a>
                        </li>
                      )
                      })}
                      <li></li>
                    </ol>
                  </div>
                  </>
                )}
              </div>
            )}
        </details>
    )
}
