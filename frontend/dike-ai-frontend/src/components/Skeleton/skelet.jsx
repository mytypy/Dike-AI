export default function SkeletonRequest({loadingtype, curretQueryName}) {
    if (loadingtype === true) {
        return (
        <li id="new-item" className="news-item news-item--incoming news-item--loading">
            <div className="skeleton-card" aria-hidden="true">
                <div className="skeleton-question">
                    <span className="skeleton-question-label">Проверка новости/факта&hellip;</span>
                    <p className="skeleton-question-text">
                        {curretQueryName}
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
        </li>
        
    
    )
}
}