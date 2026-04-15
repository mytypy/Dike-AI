export default function NavBar({sendForm, setSearch, search}) {
    return (
      <header className="navbar">
        <div className="navbar-inner">
          <a className="nav-logo" href="#">
            <span className="nav-logo-icon" aria-hidden="true">
              <svg width="38" height="38" viewBox="0 0 38 38" fill="none" xmlns="http://www.w3.org/2000/svg">
                <defs>
                  <linearGradient id="logoGrad" x1="0" y1="0" x2="38" y2="38" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#5796F5" />
                    <stop offset="100%" stopColor="#EA61FF" />
                  </linearGradient>
                </defs>
                <rect width="38" height="38" rx="10" fill="url(#logoGrad)" />
                <line x1="19" y1="9" x2="19" y2="29" stroke="white" strokeWidth="2" strokeLinecap="round" />
                <line x1="11" y1="13" x2="27" y2="13" stroke="white" strokeWidth="2" strokeLinecap="round" />
                <path d="M11 13 L8 19 Q11 23 14 19 Z" fill="white" opacity="0.9" />
                <path d="M27 13 L24 19 Q27 23 30 19 Z" fill="white" opacity="0.9" />
                <line x1="15" y1="29" x2="23" y2="29" stroke="white" strokeWidth="2" strokeLinecap="round" />
              </svg>
            </span>
            <span className="nav-logo-text">Dike <span className="nav-logo-ai">AI</span></span>
            <span className="nav-logo-sub">Система верификации медиаконтента</span>
          </a>

          <div className="nav-search">
            <svg className="search-icon" width="16" height="16" viewBox="0 0 16 16" fill="none">
              <circle cx="7" cy="7" r="5" stroke="#8b9bc8" strokeWidth="1.5" />
              <line x1="10.5" y1="10.5" x2="14" y2="14" stroke="#8b9bc8" strokeWidth="1.5" strokeLinecap="round" />
            </svg>
            <input onChange={(e) => setSearch(e.target.value)} className="nav-search-input" type="text" placeholder="Поиск по вашим новостям..." value={search}/>
          </div>

          <div className="nav-actions">
            <a className="btn-new-request" role="button" onClick={sendForm}>Отправить запрос</a>
            <img className="btn-avatar" src="https://hochu.ua/static/content/thumbs/780x468/a/55/xkyzqs---c736x441x0sx50s--623080802a86ae2fde561c931176855a.webp"/>
          </div>
        </div>
      </header>
    )
}