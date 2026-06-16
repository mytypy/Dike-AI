import { toast } from '../lib/toast';

export default function FilesView() {
  return (
    <section className="screen">
      <div className="soon">
        <span className="soon__badge"><span className="dot" /> Скоро</span>

        <div className="soon__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="40" height="40" fill="none">
            <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
            <path d="M14 3v5h5" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
            <path d="m8.5 14 2.2 2.2L15.5 11.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>

        <h1>Анализ файлов</h1>
        <p>
          Скоро вы сможете загружать документы — PDF, DOCX, TXT. Dike AI проверит
          состыковку фактов внутри документа, выявит противоречия и при необходимости
          дополнит проверку поиском в интернете.
        </p>

        <div className="soon__drop" aria-hidden="true">
          <span className="soon__drop-ic">＋</span>
          <span>Загрузка файлов появится здесь</span>
        </div>

        <ul className="soon__list">
          <li>Извлечение фактов из полного текста документа</li>
          <li>Фактчекинг состыковок: сверка утверждений между собой и поиск противоречий</li>
          <li>Поиск в интернете — подключается автоматически, если данных в документе недостаточно</li>
          <li>Вердикт с точными цитатами из вашего файла и ссылками на первоисточники</li>
          <li>Полная приватность — данные не покидают контур (On-Premise)</li>
        </ul>

        <button className="btn btn--ghost" onClick={() => toast.success('Спасибо! Мы сообщим о запуске')}>
          Сообщить, когда заработает
        </button>
      </div>
    </section>
  );
}
