import '../downloadPage.css'


export default function LoadingPage() {
  return (
    <>
    <div className="loading-page">
      <div className="loading-container">
        <div className="loading-logo">
          <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
            <rect width="48" height="48" rx="12" fill="url(#logo-gradient)" />
            <path d="M24 10L30 24L24 38L18 24L24 10Z" fill="white" opacity="0.9" />
            <defs>
              <linearGradient id="logo-gradient" x1="0" y1="0" x2="48" y2="48">
                <stop offset="0%" stopColor="#5796F5" />
                <stop offset="100%" stopColor="#4F46E5" />
              </linearGradient>
            </defs>
          </svg>
        </div>
        
        <div className="loading-spinner">
          <div className="spinner-ring" />
        </div>
        
        <p className="loading-text">Авторизация...</p>
      </div>
    </div>
    </>
  )
}
