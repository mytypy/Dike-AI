export default function Header({ userName, count, outsideTelegram }) {
  return (
    <header className="app-header">
      <div className="app-header__top">
        <div className="logo">
          <span className="logo__mark">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true">
              <path d="M12 2 4 6v6c0 4.4 3.4 8.3 8 9.4 4.6-1.1 8-5 8-9.4V6l-8-4Z" stroke="currentColor" strokeWidth="1.7" strokeLinejoin="round" />
              <path d="m8.5 12 2.4 2.4L15.8 9.5" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
          <span className="logo__text">Dike<span>AI</span></span>
        </div>
        <div className="app-header__user">
          <span>{userName}</span>
          <span className="app-header__count">{count}</span>
        </div>
      </div>
      {outsideTelegram && (
        <div className="env-note">⚠ Открыто вне Telegram · авторизация через initData может быть недоступна</div>
      )}
    </header>
  );
}
