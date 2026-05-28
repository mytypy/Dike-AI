export const SuccessNotflication = ({success, dismissSuccess}) => {
    if (success?.title) {
        return (
        <div className="toast toast--success toast--visible" role="status" aria-live="polite">
          <div className="toast-icon-wrap">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <polyline points="3,8.5 6.5,12 13,5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>
          <div className="toast-body">
            <span className="toast-title">{success.title}</span>
            <span className="toast-msg">{success.message}</span>
          </div>
          <button className="toast-close" onClick={dismissSuccess} aria-label="Dismiss">&#x2715;</button>
        </div>
        )
    }
}

export const ErrorNotfilcation = ({error, dismissError}) => {
    if (error?.title) {
        return (
        <div className="toast toast--error toast--visible" role="alert" aria-live="assertive">
          <div className="toast-icon-wrap">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <circle cx="8" cy="8" r="6" stroke="currentColor" strokeWidth="1.6" />
              <line x1="8" y1="5" x2="8" y2="9" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
              <circle cx="8" cy="11" r="0.85" fill="currentColor" />
            </svg>
          </div>
          <div className="toast-body">
            <span className="toast-title">{error.title}</span>
            <span className="toast-msg">{error.message}</span>
          </div>
          <button className="toast-close" onClick={dismissError} aria-label="Dismiss">&#x2715;</button>
        </div>
        )
    }
}